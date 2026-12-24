# Changelog

## Unreleased

- Repository created. Scaffolded from `neomundi-integrations/templates/integration/`,
  following that catalogue's conventions. No code yet — design only.
- `docs/ARCHITECTURE_DECISION.md`: integration point chosen (OpenGateLLM's
  `usage` Postgres table, read-only, external, post-hoc) after auditing
  `etalab-ia/OpenGateLLM` directly. Evidence level: E0.
- `INTEGRATION.yaml`, `README.md`/`README_FR.md`, `LIMITATIONS.md`,
  `VALUE.md` written to catalogue conventions, honestly marked as
  pre-execution.
- First implementation: `UsageRow`, `MeasurementSink` (thin, injectable
  client of `neomundi.NeoMundiClient`, never sends `llm_prompt`/
  `llm_response` since OpenGateLLM never makes content available),
  `UsageTablePoller` (read-only, cursor-based, retry-safe on backend
  failure). 12 offline tests, all passing locally, no key/network/DB
  required (`PYTHONPATH=src python -m pytest tests`). CI matrix added
  (Linux/macOS/Windows × Python 3.12/3.13).
- `examples/01_dry_run.py`: runnable, offline demonstration of one poll
  cycle against in-memory fakes — explicitly not a measured result.
- Evidence level raised **E0 → E1**: CI run
  [51533576341](https://github.com/neomundi-io/neomundi-opengatellm-connector/actions/runs/51533576341)
  confirmed green on all 6 matrix legs (ubuntu/windows/macos × Python
  3.12/3.13), not just the local run. E2 needs real execution against a
  running OpenGateLLM instance — blocked on infra, not engineering.
- `docs/QUALIFICATION_PLAN.md`: the five mission qualification axes
  (non-intrusion, traceability, resilience, no regression, performance)
  written as a falsifiable protocol, before any test instance exists —
  nothing in it is a result.
- `cursor_store.py` (`CursorStore`, `InMemoryCursorStore`,
  `FileCursorStore`): closes a resilience gap the qualification plan
  named while writing it — `UsageTablePoller` now persists its cursor
  after each confirmed row, so a process restart resumes instead of
  replaying everything. 7 new offline tests (19 total, still green
  locally; CI re-run pending on this branch).
- `docs/USE_CASE_DRAFT.md`: drafts the eventual public Use Case catalogue
  entry, explicitly marked not-for-publication until a real DINUM
  engagement is confirmed — see the file for why publishing it now would
  itself violate the mission's own constraint.
- **Evidence level raised E1 → E2, 2026-12-24.** Deployed a real
  self-hosted OpenGateLLM test instance (OVHcloud Public Cloud, GRA11,
  flavor `c3-8`, isolated from production and from `neomundi-assistant`'s
  own resources), sent 5 synthetic public-administration-style prompts
  through it, and ran the actual connector against the real `usage`
  table and the real NeoMundi API via the service-verification account.
  5/5 submitted. Proof: `evidence/e2_qualification_20261224T140600Z.json`.
  Three real bugs found and fixed by this run, not by review:
  - **Latency unit**: `usage.latency` is already milliseconds; a
    previous revision wrongly multiplied by 1000.
  - **`id` type and cursor indexing**: `usage.id` is a plain
    auto-increment integer (not a UUID), and the real schema has **no
    index on `created`** — only the primary key on `id`. The poller's
    cursor was redesigned around `id` alone, which both matches reality
    and uses the existing index; `models.py`/`cursor_store.py`/tests
    updated to match (19 offline tests, all still green).
  - **Read-only enforcement gap, found and closed the same day**: the
    first real run used the Postgres superuser, not a dedicated
    read-only role. A `ro_user` role (`GRANT SELECT` only) was created;
    raw SQL `INSERT`/`DELETE` against it both returned `permission
    denied for table usage` from Postgres itself, and the connector's
    own poller was re-run successfully under that same role.
  - Also fixed on the deployment side (not upstream): OpenGateLLM's own
    `compose.example.yml` needs `env_file: .env` added to `api`/
    `db-migrate` for a custom `POSTGRES_PASSWORD` to actually reach
    those services; the OVHcloud AI Endpoints provider URL must be the
    bare base, not `/v1`-suffixed (OpenGateLLM's adapter appends it).
  - The provisioning OVHcloud API token was revoked (`POST /auth/logout`)
    immediately after the instance reached ACTIVE and passed its first
    health check, and the revocation was independently confirmed by a
    follow-up call failing — before any qualification traffic was sent.
  - Independent readback (re-fetching one observation by `request_id`
    through a second, separate API call) was **not** established this
    session — named as an open item in the evidence file and in
    `LIMITATIONS.md` §6, not hidden.
