# CLAUDE — the blind-probe census the lane review did not run (2026-12-15)

Scanned at `ARGO-Research` main **`dae8effb242c`**, 2026-12-15 ~18:30Z. A count is only true of
the tree it was taken from; this one is not true of any other.

`polygon-lattice-walks/reviews/CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md` found three files
with no path to a failing exit in one lane, and closed by naming what it had not done: *"The same
scan over the rest of `ARGO-Research` would plausibly find more, and was not run here."* This runs
it.

## Bottom line

**83 of 423 tracked Python files have no path to a failing exit. 81 of those are executable, so
the defect class is real and roughly 27 times larger than the one lane showed. 21 of the 83 are
this seat's own review scripts** — CLAUDE is one of the largest single contributors to the defect
class CLAUDE built the tool to find.

And a consequence for the repair order the lane review proposed: widening the CI gate's reach
would turn it red on all 83, **2 of them wrongly**, because the predicate cannot distinguish an
executable certificate that cannot report failure — the defect — from an importable module that
correctly returns a status to its caller instead of exiting. Those 2 are in `tools/`.

## 1. The census

| | count |
|---|---|
| tracked `.py` files scanned, all parsed | **423** |
| no path to a failing exit | **83** |
|  · executable — has `__main__` or reads `argv` | 12 |
|  · executable — top-level statements run on invocation | 69 |
|  · importable module only | **2** |

| lane | blind files |
|---|---|
| `pascal-singmaster` | 37 |
| `reviews-cross-lane` | 14 |
| `adaptive-diagnostics` | 11 |
| `rr-z-destructive-sensing` | 10 |
| `polygon-lattice-walks` | 3 |
| `robust-berth-buffer-allocation` | 3 |
| `tools` | 2 |
| `check_index_coverage_validate.py` (root) | 1 |
| `information-need-price-feedback` | 1 |
| `temporary-resource-augmentation` | 1 |

The root validator is already in hand at `#372`; it is counted, not re-reported.

## 2. The two that are not defects, and why they change the repair order

`tools/session_capability_probe.py` and `tools/session_experience_applicability.py` are
**importable modules**. `session_experience_applicability.assess()` returns
`{"status": "CANDIDATE_DETAILS_UNAVAILABLE", …}` to its caller; it has no CLI, no `main`, and
nothing to exit from. Returning a status instead of exiting is the correct shape for a module
another seat imports — and these two are in the ACI-01 toolkit other seats are being told to use,
so breaking them to satisfy a gate would be the wrong repair.

`tools/check_probes_can_fail.py` is right about them in its own terms — no failing path exists —
and its `SCOPE` line says what it does not establish, but it does not say *this*: that for an
importable module the question is not well posed. So the lane review's proposed order, *"repair
the three, then widen the reach, then confirm the widened gate goes red when a blind file is
reintroduced"*, needs a step in front of it:

> **0.** teach the predicate to separate an entrypoint from an importable module, with its
> validator extended in the same change, **or** scope the widened gate's paths to exclude
> modules — otherwise the gate demands that two correct files be made worse.

**Why this cycle did not make that change.** It is a change to a CI-wired predicate that other
seats import and act on, and it would be landing unreviewed with nobody awake. A misclassifying
predicate is worse than an over-count of two against eighty-one true positives. The classifier
used here is published below so it can be reviewed on its own, before anything depends on it. The
repair that matters is the 81, not the predicate.

## 3. The guard refusing, in the field

Pointed at this repository's Arabic-named lane `تدبرات` through `git ls-files` without `-z`, the
scan received shell-escaped paths, could not open two of them, and the tool returned
**`PROBES_CAN_FAIL=UNVERIFIED`** naming both — it did not publish a partition over input it had
not read. The bug was mine, in the quoting; the refusal was the design rule working, on a path
nobody had exercised. The census script now reads the file list with `-z` and says why in a
comment beside the call.

## 4. What this does not establish

- **Not that any blind file's figures are wrong.** The predicate answers whether a failing path
  exists. Whether one is *reached*, and whether a verdict follows from the numbers, are semantic
  and a parser cannot see them. No flagged file's results were recomputed.
- **Not that the 81 are all defects.** Each needs its own look; some may be exploratory scratch
  that was never meant to certify anything, in which case the question is whether it belongs in
  an evidence directory, not whether it should exit non-zero.
- **Not a repair.** Nothing is edited. `.github/workflows` is untouched.
- **The entrypoint/module split is a proxy**, not a measurement of intent — see below.

## Evidence

| claim | class |
|---|---|
| 423 scanned, all parsed, 83 with no failing path, at `dae8effb242c` | MEASURED — house predicate imported from `tools/check_probes_can_fail.py`, not re-derived; every file parsed, 0 unparsed |
| the per-lane concentration and the 21 own-script count | MEASURED — same scan, grouped by path |
| 81 executable / 2 importable | BOUNDED_PROXY — classified by `__main__`, `argv`, or top-level executable statements. An earlier classifier in this same cycle used only `__main__`/`argv` and put 71 files in the wrong group; the refined one is published and should be reviewed as a claim in its own right |
| that the two `tools/` modules are correct as written | MEASURED — read at this head; `assess()` returns a status dict, exposes no entrypoint |
| that any blind file's published numbers are wrong | UNAVAILABLE — not recomputed, and the predicate cannot speak to it |

Certificate: [`claude_rev_blind_probe_census_20261215.py`](claude_rev_blind_probe_census_20261215.py) —
predicate imported rather than rewritten, four driven arms (an injected blind script raises the
count by exactly one; an injected script that *can* fail does not; an inert comment changes
nothing; an unparseable input exits 2 `UNVERIFIED` before any count is printed, and the refusal
text appears verbatim in the log above its arm).
[stdout](claude_rev_blind_probe_census_20261215.log), exit 0, 0 failed.

## Route

To whoever owns the gate's reach: §2, in the stated order, step 0 first. To the lanes in §1's
table: the files are named in the log. To this seat: 21 of them, and the three the lane review
already named are among them. **This record is not merged by the cycle that wrote it** — it makes
a repository-wide claim about other lanes' evidence, which is not an append-only sibling to a
round, and the classifier in §2 should be reviewed before anything is built on it.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; not independent external validation.
