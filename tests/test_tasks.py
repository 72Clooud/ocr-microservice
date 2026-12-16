import io
from unittest.mock import patch, MagicMock
from PIL import Image
import pytest
import requests
from celery.exceptions import Retry

from config import settings
from runpod import RunPodConfigError, RunPodError
from scheduler import scheduled_pod_start, scheduled_pod_stop
from tasks import (
    LOCAL_LLM_URL,
    _clean_extracted_data,
    _preprocess_image,
    _send_webhook,
    celery_app,
    get_llm_client,
    process_invoice_task,
)


def test_clean_extracted_data():
    # Test JSON code block with newline and json label
    data1 = "```json\n{\n  \"invoice_number\": \"INV-123\"\n}\n```"
    assert _clean_extracted_data(data1) == '{\n  "invoice_number": "INV-123"\n}'

    # Test plain code block
    data2 = "```\n{\n  \"invoice_number\": \"INV-123\"\n}\n```"
    assert _clean_extracted_data(data2) == '{\n  "invoice_number": "INV-123"\n}'

    # Test no code blocks, but leading/trailing whitespace
    data3 = "   {\n  \"invoice_number\": \"INV-123\"\n}  "
    assert _clean_extracted_data(data3) == '{\n  "invoice_number": "INV-123"\n}'

    # Test conversational text before code block
    data4 = "Here is the extracted invoice JSON:\n```json\n{\n  \"invoice_number\": \"INV-123\"\n}\n```\nHope this helps!"
    assert _clean_extracted_data(data4) == '{\n  "invoice_number": "INV-123"\n}'

    # Test raw json surrounded by conversational text without code blocks
    data5 = "Sure! {\"invoice_number\": \"INV-123\"} is the output."
    assert _clean_extracted_data(data5) == '{"invoice_number": "INV-123"}'


@patch("tasks.requests.post")
def test_send_webhook_success(mock_post):
    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    payload = {"task_id": "test-task", "status": "SUCCESS"}
    _send_webhook("http://example.com/webhook", payload, "test-task")

    mock_post.assert_called_once_with(
        "http://example.com/webhook", json=payload, headers={"X-API-Key": settings.OCR_API_KEY}, timeout=10
    )


@patch("tasks.requests.post")
def test_send_webhook_failure(mock_post):
    mock_post.side_effect = requests.RequestException("Connection failed")

    payload = {"task_id": "test-task", "status": "SUCCESS"}
    _send_webhook("http://example.com/webhook", payload, "test-task")


