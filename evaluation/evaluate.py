"""Runs the production OCR pipeline on a generated dataset with the model on a RunPod pod.

The pod must be running with the model loaded. It is stopped at the end unless --keep-pod.
Run from the repository root (also for metrics.py) with src on the path, as in the Dockerfile:
    PYTHONPATH=src uv run python evaluation/evaluate.py --dataset ../invoices_generator/output \
        --pod-id <id> --name full --limit 5 --keep-pod
"""
import argparse
import hashlib
import json
import logging
import random
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
from openai import OpenAI, OpenAIError
import metrics
from config import settings
from runpod.client import RunPodClient
from runpod.constants import LLM_URL_TEMPLATE
from tasks import _file_to_image
from variants import VARIANTS, Variant

RESULTS_DIR = Path(__file__).resolve().parent / "results"
# A fixed shuffle mixes suppliers, templates and formats, so a --limit sample is still varied.
DATASET_ORDER_SEED = 0
WARMUP_REQUESTS = 2
REQUEST_TIMEOUT_SECONDS = 120
MAX_CONSECUTIVE_ERRORS = 5

# tasks.py configures INFO logging; httpx would log every request and break the progress line.
logging.getLogger("httpx").setLevel(logging.WARNING)


def load_dataset(dataset_dir: Path) -> list[dict]:
    docs = [{"ground_truth": path.name, "file": json.loads(path.read_text(encoding="utf-8"))["file"]}
            for path in sorted(dataset_dir.glob("*.json"))]
    random.Random(DATASET_ORDER_SEED).shuffle(docs)
    return docs


def load_finished(predictions_path: Path) -> set[str]:
    """Documents already evaluated; those that failed on the model call are retried."""
    if not predictions_path.exists():
        return set()
    lines = predictions_path.read_text(encoding="utf-8").splitlines()
    records = {record["file"]: record for record in map(json.loads, filter(str.strip, lines))}
    return {file for file, record in records.items() if record["error_stage"] != "inference"}


def check_pod(client: RunPodClient, pod_id: str) -> dict:
    pod = client.get_pod(pod_id)
    if not pod or pod.get("status") != "RUNNING":
        sys.exit(f"Pod {pod_id} is not running; start it first (admin panel or /api/v1/pod/start).")
    if not client.is_health_ready(pod_id, timeout=10):
        sys.exit("The pod is running, but the model is not loaded yet (/health). Run again in a moment.")
    # The same fields RunPodService.get_status reads for the admin panel.
    return {"gpu": pod["gpu"]["id"], "cost_per_hr": float(pod["cost"])}


def get_server_build(base_url: str, api_key: str) -> str:
    """The llama.cpp build the pod really runs, so the results can be tied to one server version."""
    response = requests.get(f"{base_url.removesuffix('/v1')}/props",
                            headers={"Authorization": f"Bearer {api_key}"}, timeout=10)
    response.raise_for_status()
    return response.json()["build_info"]


def prepare_run_dir(run_dir: Path, config: dict, prompt: str) -> None:
    config_path = run_dir / "config.json"
    if config_path.exists():
        previous = json.loads(config_path.read_text(encoding="utf-8"))
        changed = [key for key in ("dataset", "variant", "prompt_sha256", "gpu", "server_build")
                   if previous.get(key) != config[key]]
        if changed:
            sys.exit(f"Run '{run_dir.name}' was made with a different {', '.join(changed)}; use another --name.")
        print(f"Resuming run '{run_dir.name}'.")
        return
    run_dir.mkdir(parents=True)
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")


def process_document(doc: dict, dataset_dir: Path, llm_client, variant: Variant) -> dict:
    record = {"file": doc["file"], "ground_truth": doc["ground_truth"], "error_stage": None, "error": None,
              "t_preprocess": None, "t_inference": None, "raw_output": None, "prediction": None}

    start = time.perf_counter()
    img = _file_to_image((dataset_dir / doc["file"]).read_bytes())
    preprocessed = time.perf_counter()
    record["t_preprocess"] = preprocessed - start

    try:
        raw_output = variant.call(llm_client, img)
    except OpenAIError as exc:
        record.update(error_stage="inference", error=str(exc))
        return record
    record.update(raw_output=raw_output, t_inference=time.perf_counter() - preprocessed)

    try:
        # The same InvoiceData the webhook sends to the Java backend.
        record["prediction"] = variant.parse(raw_output).model_dump()
    except ValueError as exc:  # invalid JSON or pydantic ValidationError
        record.update(error_stage="validation", error=str(exc))
    return record


