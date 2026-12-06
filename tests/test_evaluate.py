import json
from types import SimpleNamespace

from openai import OpenAIError
from PIL import Image

from evaluate import WARMUP_REQUESTS, evaluate, load_dataset


class FakeLLMClient:
    def __init__(self, answers):
        self.answers = iter(["{}"] * WARMUP_REQUESTS + answers)
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        answer = next(self.answers)
        if isinstance(answer, Exception):
            raise answer
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=answer))])


def make_dataset(directory, count):
    for index in range(count):
        Image.new("RGB", (50, 50), "white").save(directory / f"doc{index}.png")
        (directory / f"doc{index}.json").write_text(json.dumps({"file": f"doc{index}.png"}))


def read_predictions(run_dir):
    return [json.loads(line) for line in (run_dir / "predictions.jsonl").read_text().splitlines()]


def test_records_each_outcome_and_resumes_only_model_failures(tmp_path):
    make_dataset(tmp_path, 3)
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    docs = load_dataset(tmp_path)

    client = FakeLLMClient(['{"invoice_number": "A1"}', "not json", OpenAIError("pod down")])
    evaluate(docs, tmp_path, run_dir, client, limit=None, max_cost_usd=1, cost_per_hr=0)
    records = read_predictions(run_dir)
    assert [r["error_stage"] for r in records] == [None, "validation", "inference"]
    assert records[0]["prediction"]["invoice_number"] == "A1"

    evaluate(docs, tmp_path, run_dir, FakeLLMClient(["{}"]), limit=None, max_cost_usd=1, cost_per_hr=0)
    records = read_predictions(run_dir)
    assert len(records) == 4
    assert records[-1]["file"] == records[2]["file"]
    assert records[-1]["error_stage"] is None
