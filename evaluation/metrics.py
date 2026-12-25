"""Computes OCR accuracy, speed and cost metrics for an evaluation run.

A field is correct when the application would store the right value: amounts must be
numbers (or numeric strings) that Java parses as BigDecimal, other values are compared
exactly after normalising whitespace and commas, so dates must be ISO (LocalDate.parse).

Usage: uv run python evaluation/metrics.py evaluation/results/<run>
"""
import argparse
import json
from decimal import Decimal, InvalidOperation
from itertools import zip_longest
from pathlib import Path

import pandas as pd

# Path in the InvoiceData schema -> (comparison kind, stored by the backend).
FIELDS = {
    "invoice_number": ("text", True),
    "iban": ("iban", True),
    "dates.issue_date": ("text", True),
    "dates.sale_date": ("text", False),
    "dates.due_date": ("text", False),
    "seller.name": ("text", True),
    "seller.address": ("text", True),
    "seller.vat_id": ("text", True),
    "buyer.name": ("text", False),
    "buyer.address": ("text", False),
    "buyer.vat_id": ("text", False),
    "summary.total_net": ("amount", True),
    "summary.total_vat": ("amount", False),
    "summary.total_due": ("amount", True),
    "summary.currency": ("text", True),
}
ITEM_FIELDS = {
    "description": "text",
    "quantity": "amount",
    "net_price": "amount",
    "net_value": "amount",
    "vat_rate": "amount",
}
ACCOUNTING_FIELDS = [
    "invoice_number", "dates.issue_date", "seller.vat_id",
    "summary.total_net", "summary.total_vat", "summary.total_due", "summary.currency",
    "line_items.quantity", "line_items.net_price", "line_items.net_value", "line_items.vat_rate",
]
# A document passes when every field of the set is read without a mistake.
FIELD_SETS = {
    "accounting": ACCOUNTING_FIELDS,
    "accounting_descriptions": ACCOUNTING_FIELDS + ["line_items.description"],
    # The backend needs these only for the first invoice of a supplier, later it finds them by the VAT ID.
    "accounting_seller": ACCOUNTING_FIELDS + ["seller.name", "seller.address", "iban"],
}
FIELD_ORDER = list(FIELDS) + [f"line_items.{name}" for name in ITEM_FIELDS]
STATUSES = ["correct", "wrong", "missed", "hallucinated", "skipped"]
GROUPS = {"format": "Format dokumentu", "template": "Szablon", "augmentation": "Zniekształcenie (faktury JPG)",
          "augmentation_count": "Liczba zniekształceń (faktury JPG)"}


def is_empty(value) -> bool:
    if isinstance(value, str):
        return not value.strip()
    return value is None or pd.isna(value)


def normalize(kind: str, value):
    if kind == "amount":
        # Raises for values Java's BigDecimal rejects too, e.g. "1,234.56" or "23%".
        return Decimal(str(value))
    if kind == "iban":
        # Printed in groups of 4, the same account without spaces.
        return "".join(str(value).split())
    return " ".join(str(value).replace(",", " ").split())


def classify(kind: str, expected, predicted) -> str:
    """correct / wrong / missed (value not read) / hallucinated (value not on the document) / skipped."""
    if is_empty(expected):
        return "skipped" if is_empty(predicted) else "hallucinated"
    if is_empty(predicted):
        return "missed"
    try:
        return "correct" if normalize(kind, predicted) == normalize(kind, expected) else "wrong"
    except InvalidOperation:
        return "wrong"


def _flatten(data: dict | None) -> dict:
    return pd.json_normalize(data).iloc[0].to_dict() if data else {}


def evaluate_document(expected: dict, prediction: dict | None) -> tuple[list[dict], bool]:
    """Returns one row per field and whether the number of line items matches."""
    flat_expected, flat_predicted = _flatten(expected), _flatten(prediction)
    rows = [
        {"field": path, "item": None, "app_field": app_field,
         "expected": flat_expected.get(path), "predicted": flat_predicted.get(path),
         "status": classify(kind, flat_expected.get(path), flat_predicted.get(path))}
        for path, (kind, app_field) in FIELDS.items()
    ]

    expected_items = expected.get("line_items") or []
    # The prompt template contains one all-null item; the model may return it unchanged.
    predicted_items = [item for item in ((prediction or {}).get("line_items") or [])
                       if not all(is_empty(value) for value in item.values())]
    # Matched by position: the model reads the table top to bottom, like the document.
    for index, (exp_item, pred_item) in enumerate(zip_longest(expected_items, predicted_items, fillvalue={})):
        for name, kind in ITEM_FIELDS.items():
            rows.append({"field": f"line_items.{name}", "item": index, "app_field": True,
                         "expected": exp_item.get(name), "predicted": pred_item.get(name),
                         "status": classify(kind, exp_item.get(name), pred_item.get(name))})
    return rows, len(expected_items) == len(predicted_items)


