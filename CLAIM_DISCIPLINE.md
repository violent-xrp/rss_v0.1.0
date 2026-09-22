# RSS v0.1.0 — Claim Discipline

_License: CC BY-ND 4.0 discipline material; see `LICENSE/CC BY-ND 4.0.md` and `pact/LICENSE_pact.md`._

## Core rule
**Describe only what the current code and proof surface actually support.**

Use this sequence before public outreach:
1. Check the Roadmap baseline.
2. Check the Truth Register.
3. Verify the claim against the current code snapshot and acceptance suite.
4. State limitations alongside strengths.
5. Keep code-license and Pact-license language separate.

## Approved framing
Use language like:
- honest alpha/MVP
- domain-agnostic, application-layer zero-trust governance kernel
- pre-model governance pipeline
- hash-chained audit with cold verification
- stronger in architectural discipline than deployment maturity
- governed offline fallback and seeded demo world

## Disallowed framing
Do not say RSS v0.1.0 is:
- enterprise-complete
- cryptographically immutable
- a full deployment-layer zero-trust stack
- fully async-safe across all wrappers
- a polished production application

## Metric discipline
Current project-snapshot baseline:
- **182 test functions / 3019 assertions / 0 failures**
- **92.7% statement coverage**
- **181 claims / 181 tests / 125 Pact sections**
- **25 source modules in `src/rss/` package tree** (R1 restructure complete)

When metrics change:
- run `python tools/crucible/sync_baseline.py`
- refresh current owned measurements while preserving explicitly dated historical evidence
- if counts fall, explain why in plain language

Before a release/tag gate:
- run `python tools/crucible/sync_baseline.py --check --require-clean`
- treat a stale-doc exit as a release blocker


### Proof categories and requirement reconciliation

The canonical execution registry remains `tests/test_all.py::TESTS`.
`tests/proof_requirements.json` records reviewed expected requirement edges;
it does not execute or register proofs. Actual `# CLAIM:` comment tags
reference Pact clauses. `# REQUIREMENT:` tags identify explicitly owned
non-Pact requirements, including architecture boundaries. Neither is evidence
of semantic fidelity without review.

Reconcile canonical identities, expected and observed requirement edges, and
standalone class/method identities before comparing measurements. Mixed proofs
occur in both tagged categories and count once in registration. Standalone
methods are static inventory, not added acceptance functions or assertions.
Retirement requires a reason and requirement/replacement disposition in the
existing migration record before a catalog entry is removed.

The generated matrix carries the versioned machine record used by baseline
and status readers. A missing/stale record is not a passing fallback. Historical
receipts remain tied to their own runs; the synchronizer's current/history
ownership rules do not establish that an old execution happened.

## Narrative coherence discipline
Automated sync catches stale counts, not contradictory prose. After each Pact section landing or code/proof hardening lane, read `CHANGELOG.md`, `ROADMAP.md`, and `docs/PACT_ALIGNMENT.md` together.

Confirm they tell one consistent story about:
- what changed
- why it changed
- whether text stepped down to current code, code rose to meet text, or both happened in sequence
- what remains future work

Do not leave adjacent docs implying opposite narratives, such as "claim weakened to match code" beside "code strengthened to satisfy claim" without the bridge between them.

## Repo-layout discipline
Public-facing root docs stay at the root:
- `README.md`
- `ROADMAP.md`
- `TRUTH_REGISTER.md`
- `CLAIM_DISCIPLINE.md`
- `CONTRIBUTING.md`
- `CHANGELOG.md`
- `THREAT_MODEL.md`

Supporting narrative docs belong under `docs/`.
Runtime/support code belongs under `src/`.
Runnable walkthroughs belong under `examples/`.

## Final language rule
Build ambitiously. Describe conservatively. Prove aggressively.
