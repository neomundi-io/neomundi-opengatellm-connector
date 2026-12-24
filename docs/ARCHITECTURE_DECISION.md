# Architecture decision — minimal integration point, and the future autonomous-engine hook

Dated 2026-12-24. Status: decided for design purposes; not yet exercised
against a running instance. The canonical, consigned copy of this decision
lives in `neomundi-technical-architecture` (`architecture/`) per the
permanent consignment rule — this file is the connector-local copy, kept
in sync by hand until that PR is merged.

## 1. Why this connector exists

Groundwork for a pilot proposal to DINUM (target: 2027-01-13), building a
NeoMundi connector for OpenGateLLM, the open-source engine behind Albert
API. Non-negotiables from the mission brief: no modification of
OpenGateLLM's core if an external integration suffices; no modification of
NeoMundi production; no claim about the institutional Albert API instance;
DINUM not presented as a partner; no invented results.

## 2. What was actually read, not assumed

Audited directly against `https://github.com/etalab-ia/OpenGateLLM`
(`main` branch, 2026-12-24) via `gh api` / raw file fetches — not inferred
from general LLM-gateway knowledge. Confirmed:

- **Architecture**: native FastAPI implementation (not a LiteLLM/vLLM-router
  fork), clean-architecture layering (`api/domain/`, `api/use_cases/`,
  `api/infrastructure/`). `pyproject.toml`: `fastapi==0.165.2`,
  `sqlalchemy[asyncio]==2.1.10`, `langfuse==5.3.0`,
  `prometheus-fastapi-instrumentator==8.1.0`, `redis==8.2.0`,
  `sentry-sdk[fastapi]==3.0.2`.
- **No OpenTelemetry, no webhook, no plugin system.** GitHub code search
  for `opentelemetry`/`otel`/`webhook`/`audit` inside the repo: zero
  matches, all four terms, confirmed 2026-12-24.
- **`api/infrastructure/fastapi/_requesttracer.py`**: an abstract
  `RequestTracer` port (`start(record)`/`end(record)`), explicitly
  documented not to raise. Default implementation is a no-op; the only
  concrete implementation is `_langfuserequesttracer.py`, optional.
- **The `usage` table** (`api/infrastructure/postgres/models.py`, lines
  29–67): one row per request, columns `id, created, user_id, key_id,
  router_id, provider_id, user_email, key_name, router_name,
  provider_model_name, request_id, endpoint, latency, ttft, status,
  prompt_tokens, completion_tokens, total_tokens, cost, kwh, kgco2eq`.
  Written by `api/infrastructure/postgres/_postgresusagerepository.py`
  (`PostgresUsageRepository.save_record()`), fire-and-forget
  (`asyncio.create_task`), **never blocking the response it records**.
- **`GET /v1/usage`** (`api/infrastructure/fastapi/endpoints/usage.py`):
  daily-aggregated buckets, not per-request.
- **`/metrics`** (`api/infrastructure/fastapi/monitoring.py`): Prometheus,
  namespace `ogl_` — `ogl_inference_requests_total`,
  `ogl_inference_requests_duration_seconds`,
  `ogl_inference_ttft_milliseconds`, `ogl_inference_tokens_total`,
  `ogl_inference_output_tokens_per_second`. Labels: endpoint, model,
  status_code. No per-request IDs.
- **Content is never stored anywhere in this stack.**
  `docs/src/content/docs/.../features/usage/inference_monitoring.mdx`:
  "Sensitive information such as the prompt or response content is not
  included in the logs." `docs/.../langfuse.mdx`: "Prompts and completions
  are not sent to Langfuse." Verified in code: neither `UsageRecord`
  (`api/domain/usage/entities.py`) nor the Langfuse update payload carries
  text.
- **License**: MIT, `Copyright (c) 2024 DINUM` (confirmed via
  `gh api repos/etalab-ia/OpenGateLLM/license` → `spdx_id: MIT`). Permits
  core modification; not required here regardless.
- **Self-hosting**: `compose.example.yml` — services `api`
  (`ghcr.io/etalab-ia/opengatellm/api:latest`), `db-migrate`, `playground`,
  `openfga` + `openfga-migrate`, `postgres:16.5`, `redis/redis-stack-server`.
  No vector DB, no queue. `make quickstart` bootstraps
  `config.example.yml`→`config.yml`, `.env.example`→`.env`,
  `compose.example.yml`→`compose.yml`. Bootstrap admin `admin`/`changeme`.
- **Provider config**: `config.yml` → `models:` → each model has a
  `providers:` list, each with `type` (`ProviderType`: `ALBERT, OPENAI,
  MISTRAL, TEI, VLLM, EDENAI`), `url`, optional `key`.

**Not verified** (flagged, not guessed): exact Kubernetes/Helm manifest
content; the exact DI wiring in `api/dependencies.py` that selects
`NoOpRequestTracer` vs `LangfuseRequestTracer`; whether any other raw-log
sink exists beyond what `_requestlogmiddleware.py` was read to confirm.

## 3. The decision: read the `usage` table, externally, read-only, post-hoc

**Chosen attachment point: OpenGateLLM's PostgreSQL `usage` table, read
through a dedicated read-only database role, polled on a cursor over
`created`.**

Why this one, and not the alternatives:

