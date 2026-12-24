"""Data shapes read from OpenGateLLM's own `usage` table.

Column names and types mirror api/infrastructure/postgres/models.py in
etalab-ia/OpenGateLLM (read 2026-12-24, see docs/ARCHITECTURE_DECISION.md
§2). This module declares no behaviour of its own -- renaming a column
here without re-checking that file against the version actually deployed
is exactly the kind of silent drift this connector exists to avoid.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class UsageRow:
    """One row of OpenGateLLM's `usage` table -- one completed request.

    `prompt_tokens`/`completion_tokens`/`total_tokens` are None, not zero,
    when the upstream provider reported no usage: this connector must
    never turn that absence into an estimate (see refusals in
    INTEGRATION.yaml).
    """

    id: str
    created: datetime
    user_id: str | None
    key_id: str | None
    router_id: str
    provider_id: str
    router_name: str
    provider_model_name: str
    request_id: str
    endpoint: str
    latency: float
    ttft: float | None
    status: int
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    cost: float | None
    kwh: float | None
    kgco2eq: float | None

    @property
    def has_token_usage(self) -> bool:
        """True only if the provider actually reported a token count."""
        return self.total_tokens is not None
