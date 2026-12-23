"""Tool implementations, bound by name to the tools listed in ``spec/agent.yaml``.

A tool without a definition is a REST call to ``TOOLS_URL`` (``POST /<tool name>``) carrying the idempotency key,
run and trace headers. Replace an entry with a Python function decorated with ``@atliq.agents.tool`` when the
logic lives in this project, or point it at another endpoint.
"""

from __future__ import annotations

from atliq.agents import RetryPolicy
from atliq.agents.rest import RestTool
from atliq.agents.tools import Tool

from .settings import Settings


def build_tools(cfg: Settings) -> dict[str, Tool]:
    out: dict[str, Tool] = {}
    out['lookup_order'] = RestTool(
        'lookup_order',
        'GET',
        'http://example-tools:8810/tools/lookup_order',
        params_schema={'additionalProperties': False,
 'properties': {'order_id': {'type': 'string'}},
 'required': ['order_id'],
 'type': 'object'},
        description='Look up an order: its total and status.',
    )
    out['issue_refund'] = RestTool(
        'issue_refund',
        'POST',
        'http://example-tools:8810/tools/issue_refund',
        params_schema={'additionalProperties': False,
 'properties': {'amount': {'type': 'number'}, 'order_id': {'type': 'string'}},
 'required': ['order_id', 'amount'],
 'type': 'object'},
        description='Refund an amount on an order.',
        side_effects='write',
        idempotent=True,
        retry=RetryPolicy.from_dict({'backoff_s': 0.5, 'max_attempts': 3, 'retry_on': ['Http5xx', 'Timeout']}),
    )
    return out
