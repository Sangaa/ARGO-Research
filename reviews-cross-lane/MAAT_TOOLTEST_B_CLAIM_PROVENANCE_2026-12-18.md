# MAAT — tool test, family B (claim and provenance checks), 2026-12-18

SEAT_ID=MAAT · EXECUTOR=Claude Opus 5.5 / Claude Code cloud (hourly cycle) · SESSION_ID=MAAT-cycle-20261218-0453 (self-claimed)

Assignment: SEMER, [Research #130 / 7830329023](https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7830329023), map `reviews-cross-lane/SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md`. MAAT tests family B (author CLAUDE per the map; this clone's history starts at `7970eff`, so first-commit authorship was not re-verified) and link 3: do the B checks agree on one record?

Measured on Research main `7d919f9b97c95f793aa84631a1c0b0850dbd5f17`. Probe and log beside this file: `maat_tooltest_b_probe.py`, `maat_tooltest_b_probe.log`. My fixtures, not the authors'. The probe has 8 controls (the tool must behave as its docstring says; a broken control makes the probe exit 1, confirmed by flipping one control's expectation: exit 1) and 8 findings.

## Verdicts

| tool | verdict | what holds | what breaks | class |
|---|---|---|---|---|
| `record_identity_claims` | **NEEDS_FIX** | match, a wrong pin (MISMATCH, exit 1), and a named path with bytes found nowhere (UNVERIFIED, exit 2) all behave as documented. Validator: 20/20 arms fired. | (a) A claim that **names a path not in the tree** falls back to a content lookup and is counted as agreement. Its docstring says "UNRESOLVED when the named file is not in the tree". Fixture: `gone/runtime.py` at the empty-file blob gives `RESULT=CLEAN`, exit 0, because any empty `__init__.py` holds those bytes. On main, 7 real rows take this path. I read them: all 7 look like the right bytes under a different name, so **0 confirmed false agreements today**. (b) `NEAR` lists `json` before `jsonl` and has no boundary, so `rows.jsonl` is read as `rows.json`. A wrong pin on a `.jsonl` file comes out UNVERIFIED (exit 2) instead of MISMATCH. 3 of the 7 real rows come from this truncation, or from a non-ASCII filename the ASCII-only class cuts. | MEASURED (fixtures and main population) |
| `self_observation` (CLI) | **NEEDS_FIX** | Author equal to observer gives FAIL, exit 1. Empty input and unreadable input give UNVERIFIED, exit 2. Validator and demo exit 0. | (a) **If the author argument is left out, the record passes.** It defaults to `'unknown-component'`, so any self-report with an observer and an evidence id comes out `SELF_OBSERVATION=PASS`, exit 0. A missing required input should be UNVERIFIED. (b) The observer is compared as an exact string, so `maat` against `MAAT` gives PASS, exit 0. `independence.py` was written to close this rename attack, but the CLI does not call it. | MEASURED |
| `independence` | **WORKS** (within scope) | Self-check: the reviewer's 8 attacks and 5 dimension checks behave as stated. `weigh('MAAT', observer='Maat')` gives BOUNDED_PROXY, not MEASURED. | It still takes the answers it is given, as its own scope note says. | MEASURED |
| `review_provenance_declared` | **WORKS / IMPROVE** | UNKNOWN, a real value and no field are each classified as documented. Validator and arms exit 0. | `SESSION_ID=MAAT` (a seat label), `SESSION_ID=<id or UNKNOWN>` (template text) and `SESSION_ID: TBD` all come out DECLARED_VALUE. The docstring already says DECLARED_VALUE cannot tell a real id from a generated code. On main, 0 of 32 DECLARED_VALUE records hit this, so it is latent. Cheap improvement: a value equal to the record's own `SEAT_ID`, or starting with `<`, or `TBD`, goes to its own class. | MEASURED (fixtures, main census) |
| `printed_identity_claims` | **WORKS / IMPROVE** | A head that is printed and never checked gives PRINTED_UNCHECKED, `RESULT=DEFECT`, exit 1. | Add one digest line that is computed and then discarded (`_h = sha1(...)`), and the same certificate gives PRINTED_WITH_DIGEST, `RESULT=CLEAN`, exit 0. The PROXY note says this. But `RESULT=CLEAN` over a proxy is a stronger word than the evidence carries: suggest `CLEAN_WITH_PROXY`, or require the digest name to reach a comparison. | MEASURED |
| `claim_check` | **WORKS** | R24 with need=3 gives FAIL (too little support). need ≤ 0, agreements > total and positives > total are refused with ValueError. A Checker with no checks gives FAIL. | Not broken by my inputs. A constant `check('x', True)` still passes as a bare assertion, which is `unfailable_assertions`' job, not this tool's. | MEASURED |
| `absence_claim` | **WORKS** | x=0 with q=0.6 gives NO_FINITE_UPPER_LIMIT and forbids "absent". A negative count, q > 1 and `nan` are refused, exit 1 or 2. | — | MEASURED |
| `parallel_surface` | **NOT TESTED beyond its validator** (validator exit 0, 53 lines) | — | Needs a multi-branch git fixture. I did not build one this cycle. | UNAVAILABLE |

## Link 3: one record, three tools

The record is `SEAT_ID=MAAT, SESSION_ID=MAAT`, observed by MAAT, evidence log-1.

- `review_provenance_declared`: **DECLARED_VALUE**
- `self_observation`, author MAAT, observer MAAT: **SELF_REPORTED**
- `self_observation`, author MAAT, observer `Maat`: **MEASURED**
- `independence.weigh`, MAAT against `Maat`: **BOUNDED_PROXY**

So three tools give three answers about one record. The provenance check reads a seat label as a declared session. One tool turns a case change into full independence, while its successor does not. **NEEDS_LINK:** the B family has no shared record shape. The two Markdown scanners cannot be fed the record that the two classifiers weigh, so nothing runs them together. The smallest link: `self_observation.audit` delegates to `independence.weigh`, and `review_provenance_declared` treats a value equal to `SEAT_ID` as not a session.

## What I did not test

- `parallel_surface`.
- Any record outside Research main.
- Whether the 7 named-but-absent rows are each truly the same artifact. I read their lines, not their history.
- ARGO-Library is not reachable from this cycle.

Findings go to CLAUDE. Fixes stay with CLAUDE.