def evaluate(docs: list[dict], dataset_dir: Path, run_dir: Path, llm_client,
             limit: int | None, max_cost_usd: float, cost_per_hr: float,
             variant: Variant = VARIANTS["production"]) -> None:
    predictions_path = run_dir / "predictions.jsonl"
    finished = load_finished(predictions_path)
    pending = [doc for doc in docs if doc["file"] not in finished][:limit]
    print(f"Dataset: {len(docs)} documents, already done: {len(finished)}, to process now: {len(pending)}")
    if not pending:
        return

    start = time.monotonic()

    def cost() -> float:
        return (time.monotonic() - start) / 3600 * cost_per_hr

    warmup_image = _file_to_image((dataset_dir / pending[0]["file"]).read_bytes())
    for _ in range(WARMUP_REQUESTS):
        variant.call(llm_client, warmup_image)

    durations, consecutive_errors = [], 0
    with open(predictions_path, "a", encoding="utf-8") as out:
        for index, doc in enumerate(pending, start=1):
            if cost() >= max_cost_usd:
                print(f"\nBudget of {max_cost_usd}$ reached. Stopping.")
                break
            record = process_document(doc, dataset_dir, llm_client, variant)
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            out.flush()
            print(f"\r[{index}/{len(pending)}] {record['error_stage'] or 'ok'} | cost {cost():.3f}$",
                  end="", flush=True)

            if record["error_stage"] == "inference":
                consecutive_errors += 1
                if consecutive_errors == MAX_CONSECUTIVE_ERRORS:
                    print(f"\n{consecutive_errors} model errors in a row ({record['error']}). Stopping.")
                    break
            else:
                consecutive_errors = 0
                durations.append(record["t_preprocess"] + record["t_inference"])

    remaining = len(docs) - len(load_finished(predictions_path))
    print(f"\nSession: {(time.monotonic() - start) / 60:.1f} min, {cost():.3f}$.")
    if durations and remaining:
        per_document = sum(durations) / len(durations)
        print(f"Remaining {remaining} documents: about {remaining * per_document / 60:.0f} min, "
              f"{remaining * per_document / 3600 * cost_per_hr:.2f}$.")


def main():
    parser = argparse.ArgumentParser(description="Evaluate the OCR pipeline on a generated invoice dataset.")
    parser.add_argument("--dataset", type=Path, required=True, help="Generator output directory.")
    parser.add_argument("--name", required=True, help="Run name; results go to evaluation/results/<name>.")
    parser.add_argument("--pod-id", required=True, help="Running RunPod pod with the model server.")
    parser.add_argument("--limit", type=int, help="Process at most N documents in this session.")
    parser.add_argument("--max-cost-usd", type=float, default=3.0, help="Stop when this session costs more.")
    parser.add_argument("--keep-pod", action="store_true", help="Do not stop the pod at the end.")
    parser.add_argument("--variant", choices=VARIANTS, default="production",
                        help="Extraction variant from evaluation/variants.py (default: the production code).")
    args = parser.parse_args()

    dataset_dir = args.dataset.resolve()
    docs = load_dataset(dataset_dir)
    variant = VARIANTS[args.variant]
    run_dir = RESULTS_DIR / args.name
    pod_client = RunPodClient(api_key=settings.RUNPOD_API_KEY)
    pod = check_pod(pod_client, args.pod_id)
    llm_url = LLM_URL_TEMPLATE.format(pod_id=args.pod_id)
    prepare_run_dir(run_dir, {
        "name": args.name,
        # Relative to the repository root, so the results can be recomputed on another machine.
        "dataset": args.dataset.as_posix(),
        "dataset_size": len(docs),
        "variant": args.variant,
        "prompt_sha256": hashlib.sha256(variant.prompt.encode("utf-8")).hexdigest()[:12],
        **pod,
        "server_build": get_server_build(llm_url, settings.LLM_API_KEY),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }, variant.prompt)
    llm_client = OpenAI(base_url=llm_url, api_key=settings.LLM_API_KEY,
                        timeout=REQUEST_TIMEOUT_SECONDS, max_retries=0)

    try:
        evaluate(docs, dataset_dir, run_dir, llm_client, args.limit, args.max_cost_usd, pod["cost_per_hr"],
                 variant)
    except KeyboardInterrupt:
        print("\nInterrupted. Finished documents are saved; run the same command again to resume.")
    finally:
        if args.keep_pod:
            print(f"Pod {args.pod_id} is still running (--keep-pod). Remember to stop it.")
        else:
            pod_client.stop_pod(args.pod_id)
            print(f"Pod {args.pod_id} stopped.")

    if (run_dir / "predictions.jsonl").exists():
        summary = metrics.compute(run_dir)
        print(metrics.describe(summary, run_dir))


if __name__ == "__main__":
    main()
