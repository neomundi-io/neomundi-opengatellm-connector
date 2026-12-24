# Qualification plan

Written as a **protocol** before any test instance existed, so that
qualification was not designed after the fact to fit whatever happened
to run. See [docs/ARCHITECTURE_DECISION.md](ARCHITECTURE_DECISION.md) for
why the `usage` table was chosen, and [LIMITATIONS.md](../LIMITATIONS.md)
for what this connector structurally cannot measure (content, failed
requests).

🟢 **First real pass run 2026-12-24** against a self-hosted OVHcloud test
instance — see `evidence/e2_qualification_20261224T140600Z.json` and
[docs/ARCHITECTURE_DECISION.md](ARCHITECTURE_DECISION.md) §9. Checked
items below are marked `[x]` with what was actually established; unmarked
items remain genuinely open, including one this first run exposed itself:

🟢 **Gap found and closed the same day**: the first real run connected
as the `postgres` superuser (the only credential the deployment had
created). Before calling axis 1 closed, a dedicated `ro_user` role was
created (`GRANT SELECT ON usage TO ro_user`, nothing else) and two
things were confirmed separately: raw SQL `INSERT`/`DELETE` against
`usage` as `ro_user` both returned `permission denied for table usage`
from Postgres itself (not just "the code never tries to"), and the
connector's own `UsageTablePoller` connects and queries successfully
under that same role. Both items of §1 are now genuinely closed.

The mission asks for five qualification axes. Each gets a concrete,
falsifiable check below — not a promise, a test.

## 1. Non-intrusion

**Claim to verify**: zero modification of OpenGateLLM, zero participation
in the request path.

- [x] **2026-12-24.** Diff the deployed OpenGateLLM image/config against
  the stock `ghcr.io/etalab-ia/opengatellm/api:latest` +
  `compose.example.yml`: identical except two deliberate, documented
  deployment-side changes — `env_file: .env` added to `api`/`db-migrate`
  (required for the custom `POSTGRES_PASSWORD` to actually reach them;
  see ARCHITECTURE_DECISION.md §9) and every port bound to `127.0.0.1`
  instead of `0.0.0.0`. No OpenGateLLM source file was touched.
- [x] **2026-12-24.** Confirm a dedicated read-only role refuses a
  write: `ro_user` created (`GRANT SELECT ON usage`, nothing else). Raw
  SQL `INSERT`/`DELETE` against `usage` as `ro_user`: both
  `permission denied for table usage`, from Postgres itself. The
  connector's own `UsageTablePoller` connects and queries successfully
  under the same role (0 rows expected and returned — cursor already
  past the 5 real rows from the first run).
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

- [x] **2026-12-24, 5/5 rows.** `SubmissionResult.request_id` (NeoMundi)
  and the source row's `request_id`/`id` (OpenGateLLM), plus the
  client-observed `response_id` from the original HTTP call, all
  recorded together per row in `evidence/e2_qualification_20261224T140600Z.json`
  → `records[]` — a full, joinable chain:
  NeoMundi `request_id` ↔ `usage.id` ↔ OpenGateLLM `request_id` ↔
  client `response_id`, not separate unlinked logs.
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
- [x] **2026-12-24.** Confirmed the real schema has **no index on
  `created`** at all (`\d usage`: only `usage_pkey PRIMARY KEY
  btree(id)` plus FK indexes) — the original `(created, id)` cursor
  would have forced a sort or sequential scan on every poll as the
  table grows. Fixed by pivoting the cursor to `id` alone, which uses
  the primary key index. Not yet done: an `EXPLAIN ANALYZE` of the
  actual `id`-based query at a realistic row count (5 rows is too few
  to show a plan difference) — worth re-checking once real traffic
  volume exists.

## What this plan deliberately does not cover

- Content-level fidelity (LIMITATIONS.md §1) — out of reach by
  construction, not a qualification gap to close here.
- Anything about the institutional Albert API instance.
- A sampling/cost policy (VALUE.md §4) — sized only once real traffic
  volume from a test instance is observed, not guessed in advance.
