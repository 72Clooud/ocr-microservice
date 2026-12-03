import copy

import pytest

from metrics import classify, evaluate_document

EXPECTED = {
    "invoice_number": "61/09/2026",
    "iban": "PL22 1876 7534 0139 3671 0779 7166",
    "dates": {"issue_date": "2026-09-19", "sale_date": "2026-09-18", "due_date": None},
    "seller": {"name": "InnoSoft Systems Sp. z o.o.", "address": "42 Domaniewska St, 02-672 Warsaw, Poland",
               "vat_id": "PL5251234560"},
    "buyer": {"name": None, "address": None, "vat_id": "PL7792451382"},
    "line_items": [
        {"description": "CloudRepo Enterprise", "quantity": 33.0, "net_price": 944.45, "net_value": 31166.85,
         "vat_rate": 23},
        {"description": "InnoCloud Usage", "quantity": 2587.88, "net_price": 0.4025, "net_value": 1041.62,
         "vat_rate": 23},
    ],
    "summary": {"total_net": 32208.47, "total_vat": 7407.95, "total_due": 39616.42, "currency": "PLN"},
}


@pytest.mark.parametrize("kind, expected, predicted, status", [
    ("amount", 39616.42, "39616.42", "correct"),
    ("amount", 33.0, 33, "correct"),
    ("amount", 39616.42, "39,616.42", "wrong"),  # Java's BigDecimal rejects it, the webhook would fail
    ("amount", 23, 0.23, "wrong"),
    ("amount", 39616.42, 39616.43, "wrong"),
    ("iban", "PL22 1876 7534", "PL2218767534", "correct"),
    ("text", "2026-09-19", "19.09.2026", "wrong"),
    ("text", "42 Domaniewska St, 02-672 Warsaw, Poland", "42 Domaniewska St\n02-672 Warsaw, Poland", "correct"),
    ("text", "42 Domaniewska St, 02-672 Warsaw, Poland", "42 Domaniewska St, 02-672 Warsaw", "wrong"),
    ("text", "PL5251234560", "PL 5251234560", "wrong"),  # the backend looks suppliers up by the exact VAT ID
    ("text", "X1", None, "missed"),
    ("text", "X1", "  ", "missed"),
    ("text", None, "X1", "hallucinated"),
    ("text", None, None, "skipped"),
])
def test_classify(kind, expected, predicted, status):
    assert classify(kind, expected, predicted) == status


def statuses(rows):
    return {(row["field"], row["item"]): row["status"] for row in rows}


def test_perfect_prediction():
    rows, items_match = evaluate_document(EXPECTED, copy.deepcopy(EXPECTED))
    assert items_match
    assert {row["status"] for row in rows} == {"correct", "skipped"}


def test_line_items_are_matched_by_position():
    prediction = copy.deepcopy(EXPECTED)
    prediction["line_items"] = [EXPECTED["line_items"][1]]
    rows, items_match = evaluate_document(EXPECTED, prediction)
    result = statuses(rows)
    assert not items_match
    assert result[("line_items.description", 0)] == "wrong"
    assert result[("line_items.description", 1)] == "missed"


def test_extra_and_empty_template_items():
    prediction = copy.deepcopy(EXPECTED)
    empty_item = dict.fromkeys(EXPECTED["line_items"][0])
    prediction["line_items"] += [{"description": "Shipping", "quantity": 1, "net_price": 10, "net_value": 10,
                                  "vat_rate": 23}, empty_item]
    rows, items_match = evaluate_document(EXPECTED, prediction)
    assert not items_match
    assert statuses(rows)[("line_items.description", 2)] == "hallucinated"
    assert ("line_items.description", 3) not in statuses(rows)


def test_no_prediction():
    rows, items_match = evaluate_document(EXPECTED, None)
    assert not items_match
    assert {row["status"] for row in rows} == {"missed", "skipped"}
