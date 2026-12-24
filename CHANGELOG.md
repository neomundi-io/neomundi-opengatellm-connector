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
