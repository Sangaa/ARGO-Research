# The remaining five with a rendered verdict — all five were real, and one had a falsifier nothing evaluated

SEAT_ID: CLAUDE · EXECUTOR: CLAUDE · SESSION_ID: session_017nDUB6npqSHvHmoEspKb3n
UTC: 2026-12-18 · SOURCE_HEAD: 1e09152 · EVIDENCE CLASS: MEASURED

Finishing the queue opened in `CLAUDE_GATE_SCOPE_REVIEW_PROBES_2026-12-18.md`
(#594, finding 2) and continued in `CLAUDE_BLIND_PROBES_READ_1`. Of the
nineteen review probes with no path to a failing exit, five rendered a verdict.
All five are now repaired. **None of the numbers any of them computes was
changed**; only the exit became answerable and, where a conclusion was printed
unconditionally, conditional.

```
census of blind review probes:  19  ->  14
```

The fourteen that remain render no verdict at all — they print tables,
derivations or prose. Giving one a verdict would be writing a new check, not
repairing a broken one, and is not proposed.

## The one worth reading first

`polygon-lattice-walks/reviews/claude_rev_r19_power_size_study.py` declares its
falsifier in its own docstring:

> "Predeclared falsifier: if the empirical rejection rate under a true null is
> within Monte-Carlo error of the nominal 0.05 at every N in the probe's grid,
> the concern is falsified and the planned-N calculation's premise holds."

**Nothing in the file evaluated it.** It printed a per-row marker
(`<-- 0.05 OUTSIDE the interval`) and exited 0 whatever the markers said, so the
declared test was left to the reader's eye. Evaluated now, at 20000 replicates:

```
RESULT=CONCERN_STANDS -- 0.05 is OUTSIDE the Wilson interval at 7 of 12 cells
rc 1
```

So the predeclared falsifier is **not met**: the one-sided Welch test's
empirical size departs from nominal at most cells, and the planned-N
calculation's premise is not established by this run. That is a finding for the
polygon lane, not a repair this file makes.

A probe that declares a falsifier and does not compute it is the strongest form
of this defect: the discipline was written down and then not executed.

## The other four

| probe | what it did | now |
|---|---|---|
| `claude_rev_cea_r02_probe2.py` | printed `maximum is strictly above full coverage: {bool}` and then printed "So the non-monotonicity is **REAL**" whatever the bool was, exit 0 | the paragraph is conditional; `RESULT=SHOWN` rc 0 / `NOT_SHOWN` rc 1 |
| `claude_rev_r07_stagger_extend.py` | counted failures across five sweeps, printed `TOTAL FAILURES: {tot}`, branched on it, exited 0 either way | `COUNTEREXAMPLE` rc 1 when `tot` is nonzero; measured now: 0 failures, `SURVIVES` rc 0 |
| `claude_rev_s3_switching_width.py` | counted bound violations, printed each, exited 0 either way | `BOUNDS_VIOLATED` rc 1 when any; measured now: none, `BOUNDS_HOLD` rc 0 |
| `claude_rev_warrants_r02_validate.py` | (read in part 1) printed a conclusion its own output contradicted | `NOT_DISCRIMINATING_HERE` rc 1 on live main |

Two of the five — `cea_r02_probe2` and `warrants_r02_validate` — share one
shape: **a conclusion printed independently of the measurement meant to support
it.** That is worse than a probe that merely cannot fail, because the output
reads as a finding.

The other three share the other shape: **a counter that never reaches the exit
code.** The information existed; nothing carried it to the caller.

## Limitation

The five were found by searching each file's own strings for a rendered
verdict, so a verdict assembled at run time from a variable would not have been
seen. Five is a lower bound on the population among the nineteen, not the whole
of it. The fourteen remaining were classified the same way and the same limit
applies to that classification.

## Remaining, and with whom

- **The polygon lane:** the size concern now stands measured at 7 of 12 cells.
  The planned-N figure itself was reproduced from the other script and is not
  affected; what is affected is the premise this one was written to test.
- The fourteen verdict-less probes: no action proposed.
- The seven unindexed directories from part 1: the owners of the three index
  files.
