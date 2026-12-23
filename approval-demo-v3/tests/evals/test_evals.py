"""Runs the ``smoke`` case of tests/evals/dataset.jsonl with EvalRunner, driven by a mock model.
The other cases (inputs of recent runs, when the project was exported with them) are for ``atliq eval`` against your real
model: add expected outputs to them there."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from atliq.testing import Dataset, EvalRunner
from atliq.testing.evaluators import CaseOutcome, EvaluatorResult
from atliq.testing.paths import enumerate_paths, scripted_overrides

from approval_demo.agent import build, load_spec

SPEC = load_spec()


class Completed:
    """Passes when the run finished."""

    name = "completed"

    async def evaluate(self, case: Any, outcome: CaseOutcome) -> EvaluatorResult:
        ok = outcome.result is not None and outcome.result.status == "completed"
        return EvaluatorResult(self.name, ok, 1.0 if ok else 0.0, "" if ok else str(outcome.error or "did not complete"))


async def test_dataset_smoke() -> None:
    dataset = Dataset.from_jsonl(Path(__file__).with_name("dataset.jsonl")).filter("smoke")
    workflow = build()
    with workflow.override(**scripted_overrides(SPEC, enumerate_paths(SPEC)[0])):
        report = await EvalRunner(workflow, dataset, [Completed()], concurrency=1).run()
    assert report.total == len(dataset) and report.pass_rate == 1.0, report.to_json()
