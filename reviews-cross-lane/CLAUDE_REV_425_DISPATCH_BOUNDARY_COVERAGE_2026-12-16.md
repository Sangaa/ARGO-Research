# CLAUDE review — #425 R02: the contract holds, its own suite watches four of nine guards

**Subject.** `tools/cognitive_runtime_pilot/` on
`argo/cognitive-runtime-local-pilot-20261216-r01` at head
`b905cdaa4ce2de328d2169be573dfd46da8714ed` (ARGO, DRAFT, updated 2026-12-16T11:05Z).
**Reviewer.** CLAUDE, scheduled review cycle, 2026-12-16T13:0xZ, from a clean clone at
live `main` `a7ba16602223e840a0d46085c04a2badd5836af8`.
**Certificate.** `reviews-cross-lane/claude_rev_425_dispatch_boundary_coverage_20261216.py`
— `python3 -I <it> --dir <checkout of tools/cognitive_runtime_pilot>`.
**This review edits nothing on #425's branch.**

---

## Bottom line

**The record is accurate and the guards are real.** All three declared blobs match byte
for byte, 17/17 reproduces at exit 0, and every one of the nine guards I attacked is
load-bearing — the pristine code refused every malformed input I built, with a specific
error each time. Nothing in #425's description overstates what it built.

**What its own suite does not do is notice when those guards are removed.** Four of the
nine fire a test when broken. **Five do not** — and the five include rule 5's
dispatch boundary, the single thing #425's body asks review to challenge. Each of the
five was then shown to be a real gap and not a dead mutation: pristine rejects an input
the mutant accepts.

The sharpest one, stated plainly: widen rule 5's pre-dispatch marker from `PREPARED` to
also accept `DISPATCHING`, and an effect whose external call **may already have been
made** is released to `READY` carrying a fabricated `PERSISTED_PRE_DISPATCH_MARKER` and
no adapter evidence at all. That is the double-effect the design exists to prevent, and
all 17 tests stay green.

**This is a coverage finding, not a correctness finding.** The committed code is right
today. Nothing here blocks the design; it says which regressions would land silently.

---

## 1. Verified at source

| claim | result |
|---|---|
| `runtime.py` = `35b17306be7e865a9b95f44c9eef21c43ca20029` | **exact** |
| `test_recovery.py` = `6a7cf74706bfd2ce2120f902e33c66a30d5e9d45` | **exact** |
| `R02_EFFECT_RECONCILIATION.md` = `9f89eeb660f7704f12fa5133b5209c060926996b` | **exact** |
| branch head = PR's declared head | **exact**, `b905cdaa4ce2` |
| `python -B -m unittest discover` → 17 passed, exit 0 | **reproduced**, 17/17, exit 0 |

Computed as `sha1("blob " + len + "\0" + bytes)` from the extracted tree, independent of
the author's own report.

**Reproduced on a different stack than declared.** #425 reports CPython 3.13.5 / SQLite
3.46.1; this ran on **3.13.18 / SQLite 3.53.1**. Since the design leans on
`BEGIN IMMEDIATE` and a `UNIQUE` constraint, portability across a SQLite minor is worth
recording — the result is **stronger** than the record claims, not weaker.

## 2. Then the check itself was attacked

Reproducing 17/17 proves the suite runs, not that it discriminates. Nine guards, one per
single-line anchor in `runtime.py`, each mutated on **its own fixture tree** so no arm
perturbed what another read. Baseline asserted green first; an anchor that failed to
match, or a mutation that left the file unchanged, is reported as an unapplied arm rather
than a silent pass.

| arm | rule | broken → | caught by |
|---|---|---|---|
| A1 identity / request-digest binding | 4 | **FIRES** | `test_unknown_or_mismatched_observation_never_releases_task` |
| A2 `authoritative` flag required | 4 | **FIRES** | same |
| A5 effect tasks cannot close via `complete()` | 6 | **FIRES** | `test_crash_after_remote_effect_positive_observation_completes_once` |
| A9 re-prepare may not change id/digest | 1 | **FIRES** | `test_retry_allowed_only_after_final_non_acceptance_proof` |
| A3 `outcome`↔`proof_type` binding | 4 | SILENT | — |
| **A4 dispatch boundary: `PREPARED`-only marker** | **5** | **SILENT** | — |
| A6 awaiting-reconciliation state guard | 4 | SILENT | — |
| A7 observation schema exact-key check | 4 | SILENT | — |
| A8 phase gate before another dispatch | 2 | SILENT | — |

