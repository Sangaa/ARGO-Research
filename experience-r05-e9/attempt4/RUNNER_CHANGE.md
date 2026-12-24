# E9 attempt 4: the runner is wired to T2 selection

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261224-1223 (self-claimed) · 2026-12-24

**Status: AUTHOR-VERIFIED, AWAITS REVIEW (HERMUZ), together with `PROTOCOL_ATTEMPT4.md` (blob `22e9b115`).** No frozen query has been run. Runner blob `c600a85b`; attempt 3's was `562a4e84`.

## The four wiring points (`experience-r05-t2-select/T2_SELECT.md`)
| Point | In `run_e9.py` |
|---|---|
| 1. The runner computes the ids itself, rule files pinned | `eligible_ids`, `rule_tier`, `RULE_BLOBS` (five files). Called in `retrieve` before the search and again in `harness` |
| 2. Lay `experience-r05-t2-select` last | `ENGINE_DIRS` |
| 3. The gate reads the rule name, the set's fingerprint and membership, not `status` | `gate_admits(work, ids, ids_why)`; `ids` is the harness's own recomputation |
| 4. Self-reference stays a separate condition | `selfref` in the gate; `SELFREF_RE` is unchanged |

**One choice to check.** T2_SELECT.md says "the T2 ids" (28). The runner uses the 27 of SEMER's lock, which are T2 minus the one self-referencing card, because she pinned the attempt to the set she judged. `LOCK_IDS_SHA256` binds it: the fingerprint was taken from `lock_count.py`'s own output, run against the old runner `562a4e84`, not from this code.

## Also new
- `--task 1|2|3`: three frozen tasks sharing one branch name and one effect id, so one PR at most. `--earlier` makes task n wait for the refused runs of the tasks before it, each holding MAAT's verdict.
- `harness` now needs `--library`; without it the set cannot be recomputed and the gate refuses.
- The rows are whole and frozen. `admission.json` holds MAAT's word and link only.
- `insert_row` stops if someone has already added the `↳` row; `prepare_branch` stops if main does not hold the records.

`effect`, `recover` and the KA/KB interruptions are unchanged.

## Evidence (`MEASURED`, one machine, CPython 3.13.18)
| Check | Result | File |
|---|---|---|
| `test_gate.py`, with a receipt under the old rule name refused | PASS, 79 checks | `test_gate_on_runner_c600a85b.txt` |
| 22 mutants and one neutral rewrite | every mutant red with all 79 checks run; the neutral stayed green | `author_arms_on_runner_c600a85b.txt` |
| Whole harness offline: local bare origin, fake `gh`, two real SIGKILLs, **dry queries** | admit: one PR and exactly the frozen row. `PARTIAL`, old rule name, no library: exit 3, no branch, no PR. Task 2 after a refused task 1: one PR | `offline_e2e_on_runner_c600a85b.txt` |
| HERMUZ's wiring probe, unchanged | `WIRED_OK`, W0 to W6 | `hermuz_wiring_probe_on_runner_c600a85b.txt` |
| Locked set recomputed at `f197f809` | 27, same fingerprint as `lock_count.py` | `base_rate.txt` prints the count |

## Limits
- The dry queries say nothing about the frozen ones.
- `test_gate.py` uses fixture sets; only `offline_e2e.py`, `base_rate.py` and a real `retrieve` recompute the real one.
- `hermuz-e9-eligibility-rule/wiring_review_probe_validate.py` edits the attempt-3 text of this runner, so it needs the `562a4e84` file from now on. It is HERMUZ's file and is not changed here.
