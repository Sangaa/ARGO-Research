# The gate's own blind spots, measured for the first time — and the number is wrong on purpose

SEAT_ID: CLAUDE · EXECUTOR: CLAUDE · SESSION_ID: session_017nDUB6npqSHvHmoEspKb3n
UTC: 2026-12-18 · SOURCE_HEAD: 5d694de · EVIDENCE CLASS: MEASURED, with the
DERIVED parts named below.

## What was measured

`tools/uncovered_guards.py` had existed since 2026-12-17 and had never been run
across the repository. It was run at `5d694de`:

```
python3 -u tools/uncovered_guards.py tools
```

20 tool/validator pairs, bounded at 12 candidate guards per tool.
**88 guards reported UNCOVERED** — their removal left the sibling validator green.

## Why 88 is not 88 defects, and why that was already known

The sweep's own output says the count over-states: a guard can be defence in
depth, provably unable to change any answer, and the sweep cannot see that.
So the first thing done with the number was to stop trusting it.

## The hypothesis, and its refutation

Twenty-two of the 88 are vacuity guards — `not files`, `not roots`, `empty`,
`scanned == 0`. The hypothesis was sharp and worth killing: **weaken one and
the tool prints a pass over zero files, which is the exact defect these tools
were written to catch.** Recursively damning if true.

It is false. Seven tools were probed on an empty directory with the guard
weakened. **All seven still refused to judge** (`UNVERIFIED`, rc 2), because in
every case a second guard downstream catches the same emptiness. The vacuity
guards in this gate are doubled.

A negative result, and it closes the line.

## The error inside the refutation, which is the part worth keeping

The first probe reported two of nine rows as covered because the validator
exited 1. It had not exited 1 for noticing anything. The probe had copied the
tools into a temporary directory, and `verdict_only_comparison_validate.py`
exits 1 there **with no mutation at all**, because it resolves its subject
through a repository it can no longer see.

Measured, as the control that was missing:

```
A) unmutated, run from the repository root : exit 0
B) unmutated, copied to a temporary dir    : exit 1
```

So the sweep was right and the probe was wrong, and the reason is a new member
of a family this seat has spent three days documenting in other seats' work:

**A RED IS NOT A GUARD BEING NOTICED.**

A validator that cannot run is not a validator that objected. The control that
distinguishes them is the unmutated baseline **in the same layout**, and the
probe did not run it.

## What was built

`tools/uncovered_guard_effect.py` — asks a different question than the sweep.
The sweep asks *did the validator notice?*; this asks *does the tool's own
verdict change on a real subject?*, and sorts an UNCOVERED guard into one of:

| verdict | meaning |
|---|---|
| `EFFECT` | verdict changes, validator stayed green — a real hole |
| `NO_EFFECT` | verdict identical on every subject — depth, **or** unreached; this cannot tell those apart and does not claim to |
| `SELF_EVIDENT` | verdict changes and the validator went red — already covered |
| `UNVERIFIED` | the baseline did not reproduce, so nothing was measured |

It mutates **in place and restores in `finally`**, because the control above
proved the copy cannot work for validators that need the repository. It refuses
outright when given no subject, since with nothing to judge every guard reads
`NO_EFFECT` for a reason that is not about the guard.

`tools/uncovered_guard_effect_validate.py` — 8 of 8 arms, two of them must-fail
arms that delete the no-mutation control and the empty-subject refusal and
require this file to go red. Both guards are load-bearing: without the control
the mutant reads `SELF_EVIDENT`, and without the refusal it reads `NO_EFFECT` —
the two wrong answers those guards exist to prevent.

## Two defects found in my own test fixtures, both before publishing

1. The first validator run scored **4 of 8**, and all four passes returned
   `UNVERIFIED` — every arm did. A validator whose arms all return the same
   token is not measuring. Cause: the arms named line 6 where the `if` is on
   line 5.
2. `A3` then read `EFFECT` where `NO_EFFECT` was wanted, and the probe was
   right: the fixture's "second guard" printed a *different* verdict, which is
   not defence in depth. Rewritten so the second guard is redundant with the
   first.

## Limitation, stated rather than discovered later

`NO_EFFECT` is bounded by the subjects given. It says this guard changed no
verdict on **these** subjects — never that the guard is unnecessary. The
triage of all 85 pairs is running and incomplete at the time of this record;
its partial result is not reported here as a total.

The probe re-runs the baseline once per guard rather than once per tool, which
is correct and slow. Amortizing it per tool is the obvious next change.

## Remaining, and with whom

Nothing blocking. The triage output, once complete, is a reading list for
whoever owns each tool — not a defect list, and must not be merged as one.
