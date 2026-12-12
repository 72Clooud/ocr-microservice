import logging
import requests
import io
import base64
import re
import pypdfium2 as pdfium 

from PIL import Image, ImageOps
from celery import Celery
from celery.schedules import crontab
from openai import OpenAI

from config import settings
from dependencies import get_runpod_service, get_s3_client
from prompts import INVOICE_EXTRACTION_PROMPT
from runpod import RunPodError
from schemas import (
    InvoiceData, WebhookSuccessPayload, FileTypePrefixes
)

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

LOCAL_LLM_URL = "http://llama-server:8080/v1"

def get_llm_client() -> OpenAI:
    if not settings.RUNPOD_API_KEY:
        # local testing without RunPod
        return OpenAI(base_url=LOCAL_LLM_URL, api_key="sk-no-key-required")
    llm_url = get_runpod_service().model_base_url
    if not llm_url:
        raise RunPodError("No RunPod pod is available to process the invoice.")
    return OpenAI(base_url=llm_url, api_key=settings.RUNPOD_API_KEY)

celery_app = Celery('ocr_worker', broker=settings.CELERY_BROKER_URL, include=["scheduler"])
celery_app.conf.update(
    worker_concurrency=1,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_time_limit=300,
    timezone="Europe/Warsaw",
    beat_schedule={
        "morning-pod-start": {
            "task": "scheduled_pod_start",
            "schedule": crontab(minute=0, hour=7, day_of_week="1-5"),
        },
        "evening-pod-stop": {
            "task": "scheduled_pod_stop",
            "schedule": crontab(minute=0, hour=20, day_of_week="1-5"),
        },
    },
)

def _clean_extracted_data(extracted_data_str: str) -> str:
    if not extracted_data_str:
        return "{}"
    match_code_block = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", extracted_data_str, re.IGNORECASE)
    if match_code_block:
        return match_code_block.group(1).strip()
    
    match_json = re.search(r"\{[\s\S]*\}", extracted_data_str)
    if match_json:
        return match_json.group(0).strip()

    return extracted_data_str.strip()

def _send_webhook(url: str, payload_dict: dict, task_id: str) -> None:
    try:
        resp = requests.post(url, json=payload_dict, headers={"X-API-Key": settings.OCR_API_KEY}, timeout=10)
        resp.raise_for_status()
        logger.info(f"[{task_id}] Successfully completed. Webhook sent")
    except Exception as exc:
        logger.error(f"[{task_id}] Error sending webhook: {exc}")

def _preprocess_image(image_bytes: bytes, max_size: int = 1344) -> bytes:
    # phone photos store their rotation in EXIF; apply it so the model gets an upright page
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes)))
    if img.mode != "RGB":
        img = img.convert("RGB")
    if img.width > max_size or img.height > max_size:
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    image_buffer = io.BytesIO()
    img.save(image_buffer, format="JPEG")
    img_bytes = image_buffer.getvalue()

    return img_bytes

def _pdf_to_image(pdf_bytes: bytes, dpi: int = 300) -> bytes:
    scale_factor = dpi / 72.0

    pdf = pdfium.PdfDocument(pdf_bytes)
    page = pdf.get_page(0)
    bitmap = page.render(scale=scale_factor)
    pil_image = bitmap.to_pil()
    image_buffer = io.BytesIO()
    pil_image.save(image_buffer, format="PNG")
    img_bytes = image_buffer.getvalue()
    processed_image = _preprocess_image(img_bytes)

    return processed_image

def _file_to_image(file_bytes: bytes) -> bytes:
    if file_bytes.startswith(FileTypePrefixes.PDF_PREFIX.value):
        return _pdf_to_image(file_bytes)
    if file_bytes.startswith(FileTypePrefixes.PNG_PREFIX.value) or file_bytes.startswith(FileTypePrefixes.JPG_PREFIX.value):
        return _preprocess_image(file_bytes)
    raise ValueError("Incorrect file format")

def _call_llm(llm_client: OpenAI, img: bytes) -> str:
    base64_image = base64.b64encode(img).decode('utf-8')
    image_url = f"data:image/jpeg;base64,{base64_image}"

    response = llm_client.chat.completions.create(
        model="glm-ocr",
        response_format={"type": "json_object"},
        temperature=0.0,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": image_url}},
                    {"type": "text", "text": INVOICE_EXTRACTION_PROMPT}
                ]
            }
        ]
    )
    return response.choices[0].message.content

@celery_app.task(name="process_invoice", bind=True, max_retries=3)
def process_invoice_task(self, task_id: int, file_path: str, webhook_url: str) -> bool:
    try:
        file_obj = get_s3_client().get_object(Bucket=settings.BUCKET_NAME, Key=file_path)
        file_bytes = file_obj['Body'].read()
    except Exception as exc:
        logger.error(f"[{task_id}] Storage download error: {exc}")
        raise self.retry(exc=exc, countdown=60)

    img = _file_to_image(file_bytes)

    try:
        # inside the retried block: the pod may still be starting or being recreated
        extracted_data_str = _call_llm(get_llm_client(), img)
        logger.info(f"[{task_id}] Model processing completed.")
        logger.info(f"[{task_id}] Raw model output: {extracted_data_str!r}")
    except Exception as exc:
        logger.error(f"[{task_id}] LLM model error: {exc}")
        raise self.retry(exc=exc, countdown=60)
    
    cleaned_str = _clean_extracted_data(extracted_data_str)

    try:
        parsed_data = InvoiceData.model_validate_json(cleaned_str)
    except Exception as exc:
        # not retried: with temperature 0 the model would return the same response again
        logger.error(f"[{task_id}] Pydantic validation error: {exc}. Raw response: {extracted_data_str!r}")
        raise
    
    payload_model = WebhookSuccessPayload(task_id=task_id, data=parsed_data)

    _send_webhook(
        webhook_url,
        payload_model.model_dump(),
        task_id
    )    

    return True