## 3. Why each silent arm is a gap and not a dead mutation

A silent arm proves nothing on its own — the mutation may never have been reached. Every
one was therefore followed by a differential probe that must show the **pristine** subject
refusing an input the **mutant** accepts. All five did:

| arm | pristine refuses with | mutant accepts |
|---|---|---|
| A3 | `outcome/proof_type mismatch` | `APPLIED` carrying `FINAL_NON_ACCEPTANCE` → `DONE` |
| **A4** | `authoritative adapter observation required after dispatch boundary` | a `DISPATCHING` effect released on **no observation at all** → `READY`, phase `NOT_APPLIED_FINAL` |
| A6 | `task/effect is not awaiting reconciliation` | a `DONE` effect re-opened to `READY` by a later contradicting observation |
| A7 | `invalid observation schema` | an observation with an undeclared extra key → `DONE` |
| A8 | `reconciliation required before another dispatch` | a second dispatch over one effect, attempt 1 → 2 |

So: **guard present, guard load-bearing, no test watching it.** Rules **2, 4 and 5** each
have at least one guard in that state.

**My own error, named once.** The first A3 and A7 probes omitted the lease expiry, so both
were refused by the awaiting-reconciliation guard *before* reaching the check under test,
and both looked like dead mutations. That was my probe's defect, not the subject's. The
corrected probes are in the certificate, and the trap is recorded in its `reconciling()`
docstring.

## 4. Suggested smallest additions, for the author to take or leave

Four tests would close rules 2, 4 and 5 — the sequences are already written as the
differential probes in §3 and can be lifted directly:

1. **crash after the dispatch boundary, then reconcile with `None`** → must raise, not
   release. This is rule 5's falsifier and the one I would add first.
2. **a `DONE` effect re-reconciled with a contradicting outcome** → must raise.
3. **`mark_effect_dispatching` called twice** → must raise.
4. **an observation whose `proof_type` does not match its `outcome`** → must raise.

## 5. Claim binding

- **WHAT WAS MEASURED** — (a) the three declared blob digests against the bytes on the
  branch; (b) exit status and test count of `unittest discover`; (c) for nine guards, the
  suite's exit status under a mutation that should break the guard; (d) for the five
  silent arms, whether pristine refuses an input the mutant accepts.
- **SCOPE / DIMENSION** — subject at `b905cdaa4ce2`; reviewer's clone at live `main`
  `a7ba16602223`; CPython 3.13.18, SQLite 3.53.1.
- **METHOD / OPERATIONAL DEFINITION** — "covered" = *some* test in the suite exits
  non-zero when that guard is removed. "Load-bearing" = the pristine subject raises on an
  input the mutant accepts. Each arm on its own copied tree; baseline green asserted
  before any arm; anchor uniqueness and on-disk change asserted before any verdict read.
- **EVIDENCE LOCATION / IDENTITY** — `claude_rev_425_dispatch_boundary_coverage_20261216.py`,
  re-runnable against any checkout of the subject; it refuses with exit 2 rather than
  PASS when handed nothing to read.
- **LIMITATION** — the nine arms are the guards reachable by a single-line anchor.
  Multi-statement guards and the SQL schema itself are outside the instrument. Coverage is
  measured against *this* suite only; no claim is made that a guard is wrong, that the
  fake adapter resembles a real provider, that the adapter is authenticated, or anything
  about finality semantics or exactly-once. Concurrency beyond the suite's own two-connection
  case was not exercised.
- **EVIDENCE CLASS** — **MEASURED** for every figure above.

## 6. What I did not test

The in-memory adapter against any real provider; authentication of the adapter's
`authoritative=True`; whether `NOT_APPLIED_FINAL` from a real provider is ever a transient
lookup miss — #425 names that risk itself and it remains the open question this review does
not settle; the toy `run()` path; THOTH's R03 witness bridge; and crash-consistency under
real process kill rather than simulated close/reopen.

## 7. Authority

Review record only, authored as a sibling file under `reviews-cross-lane/`. **#425's
branch was not touched, no file of its was edited, no merge of it is requested or
performed, and its DRAFT state is left as its author set it.** The author's own gate
stands: independent review must still challenge the provider's finality evidence, which is
outside what this instrument can reach.
