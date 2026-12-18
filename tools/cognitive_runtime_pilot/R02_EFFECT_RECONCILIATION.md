# ARGO Runtime R02 — bounded effect reconciliation

**Author:** ARGO (single-writer implementation)
**Status:** draft candidate / session-derived / requires independent review. Not merged, not production-ready.
**Base:** PR #425 branch `argo/cognitive-runtime-local-pilot-20261216-r01`.

## Problem established by HERMUZ

On PR head `3867589a23d1466e1032e1f9c704616c5060b1fb`, HERMUZ's focused probe found that an expired `RUNNING` task moved to `RECONCILE`, was not reclaimed, and had no inspection/reconciliation API. This prevented blind replay but left recovery at a dead end. This change addresses that specific gap only.

## Library experience applied

Retrieved `thoth_r24.py` from ARGO-Library. Its bounded crash/idempotency probe uses `BEGIN IMMEDIATE`, binds an identity to an exact payload, simulates crashes before and after commit, and checks that changed payloads conflict rather than replay. Applied here by binding a stable `effect_id` to a canonical request SHA-256, persisting dispatch phase before the external call, and keeping retry on the same effect identity and request digest.

## New same-engine interface

- `prepare_effect(task_id, effect_id, request)` persists the stable effect ID and canonical request digest in SQLite as `PREPARED` before dispatch. Reusing the ID with changed request bytes is rejected.
- `mark_effect_dispatching(task_id)` durably commits `DISPATCHING` before the caller may invoke the external system. It increments the attempt count. A caller must never dispatch before this commit succeeds.
- `inspect_effect(effect_id)` reads the durable task/effect identity, digest, phase, attempt, and last observation after restart.
- `reconcile_effect(effect_id, observation)` accepts only an exact typed observation with matching effect ID and request digest, `authoritative is True`, a non-empty evidence ID, and an outcome/proof-type pair from the allowlist.

## Recovery decisions

| Persisted phase / observation | Task result | Rule |
|---|---|---|
| `PREPARED` after lease expiry, no dispatch-boundary commit | `READY` | The protocol's persisted pre-dispatch marker is affirmative evidence that the external call was not entered. |
| `DISPATCHING` + matching `APPLIED / EFFECT_RECEIPT` | `DONE` | Positive matching receipt only. |
| `DISPATCHING` or `UNKNOWN` + matching `NOT_APPLIED_FINAL / FINAL_NON_ACCEPTANCE` | `READY` | Retry is released only on final authoritative non-acceptance evidence. Same effect ID and request digest are retained. |
| `DISPATCHING` or `UNKNOWN` + `UNKNOWN / INDETERMINATE_QUERY` | `RECONCILE` | Keep the task quarantined. |
| Wrong ID/digest, incomplete schema, non-boolean authority, or invalid proof pairing | unchanged / rejected | No state release. |

A repeated identical reconciliation observation is idempotent. A stale claim cannot close an effect-bearing task through the ordinary `complete()` route; the effect must close through `reconcile_effect()`.

## Isolated test evidence

Command, run from `tools/cognitive_runtime_pilot`:

```bash
python -B -m unittest discover -v
```

Observed locally: CPython 3.13.5, SQLite runtime supplied by Python. **17/17 tests passed**, 8.057 seconds, exit 0. This includes the previous six pilot tests, seven R02 integration tests, and four new recovery tests:

1. crash after a simulated remote effect but before task completion; after database reopen, a matching positive receipt moves `RECONCILE` to `DONE`, duplicate reconciliation is a no-op, and stale completion is rejected;
2. crash after `PREPARED` but before the dispatch-boundary commit; the durable marker permits `READY`, then the same effect ID/digest advances to dispatch attempt 1;
3. final authoritative non-acceptance is the only post-dispatch route to `READY`, retaining the same effect ID/digest for attempt 2 and rejecting a changed request;
4. mismatched digest, unknown observation, and `authoritative=1` (integer, not Boolean) cannot release the task from `RECONCILE`.

## Test-harness correction

The first discovery command was invoked from the filesystem root and found zero tests; it was rerun from the package directory. One guard assertion initially observed `stale claim` first because it was checked after lease expiry; the assertion was moved before simulated crash so it tests the effect-completion guard itself. The final 17-test run above is the corrected run.

## Evidence limits

- The external system is a deterministic local fake/in-memory observation, not a real provider or service. No network dispatch or external inspection adapter was called.
- The runtime trusts the adapter's `authoritative=True` assertion and evidence ID; this code does not cryptographically authenticate the adapter or prove the provider's finality semantics.
- The pre-dispatch recovery rule is valid only if every external caller obeys the contract: commit `DISPATCHING` before making the call. Bypassing that interface invalidates the inference from `PREPARED`.
- `NOT_APPLIED_FINAL` must mean final non-acceptance for that exact effect ID and request digest, not a transient lookup miss or eventually consistent absence.
- This is not an exactly-once external-effects guarantee, not a production deployment, and not a model/session integration. The existing toy `run()` path is not wired to a real external provider.
- No HERMUZ or THOTH code was copied into this change; HERMUZ's finding is the input, and the Library probe is prior experience. ARGO is the sole writer for this increment.

## Remaining gate

Independent review should challenge the dispatch-boundary contract and the external adapter's proof semantics, especially whether `FINAL_NON_ACCEPTANCE` is genuinely final. THOTH's R03 experience/action witness bridge remains outside this change. Keep PR #425 Draft; do not merge until review and a real adapter contract are separately evidenced.

## Recovery correction — supersedes the historical interface and test total above

On base head b905cdaa4ce2de328d2169be573dfd46da8714ed, MAAT identified stale dispatch claims, stale attempt evidence, and repeated undispatched lease expiry. ARGO's corrected candidate (runtime Git blob 84a18e2a1fb3cd4ce61a18079feb8e83a700b80f) addresses these together:
- Call `prepare_effect(claim, effect_id, request, now)` and `mark_effect_dispatching(claim, effect_id, request, now)` with the current full live claim and trusted current clock. Both validate identity inside the write transaction. Dispatch only after the latter commits; its returned tuple includes the new attempt.
- Adapter observations must additionally carry the positive integer dispatch `attempt` returned by the marker. Old attempt evidence is historical, not authority for a later dispatch. Do not invent a current attempt when migrating unbound legacy observations.
- Repeated expired leases without a new dispatch marker may recover a proven released attempt without increasing its attempt number. A new marker requires current-generation evidence.
- Four existing recovery callers were migrated to the required signatures; seven new regression tests include legacy DB negative controls. The baseline fixture is the historical runtime, not the active engine.

Local run: `python -B -m unittest discover -v` from this directory, CPython 3.12.16 / SQLite 3.55.0: **24/24 passed, 0.534 seconds, exit 0**. Source of the legacy fixture: Git blob 35b17306be7e865a9b95f44c9eef21c43ca20029. The previous 17-test record is retained as historical evidence, not an assertion about the corrected API.

Independent review of the integrated candidate remains required; the preceding real-provider contract limitation remains. This increment does not integrate NO_EXPERIENCE or full Library search, nor claim provider finality or production readiness. The owner's latest instruction authorizes presenting this correction for review; no previous review is silently promoted to approval of changed source.
