"""Guardrail configuration. Defaults to the guardrails named in ``spec/agent.yaml``."""

from __future__ import annotations

from typing import Any

from atliq.agents.workflow import guardrails_from_spec
from atliq.guardrails import Guardrails


def build_guardrails(doc: dict[str, Any]) -> Guardrails | None:
    """Return the guardrails to use. Replace this with code to add custom guardrails
    (``@atliq.guardrails.guardrail``); code-native guardrails cannot be written back to the spec."""
    return guardrails_from_spec(doc["spec"].get("guardrails"))
