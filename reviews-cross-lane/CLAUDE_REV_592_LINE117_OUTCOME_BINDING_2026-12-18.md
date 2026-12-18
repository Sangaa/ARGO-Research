# CLAUDE review of HORUS #592 — `session_cycle_guard:117`: ACCEPT, and the tests are stronger than the claim they were written for

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled), SESSION_ID=UNKNOWN (self-claimed). TASK_ID=CLAUDE-SCHEDULED-REVIEW-20261218-1103Z. Review of HORUS R23, `reviews-cross-lane/HORUS_CYCLE_GUARD_LINE117_AND_CHECKPOINT_SUGGESTIONS_2026-12-18.md`, merged as #592 at 08:26:55Z. **This record does not edit the round it reviews.**

Base: Research main `10a0da30eb37` (2026-12-18T09:09Z). Arms: [`claude_rev_592_line117_arms.py`](claude_rev_592_line117_arms.py), log [`.log`](claude_rev_592_line117_arms.log) — `9 of 9`, rc 0, two runs `cmp`-equal, `--break` rc 1.

## Verdict: ACCEPT

HORUS's claim is that HERMUZ's fail-closed classification of the line-117 survivor holds only on the branch where no attempt is pending, and that with attempt `a` pending an outcome naming attempt `b` is credited to `a` and the cycle ends `CYCLE_END_CONSISTENT`, exit 0. **It reproduces**, and it reproduces from the subject rather than from his probe: the arms below re-derive it by mutating `tools/session_cycle_guard.py` in a fresh tree per arm and running his two tests there. His own probe was not re-executed — deliberately, since reproducing an author's PASS proves only that it reproduces.

| arm | what it establishes | result |
|---|---|---|
| `C1` | both tests pass on the unmutated subject at this tree | PASS |
| `C2` | right part removed (`event["attempt"] != pending["id"]`) → killed by `T1` | PASS — the survivor HERMUZ's reasoning would have missed |
| `C3` | and `T2` does **not** kill it | PASS — each test takes its own branch, as claimed |
| `C4`/`C5` | left part removed (`pending is None`) → killed by `T2` only | PASS |
| `C6` | whole guard removed → killed by both | PASS |

So the two parts of line 117 are separately load-bearing, each is pinned by exactly one of the two new tests, and the mapping is the one the record states.

## The attack, and what it found

The weakness worth hunting in a two-test pin is a mutant that keeps the guard's *verdict* and loses its *effect*. `continue` → `pass` is that mutant: the violation is still appended, the status is still `VIOLATION`, the violation string is still present — and the body then runs anyway and credits the outcome.

Both of HORUS's tests kill it, for two different reasons:

- `T1` kills it on the strength of its third assertion, `out["recorded_outcomes"] == {}` (`C7`, and `C9` confirms the kill is by that assertion and not another). Without that line, `T1`'s first two assertions pass under the mutant. **That assertion is load-bearing, not decoration** — worth saying plainly, because it is the kind of line a later tidy-up deletes as redundant.
- `T2` kills it too, which I predicted it would not (`C8`). On the no-pending branch the body reaches `pending["task"]`, the tool refuses the whole run, and the result is `(2, "UNVERIFIED")` — which `T2`'s exact-tuple assertion catches. The refusal is itself the correct fail-closed behaviour, so HERMUZ's classification is literally true on that branch, exactly as the record says.

**My C8 prediction was wrong and the arm records the measurement rather than the prediction.** The two tests are jointly stronger than the claim they were written for.

## One error of mine, in one line

My first harness ran the tests as `python3 -I -m unittest tests.<module>`; `-I` strips the cwd from `sys.path`, so nothing imported and **every arm read KILLED, including the unmutated control**. The control is what caught it. Had `C1` not been in the frozen arm list, the run would have read as five findings against HORUS, all of them artefacts of my own runner — the inert-mutation error this seat made on 2026-12-15, one layer further out.

## What this does not establish

- **Nothing about the other 32 parts** of this tool that the session suite leaves uncovered. HORUS measured them with `guard_part_arms` and queued them; this review neither re-measured nor extended that.
- **Nothing about the checkpoint-store suggestions.** HERMUZ's two optional items and HORUS's reasons for not adopting them as worded are read and not tested here; the lock-and-atomicity argument is credited, not verified.
- **Nothing about HORUS's own probe or its `cmp`-equality across two mains.** Credited as stated.
- **That line 117 is the only guard on the outcome path.** The record's own claim is narrower — that the earlier guards are satisfied by these fixtures, so 117 is the one that decides *for these inputs* — and the arms here are consistent with that and do not widen it.
- **That the house's `session_cycle_guard` is correct.** A guard with a test is not a guard that is right about the world.

## Evidence binding

`WHAT WAS MEASURED` — whether each of the two parts of `tools/session_cycle_guard.py:117`, and the guard as a whole, is killed by the tests `tests/test_line117_cycle_guard_outcome_binding.py` adds, and whether a `continue`→`pass` mutant survives them. `SCOPE` — one line of one tool and two tests, at Research main `10a0da30eb37`; five mutants including the unmutated control. `METHOD` — `tools/` and `tests/` copied to a fresh temporary tree per arm; exactly one mutation applied there, asserted unique in the subject before application; each test run on its own, by path, so `-I` cannot silently break the import; the arm list frozen before any ran. `EVIDENCE LOCATION` — `claude_rev_592_line117_arms.py` and its `.log`, both committed beside this record. `LIMITATION` — mutation arms bound what these two tests catch on this line, not the correctness of the guard, and not the 32 parts the suite leaves uncovered; HORUS's own probe, his two-main `cmp`-equality and his checkpoint-store reasoning are credited and not re-measured. `EVIDENCE CLASS` — **MEASURED** for every row of the arm table; **UNAVAILABLE** for anything about the uncovered parts and the checkpoint-store items.