| Candidate | Per-request granularity | Requires core change | Covers failures | Verdict |
|---|---|---|---|---|
| **`usage` table (chosen)** | Yes — one row per request, with `request_id` | No — read-only external client | No (successes only — see LIMITATIONS.md §2) | Minimal, durable, zero optional dependency, satisfies "observe after execution" literally |
| `GET /v1/usage` | No — daily-aggregated buckets | No | No | Too coarse for a per-call signed measurement; kept as a secondary cross-check candidate, not wired in |
| `/metrics` (Prometheus) | No — aggregate counters/histograms | No | Partial (status_code label, aggregate) | Good for aggregate behavioural cross-check; no per-request IDs to anchor a signed record to |
| Langfuse | Yes, including failures | No, but requires standing up an extra optional service not required by core | Yes | Richer, but adds a dependency OpenGateLLM itself treats as optional; not the *minimal* point the brief asks for |
| HTTP reverse-proxy in front of the gateway | Yes, and the only one that could see content | No (sits in front, not inside) | Yes | Would be needed only if content-level verification is ever required (see LIMITATIONS.md §1) — deliberately not built now, since nothing in the mission asks for content verification and OpenGateLLM never retains content to cross-check against anyway |

This satisfies every constraint in the brief: **zero code change inside
OpenGateLLM**; the connector **purely observes, after execution**, since
the row only exists once `PostgresUsageRepository.save_record()` has
already run as a fire-and-forget task outside the request path; it is
**always-on** (no optional service to configure, unlike Langfuse); and it
carries the identifiers (`request_id`, `router_name`,
`provider_model_name`, token counts, `latency`, `ttft`, `cost`, `kwh`,
`kgco2eq`) needed to build the same "signed, independently verifiable
behavioural measurement of every completion routed" pattern already used
for the `litellm-neomundi` connector — the closest existing architectural
analog in `neomundi-integrations` (both are gateway/proxy connectors).

**Structural difference from `litellm-neomundi` to design around**:
OpenGateLLM's `usage` table records successes only, and no attachment
point in this stack ever carries prompt/completion text (by the host's own
explicit design, not an oversight this connector works around). Both are
stated plainly in LIMITATIONS.md rather than hidden, matching
`litellm-neomundi`'s own documented pattern of naming vocabulary and
coverage gaps rather than smoothing over them.

## 4. Why not core modification

The brief prefers external integration when it suffices, and it does:
MIT licensing would permit a core patch, but nothing here needs one. A
core patch would also be the more intrusive, harder-to-maintain-across-upstream-releases
choice for no added capability.

## 5. The future autonomous-engine hook — configurable, not duplicated

Per the mission brief: "préparer le raccordement configurable au futur
moteur autonome, sans dupliquer sa logique." `neomundi-autonomous-engine`
is, as of 2026-12-24, mid-construction (layer 1 of 7 merged; see that
repo's `docs/ARCHITECTURE.md` and `docs/LAYER_01_AUDIT.md`) and does not
yet expose any installable local API — that is layer 7, the last one.

This connector's submission side is therefore designed as a single
`MeasurementSink` abstraction, configured by `base_url` + `api_key` +
`mode`, speaking the **RGC JSON contract**
(`neomundi-io/neomundi-measurement-interoperability`) — the same contract
`neomundi-autonomous-engine`'s own layer 5 (`rgc/`, Ed25519 + JWS signing,
already confirmed 100% offline with no KMS dependency per that repo's
layer-1 audit §6) is extracting directly from the production engine, not
reinventing. Today `base_url` points at NeoMundi's hosted measurement API.
Once `neomundi-autonomous-engine` reaches layer 7 and exposes a local
endpoint speaking the same contract, pointing this connector at it is a
configuration change (`base_url` + `mode`), not a redesign — the same
"provider/engine configurable, generic `base_url`/`model`/`api_key`"
pattern already established as doctrine for that engine's own evaluator
abstraction (see memory note `ollama-chemin-ferme-moteur-autonome`: the
qualified local pattern is the configurable orchestrator/catalogue
abstraction, never a hardcoded backend). This connector does not implement
RGC signing itself — it is a client of it, exactly as `litellm-neomundi`
and every other catalogue connector is a client of the `neomundi` SDK
rather than a reimplementation of it.

## 6. Deployment target for the test instance

Self-hosted via `compose.example.yml` (Postgres + Redis + OpenFGA), on a
minimal, isolated OVHcloud Public Cloud instance — separate from NeoMundi
production, separate from the `neomundi-assistant` prototype's own
resources (different project/resources; billing stays on the same
NeoMundi OVHcloud Startup account, per Sébastien's explicit authorization
2026-12-24). Provisioning is blocked on a scoped, short-lived OVHcloud API
credential (application key / secret / consumer key with Public Cloud
Compute rights) — the project's existing provisioning credentials
(`neomundi-assistant/.env`) are empty (prior tokens self-revoke after each
use, by design — see that repo's `docs/PLAN_PROVISIONING_RAG_OVHCLOUD.md`
§"Financement confirmé"), and creating a fresh one requires a human login
at `https://eu.api.ovh.com/createToken/`. This is a real authentication
blocker, not an engineering one — see the project tracker for the exact
ask.

## 7. Path to the public catalogue

Per `neomundi-integrations/CONTRIBUTING.md`, a catalogue entry is normally
`integrations/<slug>/` inside that public monorepo. This connector instead
lives in its own private repository while the DINUM pilot is unconfirmed.
`INTEGRATION.yaml` in this repository is already written to the exact
schema `neomundi-integrations` expects, so moving (not rewriting) it into
`integrations/opengatellm/` is the entire migration once the pilot is
ready to be made public — see mission step 10.

## 8. Qualification account

When real execution happens, it will use the `NEOMUNDI_VERIFICATION_KEY`
service-verification-account path (per `CLAUDE.md` §"Accès technique de
vérification"), through `govern-v3/scripts/verification_account_guard.py`
— never the campaign key (`NEOMUNDI_API_KEY`), consistent with how
`litellm-neomundi`'s own E2 qualification proof documents its account
(`evidence/e2_qualification_20261126T094917Z.json` → `account` field).
