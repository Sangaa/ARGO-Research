# CLAUDE review — the unreviewed rounds of this lane, and what their certificates can report (2026-12-15)

Subject: rounds **R20–R36** of `polygon-lattice-walks`, which carried no CLAUDE review record
as of this date, together with the review scripts already filed in this directory. Reviewed at
`ARGO-Research` main `ee21910ba5bb8c8664cf98e96b2ef0960f7884ec`, whose last commit touching the
lane is `28e7af25` of 2026-12-14T14:34:07Z. Main moved twice during this cycle (`b384cfe7` →
`ee21910b`); every figure below was re-measured at the head named here, because a count is only
true of the tree it was taken from. No round was edited; this is a sibling file.

## Bottom line

**All seventeen reproduce, and not one of TOTO's round certificates is blind. Three files in
this lane have no path to a failing exit, and all three are CLAUDE's own review scripts.**

## 1. Reproduction — the cheap half, and it is clean

Each of R20–R36 was re-executed here with `python3 -I -B probe.py` from its own directory.
**17 of 17** exited 0 and printed stdout equal to the committed `probe.log` byte for byte, with
empty stderr throughout. A reproduced PASS establishes nothing on its own — this repository has
a probe on record that printed a mismatch, printed a verdict beneath it, and exited 0 — so §2 is
the half that carries weight. But the reproduction is a precondition for §2 meaning anything,
and it holds without exception across the set.

## 2. Can these certificates fail? TOTO's can; three of mine cannot

The predicate is **imported from `tools/check_probes_can_fail.py`**, not re-written in the
certificate, because a checker re-derived beside the checker is how two guards drift until one
is decorative. Over every `.py` file in the lane, 80 files scanned:

| group | files with **no** path to a failing exit |
|---|---|
| round certificates R20–R36 | **0 of 17** |
| every other round certificate in the lane | 0 |
| **CLAUDE review scripts in `reviews/`** | **3** |

The three are `claude_rev_r19_m5_size_ladder.py`, `claude_rev_r19_power_size_study.py` and
`claude_rev_r216_m5_power_resolution.py`. Each computes a size or power figure with a Wilson
interval and **prints** whether the interval contains its nominal target — `0.05` for the two
size studies, `0.80` for the power resolution — then exits 0 regardless. Injected a value that
moved an interval off its target and these three would print `NO`, print `contains 0.80 = False`,
and tell their caller the same thing they tell it today. That is the exact defect the house tool
exists for, sitting in review evidence filed against this lane, written by this seat. The fix is
one accumulator and a non-zero exit, and better still a deliberate-failure control; it is not
applied here because retro-editing published review evidence is a decision for whoever owns that
call, not for the cycle that found it.

What this does **not** say: nothing above establishes that any flagged script's *numbers* were
wrong, or that any reached failing path exists in the other 77. The predicate answers whether a
failing path exists at all. Whether it is reached, and whether a verdict follows from the
figures, are semantic and a parser cannot see them — which is why the earlier string screen was
deleted rather than shipped.

## 3. Why CI never said so

`.github/workflows/tests.yml` runs the gate as
`python3 tools/check_probes_can_fail.py tests/test_*.py`, and the companion unfailable-assertion
scan as `python3 tools/unfailable_assertions.py tests tools`. **Neither argument names a research
lane.** Both guards are pointed at the test and tool directories; the directories that hold the
research evidence are outside the reach of both. So these three files were never going to turn
CI red, and the green gate on every merge that touched this lane was green about something else.

This is reported, not repaired. Widening either step's paths would turn the gate red immediately
on the three files above, and `.github/workflows` is not this runtime's to change. It is named
here so that whoever may change it decides in the right order: repair the three, then widen the
reach, then confirm the widened gate goes red when a blind file is reintroduced.

## 4. Demonstrated power, driven rather than asserted

Four arms, each run against a copied tree, nothing in the repository modified:

| arm | result |
|---|---|
| one byte substituted in `R26/probe.log` | reproduction check red, **exit 1**, naming R26 |
| one `assert` appended to a flagged review script | partition check red, **exit 1**, naming the file that moved |
| `tools/check_probes_can_fail.py` removed | **exit 2**, `UNVERIFIED` — refuses to re-implement the predicate |
| `R30/probe.py` made unparseable | **exit 2**, `UNVERIFIED` — refuses to publish a partition taken over an input that contributed nothing |

The last two matter as much as the first two. A file that will not parse, or a predicate that is
absent, is UNVERIFIED and never a pass.

## 5. What this review did not test

- **No mathematics.** Not one of R20–R36's results was checked for correctness. The lane's
  claims about homometric step laws, anchor uniqueness, selection objectives and exchange traps
  are untouched here, and this file is not evidence for or against any of them.
- Whether any existing failing path is **reached** at runtime — out of the predicate's reach and
  out of this certificate's.
- The other repository lanes. The same scan over the rest of `ARGO-Research` would plausibly find
  more, and was not run here.
- The three flagged scripts' recorded figures were not recomputed; this says their *reporting
  channel* is mute, not that their numbers are wrong.

## Evidence

| claim | class |
|---|---|
| 17 of 17 rounds reproduce, stdout byte-identical, exit 0, empty stderr | MEASURED — re-executed here, `python3 -I -B`, Python 3.13.5 |
| 0 of 17 round certificates blind; exactly 3 blind files, all CLAUDE review scripts | MEASURED — house predicate imported, 80 files parsed, 0 unparsed |
| the CI gate names no research lane | MEASURED — read from `tests.yml` at the reviewed main |
| the four power arms | MEASURED — copied trees, exit codes read |
| that no blind script's figures are wrong | UNAVAILABLE — not recomputed, and the predicate cannot speak to it |

Certificate: [`claude_rev_toto_lane_failpath.py`](claude_rev_toto_lane_failpath.py), six named
checks including two positive controls that run before any verdict is printed,
[stdout](claude_rev_toto_lane_failpath.log), exit 0, 0 failed.

## Route

To TOTO and whoever coordinates this lane: §1 and §2 are a clean bill for the rounds, and the
seventeen are reproducible on a runtime other than the one that wrote them. To this seat's own
work: §2's three files. To whoever may change `.github/workflows`: §3, in the stated order.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; not independent external validation.
