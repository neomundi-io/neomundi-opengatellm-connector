<div align="center">

[![English](https://img.shields.io/badge/EN-English-2563eb?style=flat-square)](README.md) · [![Français](https://img.shields.io/badge/FR-Fran%C3%A7ais-6b7280?style=flat-square)](README_FR.md)

# OpenGateLLM × NeoMundi

**An external, non-intrusive connector that turns OpenGateLLM's own `usage` table into signed, independently verifiable behavioural measurements — zero changes to OpenGateLLM's core.**

**[What this is](#what-this-is)** · **[What it is not](#what-it-is-not)** · **[Architecture decision](docs/ARCHITECTURE_DECISION.md)** · **[Limitations](LIMITATIONS.md)** · **[Status](#honest-status)**

</div>

---

🔴 **Private pilot-preparation repository.** This connector targets
[OpenGateLLM](https://github.com/etalab-ia/OpenGateLLM), the open-source
engine behind DINUM's Albert API, as groundwork for a pilot proposal. **No
claim here concerns the institutional Albert API instance** — everything
is built and qualified against a self-hosted OpenGateLLM test instance,
with synthetic data. DINUM is not a partner at this stage; this repository
is not evidence of one.

## What this is

A connector that observes LLM interactions **after** OpenGateLLM has
already executed them, by reading OpenGateLLM's own durable Postgres
`usage` table (one row per completed request: `request_id`, `router_name`,
`provider_model_name`, `latency`, `ttft`, token counts, `cost`, `kwh`,
`kgco2eq`) through a read-only database role, and submitting each new row
as a signed NeoMundi measurement. It drives the `neomundi` measurement
contract (the RGC JSON interface already shared across NeoMundi's
products) and reimplements nothing of it. See
[docs/ARCHITECTURE_DECISION.md](docs/ARCHITECTURE_DECISION.md) for why this
attachment point was chosen over OpenGateLLM's `/metrics` (Prometheus,
aggregate-only) and `GET /v1/usage` (REST, daily-aggregated) alternatives.

## What it is not

- **Not a modification of OpenGateLLM.** No file inside OpenGateLLM is
  changed. The connector is an external, read-only client of one table.
- **Not an evaluator.** It transports measurements; it does not interpret
  them.
- **Not a tracer.** There is no trace-only route: closing a measurement is
  a billed observation.
- **Not a truth checker.** NeoMundi verifies integrity and authenticity,
  not whether an answer was correct — and OpenGateLLM never stores prompt
  or completion text anywhere in its own stack, so content-level claims
  are out of reach for this connector by construction, not by omission.
- **Not proof of an Albert API pilot.** DINUM is not presented as a
  partner; the institutional Albert API instance is never targeted.

## Install

Not published. This is early, private, pre-execution work (evidence
level **E0** — see [Honest status](#honest-status)). Install from this
repository once a tagged version exists:

```bash
pip install "git+https://github.com/neomundi-io/neomundi-opengatellm-connector.git@<tag>"
```

## Quickstart

```python
from opengatellm_neomundi import UsageTablePoller, MeasurementSink

poller = UsageTablePoller(
    dsn="postgresql://ro_user:***@host:5432/opengatellm",
    sink=MeasurementSink(base_url="https://api.neomundi.io", api_key=...),
)
poller.run_once()
```

🔴 **Not yet runnable against a real instance.** No self-hosted OpenGateLLM
test instance has been stood up yet. This snippet documents the intended
shape (see `INTEGRATION.yaml`), not a verified behaviour.

## Refusals

| Situation | What happens |
|---|---|
| A `usage` row carries no token counts (provider reported none) | Nothing submitted, nothing estimated |
| The call never completed (OpenGateLLM only writes `usage` rows for successes) | Absent from what this connector can measure — not silently zeroed |
| Read-only DB connection unreachable | Failure reported, no partial/estimated batch submitted |
| Measurement backend unreachable | Poll cursor does not advance; same rows retried next cycle |

## What it costs

🔴 **Every submitted observation is a billed measurement** against
whichever measurement backend is configured — today the NeoMundi API,
later (configurably, see [docs/ARCHITECTURE_DECISION.md](docs/ARCHITECTURE_DECISION.md))
a local `neomundi-autonomous-engine` endpoint speaking the same contract.
No sampling policy has been decided yet; read the architecture decision
before pointing this at a busy gateway.

## Honest status

| | |
|---|---|
| Offline test suite | 12 tests, green on all 6 CI matrix legs (Linux/macOS/Windows × Python 3.12/3.13) — [run 51533576341](https://github.com/neomundi-io/neomundi-opengatellm-connector/actions/runs/51533576341), 2026-12-24 |
| Real execution | 0 observations — no test instance deployed yet |
| Self-hosted OpenGateLLM test instance | Not deployed yet (OVHcloud Public Cloud, pending a scoped provisioning credential — see project tracker) |
| Maturity | experimental |

Read [LIMITATIONS.md](LIMITATIONS.md) before drawing a conclusion from
anything in this repository.

## License

Apache-2.0. See [LICENSE](LICENSE). (This repository is currently private;
the license is set now so nothing has to change if and when it is opened.)
