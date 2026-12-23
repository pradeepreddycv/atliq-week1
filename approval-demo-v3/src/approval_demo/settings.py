"""Environment-driven settings. Nothing here makes a network call.

Model endpoint: ``ATLIQ_MODEL_BASE_URL`` and ``ATLIQ_MODEL_API_KEY`` (AgentBuilder sets both for deployed projects);
``ATLIQ_MODEL_<ALIAS>`` overrides the model name of one alias. ``MODELS`` holds the defaults the project was exported
with (no keys).
"""

from __future__ import annotations

import base64
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass, field

from atliq.agents import PrincipalSigner
from atliq.agents.models import ModelRegistry, OpenAICompatible

#: The model aliases the spec uses, with the endpoint and model name each was exported with.
MODELS: dict[str, dict[str, object]] = {'default': {'model': 'default', 'supports_json_schema': True}}

#: Secret name -> the environment variable that holds its value.
SECRET_ENV: dict[str, str] = {}


def alias_env(alias: str) -> str:
    return "ATLIQ_MODEL_" + re.sub(r"[^A-Z0-9_]", "_", alias.upper())


@dataclass(frozen=True)
class Settings:
    model_base_url: str | None
    model_api_key: str
    tools_url: str
    ledger_dsn: str | None
    principal_signing_key: str | None = None
    secrets: dict[str, str] = field(default_factory=dict)
    model_names: dict[str, str] = field(default_factory=dict)

    def tool_url(self, path: str) -> str:
        return self.tools_url.rstrip("/") + "/" + path.lstrip("/")


def load(env: Mapping[str, str] | None = None) -> Settings:
    e = os.environ if env is None else env
    return Settings(
        model_base_url=e.get("ATLIQ_MODEL_BASE_URL") or None,
        model_api_key=e.get("ATLIQ_MODEL_API_KEY", ""),
        tools_url=e.get("TOOLS_URL", "http://localhost:8810"),
        ledger_dsn=e.get("LEDGER_DSN") or None,
        principal_signing_key=e.get("PRINCIPAL_SIGNING_KEY") or None,
        secrets={name: e[var] for name, var in SECRET_ENV.items() if e.get(var)},
        model_names={alias: e[alias_env(alias)] for alias in MODELS if e.get(alias_env(alias))},
    )


def build_registry(cfg: Settings) -> ModelRegistry:
    models = {}
    for alias, defaults in MODELS.items():
        models[alias] = OpenAICompatible(
            base_url=cfg.model_base_url or str(defaults.get("base_url") or "http://localhost:4000/v1"),
            api_key=cfg.model_api_key or None,
            model=cfg.model_names.get(alias) or str(defaults.get("model") or alias),
            supports_native_output=bool(defaults.get("supports_json_schema", True)),
        )
    return ModelRegistry(models)


def build_principal_signer(cfg: Settings) -> PrincipalSigner | None:
    """Signs the principal sent to tools marked ``forward_principal`` (``PRINCIPAL_SIGNING_KEY``, base64)."""
    if not cfg.principal_signing_key:
        return None
    return PrincipalSigner(base64.b64decode(cfg.principal_signing_key))