def group_table(docs: pd.DataFrame, column: str) -> pd.DataFrame:
    grouped = docs.explode(column).dropna(subset=[column]).groupby(column)
    return pd.DataFrame({
        "documents": grouped.size(),
        "field_accuracy": grouped.fields_correct.sum() / grouped.fields_evaluated.sum(),
        **{name: grouped[name].mean() for name in FIELD_SETS},
    })


def count_statuses(fields: pd.DataFrame) -> pd.DataFrame:
    counts = pd.crosstab(fields.field, fields.status).reindex(index=FIELD_ORDER, columns=STATUSES, fill_value=0)
    counts.loc["(wszystkie pola)"] = counts.sum()
    counts["accuracy"] = counts.correct / (counts.correct + counts.wrong + counts.missed)
    counts["app_field"] = [FIELDS.get(f, (None, True))[1] for f in FIELD_ORDER] + [None]
    return counts


def document_rates(docs: pd.DataFrame) -> dict:
    return {"evaluated": len(docs), **docs[["json_valid", *FIELD_SETS, "fully_read", "items_match"]]
            .astype(float).mean().to_dict()}


def compute(run_dir: Path) -> dict:
    config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    dataset_dir = Path(config["dataset"])
    lines = (run_dir / "predictions.jsonl").read_text(encoding="utf-8").splitlines()
    records = {record["file"]: record for record in map(json.loads, filter(str.strip, lines))}

    field_rows, doc_rows = [], []
    for record in records.values():
        ground_truth = json.loads((dataset_dir / record["ground_truth"]).read_text(encoding="utf-8"))
        rows, items_match = evaluate_document(ground_truth["expected"], record["prediction"])
        field_rows += [{"file": record["file"], **row} for row in rows]
        is_receipt = ground_truth["template"].startswith("receipt")
        distortions = None if is_receipt else ground_truth["distortions"]
        doc_rows.append({
            "file": record["file"],
            "is_receipt": is_receipt,
            "format": "receipt" if is_receipt else Path(ground_truth["file"]).suffix.lstrip("."),
            "template": ground_truth["template"],
            "augmentation": (distortions["augmentations"] or ["none"]) if distortions else [],
            "augmentation_count": len(distortions["augmentations"]) if distortions else None,
            "items_match": items_match,
            "json_valid": record["error_stage"] is None,
            **{key: record[key] for key in ("error_stage", "t_preprocess", "t_inference")},
        })

    fields = pd.DataFrame(field_rows)
    docs = pd.DataFrame(doc_rows).set_index("file")
    fields["ok"] = fields.status.isin(["correct", "skipped"])
    by_file = fields.groupby("file")
    docs["fully_read"] = by_file.ok.all()
    for name, field_set in FIELD_SETS.items():
        docs[name] = fields[fields.field.isin(field_set)].groupby("file").ok.all()
    docs["fields_correct"] = (fields.status == "correct").groupby(fields.file).sum()
    docs["fields_evaluated"] = fields.status.isin(["correct", "wrong", "missed"]).groupby(fields.file).sum()

    # Receipts have a different layout and only gross prices, so invoices are also reported separately.
    invoices = docs[~docs.is_receipt]
    counts = count_statuses(fields[fields.file.isin(invoices.index)])

    timed = docs[docs.t_inference.notna() & (docs.error_stage != "inference")]
    seconds = pd.DataFrame({
        "preprocess": timed.t_preprocess,
        "inference": timed.t_inference,
        "total": timed.t_preprocess + timed.t_inference,
    }).astype(float)
    # The median is not distorted by a single stalled document, e.g. when the evaluating computer sleeps.
    median_total = seconds.total.median()

    summary = {
        "run": {key: config[key] for key in ("name", "dataset_size", "prompt_sha256", "gpu", "cost_per_hr")}
        | {"server_build": config.get("server_build")},
        "inference_errors": int((docs.error_stage == "inference").sum()),
        "documents": {"invoices": document_rates(invoices), "all": document_rates(docs)},
        "fields": counts.to_dict("index"),
        "groups": {column: group_table(docs, column).to_dict("index") for column in GROUPS},
        "speed": {
            "seconds": seconds.describe(percentiles=[0.5, 0.95]).T[["mean", "50%", "95%", "max"]].to_dict("index"),
            "documents_per_hour": 3600 / median_total,
            "usd_per_1000_documents": median_total / 3600 * config["cost_per_hr"] * 1000,
        },
    }

    fields.drop(columns="ok").to_csv(run_dir / "fields.csv", index=False)
    (run_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, default=lambda value: value.item()), encoding="utf-8")
    (run_dir / "summary.md").write_text(render_markdown(summary, counts, docs), encoding="utf-8")
    return summary


