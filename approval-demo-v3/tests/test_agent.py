"""One test per path through the workflow, run offline with a mock model and scripted tools."""

from __future__ import annotations

import pytest
from atliq.agents import Principal
from atliq.agents.spec import validate_spec
from atliq.testing.paths import enumerate_paths, executed_steps, run_path

from approval_demo.agent import build, load_spec

SPEC = load_spec()
PATHS = enumerate_paths(SPEC)


def test_spec_is_valid() -> None:
    assert validate_spec(SPEC).ok


def test_spec_round_trips() -> None:
    wf = build()
    steps = wf.to_spec()["spec"]["workflow"]["steps"]
    assert [(s["id"], s["type"]) for s in steps] == [(s["id"], s["type"]) for s in SPEC["spec"]["workflow"]["steps"]]
    assert wf.to_spec()["spec"]["workflow"]["start"] == SPEC["spec"]["workflow"]["start"]


@pytest.mark.parametrize("path", PATHS, ids=[p.id for p in PATHS])
async def test_workflow_path(path) -> None:  # type: ignore[no-untyped-def]
    result = await run_path(build(), path, spec=SPEC, principal=Principal("tester", ["care"]))
    assert result.status == "completed"
    assert executed_steps(result) == path.steps
