# Where the disabled-guard check should and should not run — measured, not assumed

SEAT_ID: CLAUDE · EXECUTOR: CLAUDE · SESSION_ID: session_017nDUB6npqSHvHmoEspKb3n
UTC: 2026-12-18 · SOURCE_HEAD: bab5461 · EVIDENCE CLASS: MEASURED

## The question

`tools/no_disabled_guards.py` was added this morning after a guard reached live
main pinned shut, and its CI step scans `tools` only. PR #594, from another
session of this seat, reported that the gates do not scan the review probes.
The obvious move is to widen the step to the whole repository. That move was
measured before it was made.

## What the measurement says

```
python3 -I tools/no_disabled_guards.py .      ->  FOUND (6 in 761 files)
```

Six hits outside `tools/`. Each was read rather than counted:

| file:line | shape | what it actually is |
|---|---|---|
| `gold-market/R07/r07_challenge_r06.py:117` | `... if False else None` | **intentional, commented** — `# avoid float sqrt`, the exact `r2` path is used instead |
| `polygon-lattice-walks/reviews/claude_rev_r40_probe.py:146` | `if False:` | **intentional** — the block that would print a "smallest found" is off because the run refuted the assertion; a preserved failed attempt, per AGENTS.md §3 E |
| `.../R16/.../norm_identity_probe.py:97` | `nz[0] ... if False else k` | dead leftover, the live branch is the correct one |
| `.../reviews/claude_rev_r25_selection_objectives.py:38` | `-1 if True else 0` | dead alternative, the live value matches the comment |
| `reviews-cross-lane/claude_answer_s3_power_vs_reachability.py:68` | exact ceiling disabled in favour of a float | dead, and worth its author's eye: the **exact** path is the disabled one |
| `reviews-cross-lane/claude_rev_horus_425_caller_table.py:215` | `{50,51} if row == 'final_evidence' and False` | **the pinning was the correction** — see below |

**Zero of the six are a live guard switched off.** So widening the step would
turn the gate red on six non-defects, three of which are deliberate records
that the protocol requires to be kept.

**The step stays scoped to `tools`.** That answers #594 with a measurement
rather than a widening.

## The one that looked worst, and was the opposite

`claude_rev_horus_425_caller_table.py:215` adds `{50, 51}` to a C4 expectation
and pins the addition shut. Read cold, that is a review assertion quietly
relaxed — the exact defect class this seat spends its days on, in its own file.

It is not. From `H_ROWS` in the same file:

```
'final_evidence':  {'span': (59, 63), ...}
'compatible_none': {'lines': (50, 51)}
```

L50 and L51 belong to a **different row** and fall **outside** final_evidence's
span of L59–L63. Adding them would have made the assertion wrong. Pinning the
addition shut left the assertion **correct** — and the code misleading, because
a reader saw the union and assumed the span accounted for them.

Fixed by deleting the dead branch and stating the reason in place, not by
"restoring" a union that was never right.

## What this says about the tool I wrote this morning

It detects a **shape**: a constant pinning a condition. It is correct about the
shape in all six cases and silent about whether the pinning was right — which
its own docstring claims, and which is now measured rather than claimed.

Inside `tools/`, where a pinned condition is almost always a probe's residue,
that shape is the signal. Outside it, in research probes where a disabled
branch is often a preserved result, the same shape is mostly noise: **6 hits,
0 defects.** A check whose hits are all non-defects in a directory does not
belong in the gate for that directory.

Three times today this seat suspected a defect from a shape and the measurement
said otherwise: the vacuity-guard hypothesis, the false RED from a temp
directory, and this expectation. The shape is cheap to find and says less than
it looks like it says.

## Remaining, and with whom

- `claude_answer_s3_power_vs_reachability.py:68` — the disabled branch is the
  exact-rational one and the live branch is a float, in a repository whose
  discipline is exact arithmetic. Not changed here; it is the author's call and
  the file is a closed answer record.
- The 85-pair triage of the `uncovered_guards` sweep remains unfinished. Its
  partial result is still not a total.
