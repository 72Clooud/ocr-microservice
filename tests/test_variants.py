import json

import pytest

from variants import VARIANTS

ADDRESS = {"street": "42 Domaniewska St", "postal_code": "02-672", "city": "Warsaw", "country": "Poland"}
OFFICIAL_ANSWER = {
    "invoice_number": "61/09/2026",
    "iban": "",
    "dates": {"issue_date": "2026-09-19", "sale_date": "", "due_date": ""},
    "seller": {"name": "InnoSoft", "address": ADDRESS, "vat_id": "PL5251234560"},
    "buyer": {"name": "", "address": {"street": "", "postal_code": "", "city": "", "country": ""}, "vat_id": ""},
    "line_items": [{"description": "Monitor", "quantity": 2, "net_price": 10.5, "net_value": 21, "vat_rate": 23}],
    "summary": {"total_net": 21, "total_vat": 4.83, "total_due": 25.83, "currency": "PLN"},
}
PRODUCTION_KEYS = VARIANTS["production"].parse(json.dumps({})).model_dump().keys()


def test_structured_address_is_joined_and_blanks_become_null():
    data = VARIANTS["official-address"].parse("```json\n" + json.dumps(OFFICIAL_ANSWER) + "\n```").model_dump()
    assert data["seller"]["address"] == "42 Domaniewska St, 02-672 Warsaw, Poland"
    assert data["buyer"] == {"name": None, "address": None, "vat_id": None}
    assert data["iban"] is None
    assert data["dates"]["due_date"] is None


@pytest.mark.parametrize("name", VARIANTS)
def test_every_variant_returns_the_payload_the_backend_expects(name):
    answer = OFFICIAL_ANSWER
    if not name.startswith("official-address"):
        answer = dict(answer, seller=dict(answer["seller"], address="42 Domaniewska St"),
                      buyer=dict(answer["buyer"], address=""))
    assert VARIANTS[name].parse(json.dumps(answer)).model_dump().keys() == PRODUCTION_KEYS
