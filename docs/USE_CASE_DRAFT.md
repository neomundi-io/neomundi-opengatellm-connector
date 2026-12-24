# 🔴 DRAFT — not for publication

This drafts the content a public NeoMundi Use Case entry would need, in
the exact shape `neomundi-use-cases/CATALOG.md` already uses for every
other listed case — so that moving it there is a copy, not a rewrite,
**the day DINUM confirms a pilot engagement**. Until that happens:

- **Do not** publish this to `neomundi-use-cases` (public repo).
- **Do not** create a public `use-case-opengatellm-dinum` repository.
- **Do not** name DINUM as a partner anywhere public.

Publishing any of the above before a real engagement is confirmed would
itself violate the mission's own constraint ("DINUM n'est pas présentée
comme partenaire") — a catalogue row or a public repo is exactly the kind
of claim that constraint rules out at this stage, regardless of how
carefully worded.

## What the eventual catalogue row would say (drafted now, published later)

`neomundi-use-cases` uses its own evidence scale (E0–E4), distinct from
the connector catalogue's E0–E3 scale used in this repository's own
`INTEGRATION.yaml` — do not conflate the two when this is ported.

| # | Use case | Partner technology | NeoMundi role | Partner authority | Status | Evidence | Last identified verification | Public evidence and limits |
|---|---|---|---|---|---|---|---|---|
| TBD | Gateway behavioural measurement for public-sector LLM infrastructure | OpenGateLLM (DINUM, open source) | Produces external, non-intrusive, signed runtime measurement from the gateway's own `usage` table, read-only | OpenGateLLM/DINUM retain routing, authorization and provider-failover decisions entirely; NeoMundi measures behaviour, never decides for them | **Not started** — private design and self-hosted test-instance groundwork only | **E0 — Declared** (per the use-cases scale; this connector itself is E1 per the integrations scale) | Not applicable — no execution yet | No public artifact exists. Self-hosted test instance pending infrastructure (see project tracker). No institutional Albert API instance has ever been targeted. No DINUM engagement is confirmed. |

## What would have to be true before this is published anywhere public

1. A real, signed, independently verifiable observation exists against a
   self-hosted OpenGateLLM test instance (E2 on the connector's own
   scale — see `docs/QUALIFICATION_PLAN.md`).
2. DINUM (or whoever the actual engaging party turns out to be) has
   confirmed, in writing, that it is comfortable being named — matching
   how every other named partner in `neomundi-use-cases/CATALOG.md` is
   handled (e.g. "Future contributor-specific reviews will be published
   only after explicit approval of their wording and attribution").
3. The qualification plan's five axes (non-intrusion, traceability,
   resilience, no regression, performance) have at least a first real
   pass, not just the protocol.

## What this page is for, in the meantime

Letting the pilot proposal to DINUM (target 2027-01-13) include an
accurate preview of what the published page would eventually say,
without actually publishing a claim the mission explicitly rules out
before it is true.
