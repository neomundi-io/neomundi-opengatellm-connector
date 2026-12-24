# Qualification plan — not yet executed

This is a **protocol**, written before any test instance exists, so that
qualification is not designed after the fact to fit whatever happened to
run. Nothing in this file is a result. Each section becomes a dated,
cited entry in `evidence/` once actually run — see
[docs/ARCHITECTURE_DECISION.md](ARCHITECTURE_DECISION.md) for why the
`usage` table was chosen, and [LIMITATIONS.md](../LIMITATIONS.md) for
what this connector structurally cannot measure (content, failed
requests).

The mission asks for five qualification axes. Each gets a concrete,
falsifiable check below — not a promise, a test.

## 1. Non-intrusion

**Claim to verify**: zero modification of OpenGateLLM, zero participation
in the request path.

- [ ] Diff the deployed OpenGateLLM image/config against the stock
  `ghcr.io/etalab-ia/opengatellm/api:latest` + `compose.example.yml` —
  byte-identical except for the connector's own read-only DB role grant.
- [ ] Confirm the read-only role cannot write: attempt an `INSERT`/`UPDATE`/
  `DELETE` against `usage` with the connector's credentials and confirm
  Postgres refuses it (`permission denied`), not just "the code never
  tries to."
- [ ] Measure OpenGateLLM's own request latency (via its `/metrics`,
  `ogl_inference_requests_duration_seconds`) with the connector polling
  live, versus the same traffic pattern with the connector stopped. The
  claim is "no measurable added latency on the request path" — compare
  distributions, not single samples.
- [ ] Confirm via `pg_stat_activity` that the connector's queries never
  hold a lock that blocks `PostgresUsageRepository.save_record()`'s own
  writes (it already writes via `asyncio.create_task`, fire-and-forget —
  but a long-held `SELECT` on the same table could still contend; this
  must be checked, not assumed away by that fact alone).

## 2. Traceability

**Claim to verify**: every submitted NeoMundi observation can be traced
back, unambiguously, to the exact OpenGateLLM `usage` row it came from,
and vice versa.

- [ ] For N real rows, confirm `SubmissionResult.request_id` (from
  NeoMundi) and the source row's `request_id`/`id` (from OpenGateLLM) are
  both recorded together in `evidence/` — a joinable pair, not two
  separate unlinked logs.
- [ ] Confirm a row submitted twice is either rejected as a duplicate by
  the NeoMundi API, or explicitly flagged as a known at-least-once
  delivery gap — not silently double-counted. `UsageTablePoller` now
  persists its cursor via an injected `CursorStore`
  (`cursor_store.py`, `FileCursorStore` by default-recommended; plain
  `InMemoryCursorStore` otherwise, which does **not** survive a
  restart) immediately after each row is confirmed submitted — closing
  the "replays everything since the beginning" case. The narrower gap
  stays open and must be named here, not hidden: a crash **between** a
  confirmed `sink.submit()` and the following `cursor_store.save()` still
  replays that one row on restart. Deploy with `FileCursorStore` (or an
  equivalent durable store), not the in-memory default, once this
  matters for billed submissions.

## 3. Resilience

**Claim to verify**: a failure in either dependency (OpenGateLLM's DB, the
NeoMundi measurement backend) degrades predictably and recovers without
data loss or silent corruption.

- [ ] Kill the DB connection mid-poll: confirm the cursor does not
  advance past unconfirmed rows (already covered by an offline test,
  `test_cursor_does_not_advance_past_a_row_the_sink_could_not_submit`;
  this entry re-confirms it against a **real** Postgres instance, not a
  fake).
- [ ] Make the NeoMundi API unreachable (firewall rule, wrong key) for a
  sustained period while OpenGateLLM keeps producing `usage` rows:
  confirm the poller retries without crashing, and that recovery, once
  the backend returns, replays every row produced during the outage —
  none skipped, none duplicated beyond the known at-least-once gap in §2.
- [ ] Restart OpenGateLLM itself (not the connector) mid-poll: confirm the
  connector handles a transient "table temporarily unavailable" the same
  way as a full outage, not as a different, unhandled error class.

## 4. No regression

**Claim to verify**: running this connector does not change OpenGateLLM's
own observable behaviour or its own reported metrics.

- [ ] Run OpenGateLLM's own test/health checks (if any ship with the
  image) with the connector active vs. stopped — identical results.
- [ ] Compare OpenGateLLM's own `/v1/usage` aggregate and `/metrics`
  counters, captured before and after a sustained connector polling
  session, against an independent count of requests actually sent —
  the connector must not perturb OpenGateLLM's own self-reported numbers
  in any way, since it never writes to OpenGateLLM at all; this check
  exists to catch an unexpected read-side side effect (e.g. connection
  pool exhaustion) rather than a hypothesized write-side one.

## 5. Performance

**Claim to verify**: the connector's own resource use and the delay
between a request completing and its measurement being submitted
("freshness") are both acceptable and reported honestly, not assumed.

- [ ] Measure poll-cycle wall time vs. batch size (`batch_size` parameter
  on `UsageTablePoller`) at a few representative row counts — report
  actual numbers, not an estimate.
- [ ] Measure end-to-end freshness: `usage.created` timestamp to
  `SubmissionResult` returned, across a real poll interval — this is the
  number a developer actually needs ("how stale can my measurement be"),
  not poll-cycle time alone.
- [ ] Confirm the read-only query (`_SELECT_NEW_ROWS` in `poller.py`) uses
  an index on `(created, id)` or equivalent on the real schema — if the
  deployed OpenGateLLM version has no such index, this connector's own
  polling could become the first thing to make a full-table scan on
  `usage` expensive as it grows, which would itself be a performance
  regression this connector introduced on the read side even without
  writing anything. Check the real `EXPLAIN ANALYZE`, do not assume.

## What this plan deliberately does not cover

- Content-level fidelity (LIMITATIONS.md §1) — out of reach by
  construction, not a qualification gap to close here.
- Anything about the institutional Albert API instance.
- A sampling/cost policy (VALUE.md §4) — sized only once real traffic
  volume from a test instance is observed, not guessed in advance.
