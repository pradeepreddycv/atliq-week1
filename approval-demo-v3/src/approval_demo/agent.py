"""Builds the agent from ``spec/agent.yaml``.

The spec is the source of truth for the workflow. To customise behaviour, edit the spec, or change the small
modules this file wires in: ``tools.py`` (tool implementations), ``guardrails.py``, ``policies.py`` and
``budgets.py`` (each defaults to what the spec says).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from atliq.agents.workflow import Workflow

from . import budgets, guardrails, policies, settings, tools

SPEC_PATH = Path(__file__).resolve().parents[2] / "spec" / "agent.yaml"


def load_spec() -> dict[str, Any]:
    """The spec document this project was exported from."""
    loaded: dict[str, Any] = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
    return loaded


def build() -> Workflow:
    """A fresh workflow (tests build one per run so nothing leaks between them)."""
    cfg = settings.load()
    doc = load_spec()
    registry = settings.build_registry(cfg)
    budget, ledgers = budgets.build_budget(doc, cfg)
    return Workflow.from_spec(
        doc,
        tools=tools.build_tools(cfg),
        registry=registry,
        price_table=budgets.build_prices(registry),
        guardrails=guardrails.build_guardrails(doc),
        approvals=policies.build_policy(doc),
        budget=budget,
        ledgers=ledgers,
        principal_signer=settings.build_principal_signer(cfg),
    )


#: The entrypoint named in ``atliq.toml``.
agent = build()
