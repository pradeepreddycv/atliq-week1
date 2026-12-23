"""Approval policy. Defaults to the policy in ``spec/agent.yaml`` (``spec.approvals.policy``)."""

from __future__ import annotations

from typing import Any

from atliq.agents import ApprovalPolicy
from atliq.agents.workflow import approvals_from_spec


def build_policy(doc: dict[str, Any]) -> ApprovalPolicy | None:
    """The agent-level policy for tool calls made by ``agent`` steps. Build one in code with
    ``atliq.agents.approvals`` predicates (``Tool``, ``Arg``, ``Ctx``) if the spec cannot express it."""
    return approvals_from_spec(doc["spec"].get("approvals"))
