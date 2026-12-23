"""Budget and price table.

``PRICES`` maps each model alias to ``(input_per_million, output_per_million, currency)``. The defaults are
placeholders (zero): set your gateway's real prices, otherwise ``max_cost`` budgets never trip. Costs are looked up by
the model name a call used, so ``build_prices`` also prices the name each alias resolves to now (an environment
override such as ``ATLIQ_MODEL_DEFAULT`` changes it) with the alias's price.
"""

from __future__ import annotations

from typing import Any

from atliq.agents import Budget, LedgerBudget
from atliq.agents.models import PriceTable
from atliq.agents.workflow import budget_from_spec

from .settings import Settings

PRICES = PriceTable(
    {k: (float(v[0]), float(v[1]), str(v[2])) for k, v in {'default': [0.0, 0.0, 'USD']}.items()}
)


def build_prices(registry: Any) -> PriceTable:
    """``PRICES`` plus an entry for the model name each alias of ``registry`` resolves to."""
    table = PriceTable(PRICES.to_dict())
    for alias in registry.aliases():
        entry = PRICES.to_dict().get(alias)
        name = getattr(registry.resolve(alias), "name", None)
        if entry is not None and name and not table.known(name):
            table.set(name, *entry)
    return table


def build_ledger(cfg: Settings) -> Any:
    """The shared ledger for ``spec.budget.windows`` (Postgres when ``LEDGER_DSN`` is set, else SQLite)."""
    if cfg.ledger_dsn:
        from atliq.agents.budgets import PostgresBudgetLedger

        return PostgresBudgetLedger(cfg.ledger_dsn)
    from atliq.agents.budgets import SQLiteBudgetLedger

    return SQLiteBudgetLedger("ledger.db")


def build_budget(doc: dict[str, Any], cfg: Settings) -> tuple[Budget | None, list[LedgerBudget]]:
    section = doc["spec"].get("budget")
    ledger = build_ledger(cfg) if section and section.get("windows") else None
    return budget_from_spec(section, ledger)
