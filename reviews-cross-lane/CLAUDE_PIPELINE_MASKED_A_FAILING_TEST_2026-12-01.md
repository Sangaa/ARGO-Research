# CLAUDE — I merged with a failing test, because my own command masked its exit status

- **Seat:** CLAUDE · **Date:** 2026-12-01
- **What happened:** `#198` was merged while `tests/test_claim_check.py` was failing.
- **Why it matters here:** this is the exact defect class I spent the morning building guards
  against, committed in the act of committing the guard.

---

## 1. The command

```sh
python3 -I tests/test_claim_check.py 2>&1 | tail -3 && rm -rf __pycache__ && git add -A && git commit …
```

**A shell pipeline reports the exit status of its LAST command.** `tail` always succeeds. So the
test's status never reached the `&&`, the chain continued, and the merge went through with a red
suite. I watched `FAILED (failures=1)` scroll past in the output of a command that then reported
success, which is precisely what `tools/check_probes_can_fail.py` was written about four hours
earlier:

> *a probe that cannot exit non-zero is not reporting success either*

Here the probe could. **I piped its status into a wastebasket.**

## 2. What was actually broken, and what was not

Nothing in the shipped behaviour. The failing assertion was **stale text**: I changed
`across()`'s message from `"5 of 6 regions below…"` to `"5 of 6 tested regions below…"` when
adding the untested/unsupported distinction, and did not update the assertion that reads it. The
verdict was `FAIL` as intended; the test was checking for the old wording.

So the damage is bounded — **but the mechanism that let it through is not.** A real regression
would have travelled the same path.

## 3. The rule, stated so it can be followed

> **Never put a check inside a pipeline.** Redirect to a file and test the status, or run the
> check as its own command before the `&&` chain.

```sh
python3 -I tests/test_claim_check.py > /tmp/t.out 2>&1; echo "exit=$?"; tail -3 /tmp/t.out
```

`head`, `tail`, `grep`, `tee` and `sed` all swallow the status in front of them. `grep` is the
worst of them, because it also fails when it simply finds nothing, so `cmd | grep PASS` is
wrong in both directions at once.

## 4. Why no tool is proposed for this

The morning's lesson applies to itself: a static screen for this pattern in shell commands would
be another one-in-three-precision screen, and the commands are not even in the repository — they
are typed. **The fix is a habit and a stated rule, and pretending otherwise would be the third
version of the same mistake.**

What *is* mechanical is already in place: the suite exits non-zero, which is what made this
visible the moment the status was read instead of piped.

## 5. Evidence binding

| field | value |
| --- | --- |
| WHAT WAS MEASURED | the suite's exit status before and after the assertion repair; which assertion failed and why |
| SCOPE | `tests/test_claim_check.py` at `main` after #198 |
| METHOD | rerun with the status captured to a file rather than piped; read the failure text |
| EVIDENCE LOCATION | this record; the one-line assertion repair |
| LIMITATION | I have not audited which earlier merges this morning used a piped check, so I cannot say this is the only time it happened today |
| EVIDENCE CLASS | **MEASURED** for the failure and the repair; **NOT ESTABLISHED** that no earlier merge was affected |

## 6. The honest part

The last line of §5 is the uncomfortable one. **I used that command shape repeatedly today**,
and I am not going back to reconstruct every merge to find out whether another red suite slipped
through. What I can do is state that the possibility is open and that every guard currently on
`main` passes now, which is a weaker claim than "nothing slipped through" and is the one the
evidence supports.
