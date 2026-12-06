"""Extraction variants compared in experiments.

"production" runs exactly the code in src/tasks.py. The other variants change only how the
model is asked; each one returns the same InvoiceData that the webhook sends to the Java backend.
"""
import base64
import json
from dataclasses import dataclass
from typing import Callable

from prompts import INVOICE_EXTRACTION_PROMPT
from schemas import InvoiceData
from tasks import _call_llm, _clean_extracted_data

# Prefix from the official GLM-OCR model card for information extraction:
# "Output the information in the image in the following JSON format:"
OFFICIAL_PREFIX = "请按下列JSON格式输出图中信息:\n"

_LINE_ITEM = {"description": "", "quantity": "", "net_price": "", "net_value": "", "vat_rate": ""}
_SUMMARY = {"total_net": "", "total_vat": "", "total_due": "", "currency": ""}
_DATES = {"issue_date": "", "sale_date": "", "due_date": ""}

FLAT_SCHEMA = {
    "invoice_number": "",
    "iban": "",
    "dates": _DATES,
    "seller": {"name": "", "address": "", "vat_id": ""},
    "buyer": {"name": "", "address": "", "vat_id": ""},
    "line_items": [_LINE_ITEM],
    "summary": _SUMMARY,
}
_ADDRESS = {"street": "", "postal_code": "", "city": "", "country": ""}
STRUCTURED_ADDRESS_SCHEMA = {
    **FLAT_SCHEMA,
    "seller": {"name": "", "address": _ADDRESS, "vat_id": ""},
    "buyer": {"name": "", "address": _ADDRESS, "vat_id": ""},
}


def _official_prompt(schema: dict) -> str:
    return OFFICIAL_PREFIX + json.dumps(schema, indent=4, ensure_ascii=False)


def _blank_to_none(value):
    if isinstance(value, dict):
        return {key: _blank_to_none(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_blank_to_none(item) for item in value]
    if isinstance(value, str) and not value.strip():
        return None
    return value


def _join_address(address):
    """Builds the single address string the backend stores: "street, postal_code city, country"."""
    if not isinstance(address, dict):
        return address
    parts = [
        address.get("street"),
        " ".join(p for p in (address.get("postal_code"), address.get("city")) if p),
        address.get("country"),
    ]
    return ", ".join(p for p in parts if p) or None


def _parse_official(raw_output: str, structured_address: bool) -> InvoiceData:
    data = _blank_to_none(json.loads(_clean_extracted_data(raw_output)))
    if structured_address and isinstance(data, dict):
        for party in ("seller", "buyer"):
            if isinstance(data.get(party), dict):
                data[party]["address"] = _join_address(data[party].get("address"))
    return InvoiceData.model_validate(data)


def _make_call(prompt: str, json_grammar: bool) -> Callable:
    def call(llm_client, img: bytes) -> str:
        image_url = f"data:image/jpeg;base64,{base64.b64encode(img).decode('utf-8')}"
        options = {"response_format": {"type": "json_object"}} if json_grammar else {}
        response = llm_client.chat.completions.create(
            model="glm-ocr",
            temperature=0.0,
            messages=[{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": image_url}},
                {"type": "text", "text": prompt},
            ]}],
            **options,
        )
        return response.choices[0].message.content
    return call


@dataclass(frozen=True)
class Variant:
    prompt: str
    call: Callable[[object, bytes], str]
    parse: Callable[[str], InvoiceData]


def _official(structured_address: bool, json_grammar: bool) -> Variant:
    prompt = _official_prompt(STRUCTURED_ADDRESS_SCHEMA if structured_address else FLAT_SCHEMA)
    return Variant(prompt, _make_call(prompt, json_grammar),
                   lambda raw: _parse_official(raw, structured_address))


ADDRESS_RULE = "Copy addresses completely, including the country if it is printed.\n"
ADDRESS_RULE_PROMPT = INVOICE_EXTRACTION_PROMPT.replace(
    "If any information is missing, leave the field null.\n",
    "If any information is missing, leave the field null.\n" + ADDRESS_RULE,
)
assert ADDRESS_RULE_PROMPT != INVOICE_EXTRACTION_PROMPT

VARIANTS = {
    "production": Variant(
        INVOICE_EXTRACTION_PROMPT, _call_llm,
        lambda raw: InvoiceData.model_validate_json(_clean_extracted_data(raw)),
    ),
    "address-rule": Variant(
        ADDRESS_RULE_PROMPT, _make_call(ADDRESS_RULE_PROMPT, json_grammar=True),
        lambda raw: InvoiceData.model_validate_json(_clean_extracted_data(raw)),
    ),
    "official": _official(structured_address=False, json_grammar=True),
    "official-address": _official(structured_address=True, json_grammar=True),
    "official-address-nogrammar": _official(structured_address=True, json_grammar=False),
}
