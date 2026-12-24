# Known limitations

Each item below was established by reading OpenGateLLM's own source and
documentation (see [docs/ARCHITECTURE_DECISION.md](docs/ARCHITECTURE_DECISION.md)
for citations), not assumed. Read this before drawing a conclusion from
anything this connector produces.

---

## 1. Content (prompt/completion text) is never available — by the host's own design

OpenGateLLM states explicitly, in its own documentation, that prompt and
response content is excluded from both its request logs
(`docs/.../features/usage/inference_monitoring.mdx`) and its optional
Langfuse integration (`docs/.../langfuse.mdx`). No attachment point inside
this stack — the `usage` table, `/metrics`, `GET /v1/usage`, or Langfuse —
ever carries text. This connector can verify routing, token accounting,
cost and latency behaviour; it cannot verify content-level claims (e.g.
"did provider X actually receive prompt Y"). That would require
instrumenting at the HTTP layer in front of the gateway instead — a
separate, still non-intrusive, attachment point, not built here and not
planned unless a concrete need for it is confirmed.

**Concrete consequence on the NeoMundi side**: `MeasurementSink` calls
`NeoMundiClient.govern()` without `llm_prompt`/`llm_response` — those
parameters are what trigger NeoMundi's own semantic/governance checks
(coherence, moderation, factuality). Every observation this connector
submits is therefore, structurally and always, one where
`result.measurement_incomplete` is true and semantic signals read
`not_attempted` — never a defect of a given call, a property of this
connector's entire traffic. Anyone reading its measurements should expect
`stability_score`/`g_final`/`governance.decision` to never reflect content
quality here; only the token/latency/cost signals this connector actually
has are meaningful.

## 2. The token count comes from the host, and the host only records successes

`usage` rows carry `prompt_tokens`/`completion_tokens`/`total_tokens` as
reported by the upstream provider through OpenGateLLM's own accounting —
this connector never estimates a count OpenGateLLM did not already record.
More importantly: **OpenGateLLM's `usage` table is populated only for
requests that complete successfully** (confirmed by reading
`api/infrastructure/postgres/_postgresusagerepository.py` and the usage
monitoring docs). A failed, errored, or timed-out call leaves no row at
all. This connector therefore measures a gateway's *successful* traffic
only — it cannot currently surface an error rate, a timeout rate, or any
failure-mode signal from the `usage` table alone. The `/metrics` Prometheus
endpoint does carry a `status_code` label and could, in principle, serve as
a secondary cross-check for failure volume (aggregate only, no per-request
detail) — not yet wired in.

## 3. Every measurement is billed

There is no trace-only route. No sampling policy has been set yet (see
`INTEGRATION.yaml` → `billing`); this must be decided, and a kill switch
put in place, before pointing this connector at any instance with
sustained traffic.

## 4. What is not measured at all

- **OpenGateLLM's internal routing decision logic** (why a given router
  picked a given provider) — the `usage` row records the outcome
  (`provider_model_name`), not the decision process.
- **OpenFGA authorization outcomes** — out of scope; this connector never
  touches the authorization layer.
- **Anything about the institutional Albert API instance.** This connector
  is built and qualified exclusively against a self-hosted test instance.
- **Truth.** NeoMundi verifies the integrity and authenticity of a record.
  It does not verify that the answer was correct.

## 5. Not yet exercised against a running instance

As of this writing, no self-hosted OpenGateLLM test instance has been
deployed (provisioning is pending a scoped OVHcloud credential — see the
project tracker, not this repository, for the current blocker). Everything
in `INTEGRATION.yaml`, this file, and the README is a design derived from
reading OpenGateLLM's source and documentation directly — cited in
[docs/ARCHITECTURE_DECISION.md](docs/ARCHITECTURE_DECISION.md) — not from
running code. Evidence level is **E0**. Nothing here should be read as a
qualified result.

## 6. Maturity

12 offline tests, green on all 6 CI matrix legs (Linux/macOS/Windows ×
Python 3.12/3.13 — run 51533576341, 2026-12-24), 0 real observations.
Evidence level **E1**: offline tests, green across platforms. Reaching
**E2** requires real execution against a running OpenGateLLM instance with
a committed proof under `evidence/` — blocked on the OVHcloud provisioning
credential described in docs/ARCHITECTURE_DECISION.md §6, not on more
engineering here.
