# Refund with approval

Looks up an order and refunds it. Refunds above 5000 need a finance lead; above 50000 they need two approvers.

This project was rendered by `atliq-sdk` 1.0.0 from the agent spec `approval-demo`. It runs the same
engine as Atliq AgentBuilder, so a run here behaves like a run on the platform (same steps, tool calls,
approvals and output).

## Layout

| Path | What it is |
|---|---|
| `spec/agent.yaml` | The workflow, guardrails, budget and approval policy. The source of truth. |
| `src/approval_demo/agent.py` | Loads the spec with `Workflow.from_spec`; the entrypoint is `approval_demo.agent:agent`. |
| `src/approval_demo/tools.py` | Tool implementations (`lookup_order`, `issue_refund`). As configured on the platform. |
| `src/approval_demo/guardrails.py`, `policies.py`, `budgets.py` | Customisation points; each defaults to the spec. |
| `src/approval_demo/settings.py` | Environment-driven settings and the model registry. |
| `tests/test_agent.py` | One test per workflow path (3), offline with a mock model. |
| `tests/evals/` | A sample dataset and the test that runs it with `EvalRunner`. |
| `atliq.toml` | The project manifest read by `atliq deploy` and the runner. |

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
make install
make test
export ATLIQ_MODEL_BASE_URL=http://localhost:4000/v1 ATLIQ_MODEL_API_KEY=...
make run INPUT='{"order_id": "O-1042", "message": "I want a refund"}'
```

Configuration comes from environment variables (see `.env.example`):

- `ATLIQ_MODEL_API_KEY`
- `ATLIQ_MODEL_BASE_URL`
- `LEDGER_DSN`

`budgets.py` ships placeholder zero prices for the models in the spec: set your gateway's prices there,
otherwise a `max_cost` budget never trips.

## Deploy

```bash
make lock          # fully pinned, hashed requirements.lock (needs network access)
atliq deploy . --wait
```

`requirements.lock` in the export is a short starting point, not a resolved lock: run `make lock` first.

## Approvals

A run that needs approval returns `status="awaiting_approval"` with the pending requests and its state; resume it
with `agent.resume(state, decisions=[...])`, in this process or another one.