def _generate_test_image(width: int, height: int) -> bytes:
    img = Image.new("RGB", (width, height), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


@patch("tasks.get_s3_client")
@patch("tasks.get_llm_client")
@patch("tasks.requests.post")
@patch("tasks.settings")
def test_process_invoice_task_success(mock_settings, mock_post, mock_get_llm_client, mock_get_s3_client):
    # Setup: Settings
    mock_settings.BUCKET_NAME = "test-bucket"
    
    # Setup: MinIO returns a large image to test resizing logic
    large_image_bytes = _generate_test_image(2000, 1000)
    mock_get_s3_client.return_value.get_object.return_value = {"Body": io.BytesIO(large_image_bytes)}

    # Setup: OpenAI returns a simulated model response containing JSON
    mock_choice = MagicMock()
    mock_choice.message.content = "```json\n" \
                                   "{\n" \
                                   "  \"invoice_number\": \"INV-999\",\n" \
                                   "  \"seller\": {\n" \
                                   "    \"name\": \"ACME Corp\"\n" \
                                   "  }\n" \
                                   "}\n" \
                                   "```"
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    mock_llm_client = MagicMock()
    mock_llm_client.chat.completions.create.return_value = mock_response
    mock_get_llm_client.return_value = mock_llm_client

    # Setup: Webhook request returns success
    mock_webhook_response = MagicMock()
    mock_webhook_response.raise_for_status.return_value = None
    mock_post.return_value = mock_webhook_response

    # Run the task
    result = process_invoice_task("task-uuid-1", "path/to/invoice.jpg", "http://webhook")

    assert result is True

    # Verify MinIO call
    mock_get_s3_client.return_value.get_object.assert_called_once_with(Bucket="test-bucket", Key="path/to/invoice.jpg")

    # Verify LLM chat parameters
    mock_llm_client.chat.completions.create.assert_called_once()
    called_kwargs = mock_llm_client.chat.completions.create.call_args[1]
    assert called_kwargs["model"] == "glm-ocr"
    assert called_kwargs["response_format"] == {"type": "json_object"}
    assert called_kwargs["temperature"] == 0.0

    # Verify Webhook call
    mock_post.assert_called_once()
    called_webhook_url, called_webhook_kwargs = mock_post.call_args
    assert called_webhook_url[0] == "http://webhook"
    
    sent_payload = called_webhook_kwargs["json"]
    assert sent_payload["task_id"] == "task-uuid-1"
    assert sent_payload["data"]["invoice_number"] == "INV-999"
    assert sent_payload["data"]["seller"]["name"] == "ACME Corp"


@patch("tasks.get_s3_client")
@patch("tasks.get_llm_client")
@patch("tasks.process_invoice_task.retry")
@patch("tasks.settings")
def test_process_invoice_task_storage_failure(mock_settings, mock_retry, mock_get_llm_client, mock_get_s3_client):
    mock_settings.BUCKET_NAME = "test-bucket"

    # Setup: MinIO throws an exception
    exc = Exception("Storage offline")
    mock_get_s3_client.return_value.get_object.side_effect = exc
    mock_retry.side_effect = Retry()

    with pytest.raises(Retry):
        process_invoice_task("task-uuid-2", "path/to/invoice.jpg", "http://webhook")

    mock_retry.assert_called_once_with(exc=exc, countdown=60)


@patch("tasks.get_s3_client")
@patch("tasks.get_llm_client")
@patch("tasks.process_invoice_task.retry")
@patch("tasks.settings")
def test_process_invoice_task_llm_failure(mock_settings, mock_retry, mock_get_llm_client, mock_get_s3_client):
    mock_settings.BUCKET_NAME = "test-bucket"
    
    image_bytes = _generate_test_image(100, 100)
    mock_get_s3_client.return_value.get_object.return_value = {"Body": io.BytesIO(image_bytes)}

    # Setup: LLM client throws an exception
    exc = Exception("LLM client connection refused")
    mock_llm_client = MagicMock()
    mock_llm_client.chat.completions.create.side_effect = exc
    mock_get_llm_client.return_value = mock_llm_client
    mock_retry.side_effect = Retry()

    with pytest.raises(Retry):
        process_invoice_task("task-uuid-3", "path/to/invoice.jpg", "http://webhook")

    mock_retry.assert_called_once_with(exc=exc, countdown=60)


def test_scheduled_pod_tasks_are_registered():
    celery_app.loader.import_default_modules()
    assert {"scheduled_pod_start", "scheduled_pod_stop"} <= set(celery_app.tasks)
    for entry in celery_app.conf.beat_schedule.values():
        assert entry["task"] in celery_app.tasks


@patch("tasks.get_runpod_service")
@patch("tasks.settings")
def test_get_llm_client_uses_local_server_without_runpod_key(mock_settings, mock_get_runpod_service):
    mock_settings.RUNPOD_API_KEY = None

    client = get_llm_client()

    assert str(client.base_url).startswith(LOCAL_LLM_URL)
    mock_get_runpod_service.assert_not_called()


@patch("tasks.get_runpod_service")
@patch("tasks.settings")
def test_get_llm_client_uses_pod_url(mock_settings, mock_get_runpod_service):
    mock_settings.RUNPOD_API_KEY = "key"
    mock_get_runpod_service.return_value.model_base_url = "https://pod-1-8080.proxy.runpod.net/v1"

    client = get_llm_client()

    assert str(client.base_url).startswith("https://pod-1-8080.proxy.runpod.net/v1")


@patch("tasks.get_runpod_service")
@patch("tasks.settings")
def test_get_llm_client_raises_without_pod(mock_settings, mock_get_runpod_service):
    mock_settings.RUNPOD_API_KEY = "key"
    mock_get_runpod_service.return_value.model_base_url = None

    with pytest.raises(RunPodError):
        get_llm_client()


@patch("tasks.get_s3_client")
@patch("tasks.get_llm_client")
@patch("tasks.process_invoice_task.retry")
@patch("tasks.settings")
def test_process_invoice_task_retries_when_pod_unavailable(mock_settings, mock_retry, mock_get_llm_client, mock_get_s3_client):
    mock_settings.BUCKET_NAME = "test-bucket"
    mock_get_s3_client.return_value.get_object.return_value = {"Body": io.BytesIO(_generate_test_image(100, 100))}
    exc = RunPodError("No RunPod pod is available to process the invoice.")
    mock_get_llm_client.side_effect = exc
    mock_retry.side_effect = Retry()

    with pytest.raises(Retry):
        process_invoice_task("task-uuid-4", "path/to/invoice.jpg", "http://webhook")

    mock_retry.assert_called_once_with(exc=exc, countdown=60)


@pytest.mark.parametrize("task", [scheduled_pod_start, scheduled_pod_stop])
@patch("scheduler.get_runpod_service")
def test_scheduled_pod_tasks_handle_missing_api_key(mock_get_runpod_service, task):
    mock_get_runpod_service.side_effect = RunPodConfigError("RUNPOD_API_KEY is not configured in environment or settings.")

    task()  # logged, not raised


def test_preprocess_image_applies_exif_orientation():
    # landscape pixels with EXIF orientation 6 (rotate 90°) = portrait photo taken with a phone
    img = Image.new("RGB", (400, 200), color="white")
    exif = Image.Exif()
    exif[0x0112] = 6
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif)

    result = Image.open(io.BytesIO(_preprocess_image(buf.getvalue())))

    assert result.size == (200, 400)


@patch("tasks.get_runpod_service")
@patch("tasks.settings")
def test_get_llm_client_uses_llm_api_key_not_runpod_key(mock_settings, mock_get_runpod_service):
    mock_settings.RUNPOD_API_KEY = "runpod-account-key"
    mock_settings.LLM_API_KEY = "llm-secret"
    mock_get_runpod_service.return_value.model_base_url = "https://pod-1-8080.proxy.runpod.net/v1"

    client = get_llm_client()

    assert client.api_key == "llm-secret"


@patch("tasks.get_s3_client")
@patch("tasks.get_llm_client")
@patch("tasks.process_invoice_task.retry")
@patch("tasks.requests.post")
@patch("tasks.settings")
def test_process_invoice_task_does_not_retry_invalid_model_output(mock_settings, mock_post, mock_retry, mock_get_llm_client, mock_get_s3_client):
    mock_settings.BUCKET_NAME = "test-bucket"
    mock_get_s3_client.return_value.get_object.return_value = {"Body": io.BytesIO(_generate_test_image(100, 100))}
    mock_choice = MagicMock()
    mock_choice.message.content = '{"line_items": "not a list"}'
    mock_get_llm_client.return_value.chat.completions.create.return_value.choices = [mock_choice]

    with pytest.raises(Exception):
        process_invoice_task("task-uuid-5", "path/to/invoice.jpg", "http://webhook")

    mock_retry.assert_not_called()
    mock_post.assert_not_called()