def pct(value) -> str:
    return "-" if value is None or pd.isna(value) else f"{value:.1%}"


def render_markdown(summary: dict, counts: pd.DataFrame, docs: pd.DataFrame) -> str:
    run, documents, speed = summary["run"], summary["documents"], summary["speed"]
    document_table = pd.DataFrame({
        f"{title} ({documents[key]['evaluated']})": {
            "Poprawny JSON": pct(documents[key]["json_valid"]),
            "Zgodna liczba pozycji": pct(documents[key]["items_match"]),
            "Dane księgowe": pct(documents[key]["accounting"]),
            "Dane księgowe i opisy pozycji": pct(documents[key]["accounting_descriptions"]),
            "Dane księgowe i dane dostawcy": pct(documents[key]["accounting_seller"]),
            "Wszystkie pola": pct(documents[key]["fully_read"]),
        } for key, title in (("invoices", "Faktury"), ("all", "Wszystkie dokumenty"))
    })

    field_table = counts.rename(columns={"correct": "Poprawne", "wrong": "Błędne", "missed": "Pominięte",
                                         "hallucinated": "Zmyślone"})
    field_table.insert(0, "Trafność", counts.accuracy.map(pct))
    field_table.insert(1, "W aplikacji", counts.app_field.map({True: "tak", False: "nie"}).fillna(""))
    field_table = field_table.drop(columns=["skipped", "accuracy", "app_field"])
    field_table.index.name = "Pole"

    sections = [
        f"# Wyniki ewaluacji: {run['name']}\n\n"
        f"GPU: {run['gpu']} ({run['cost_per_hr']} $/h), zbiór: {run['dataset_size']} dokumentów, "
        f"ocenionych: {documents['all']['evaluated']}, prompt: `{run['prompt_sha256']}`, "
        f"llama.cpp: {run['server_build'] or '-'}, błędy wywołania modelu: {summary['inference_errors']}",
        "## Dokumenty odczytane bez błędu\n\n" + document_table.to_markdown(),
        "## Pola (faktury)\n\n" + field_table.to_markdown(),
    ]
    for column, title in GROUPS.items():
        table = group_table(docs, column)
        for metric in ("field_accuracy", *FIELD_SETS):
            table[metric] = table[metric].map(pct)
        table.columns = ["Dokumenty", "Trafność pól", "Dane księgowe", "Księgowe i opisy",
                         "Księgowe i dostawcy"]
        table.index.name = "Grupa"
        sections.append(f"## {title}\n\n" + table.to_markdown())

    seconds = pd.DataFrame(speed["seconds"]).T.round(3)
    seconds.index = seconds.index.map({"preprocess": "Przygotowanie obrazu", "inference": "Inferencja modelu",
                                       "total": "Razem"})
    seconds.columns = ["Średnia [s]", "p50 [s]", "p95 [s]", "Maks. [s]"]
    sections.append(
        "## Szybkość i koszt\n\n" + seconds.to_markdown() + "\n\n"
        f"Przy medianie czasu: przepustowość {speed['documents_per_hour']:.0f} dokumentów/h, "
        f"koszt 1000 dokumentów: {speed['usd_per_1000_documents']:.2f} $"
    )
    return "\n\n".join(sections) + "\n"


def describe(summary: dict, run_dir: Path) -> str:
    return (f"Invoices with correct accounting data: {pct(summary['documents']['invoices']['accounting'])}, "
            f"field accuracy: {pct(summary['fields']['(wszystkie pola)']['accuracy'])}. "
            f"Results: {run_dir / 'summary.md'}")


def main():
    parser = argparse.ArgumentParser(description="Compute OCR evaluation metrics for a run directory.")
    parser.add_argument("run_dir", type=Path)
    args = parser.parse_args()
    summary = compute(args.run_dir)
    print(describe(summary, args.run_dir))


if __name__ == "__main__":
    main()
