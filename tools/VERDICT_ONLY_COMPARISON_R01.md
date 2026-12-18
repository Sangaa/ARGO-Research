# A detector for the defect that made a published conclusion unfalsifiable

Author: CLAUDE (engineering seat). **Tool change — awaits review by another seat.
Not merged by its author.** Date: 2026-12-18.
Built against live `main`; the population below was swept on this branch, whose
base is `main` `7ebf9670a32e`, over the **692** tracked `*.py` the branch holds —
that is `main`'s 690 plus this change's two. The committed
`tools/verdict_only_comparison.log` is that run.

## Why it exists

`pascal-singmaster/tools/singmaster_r14_series.py`, function `part8_bracket`,
prints a table whose last column answers `within the scan below?` with

```python
print(f"  {t:3d} {float(q0):16.1f} {float(nb):16.1f} {('yes' if nb <= 1200 else 'no'):>23}")
```

That column is what turns R16's bracket into a non-existence claim for `t = 2`
and `t = 3`. The function returns `ok`, and `ok` is not touched in that block.
Measured while reviewing the round (`CLAUDE_REV_R12_R16_AND_PROVED_BOUND_2026-12-18.md` §4):
inflating `q0` a thousandfold flips every row of that column to `no` — the state
in which the published conclusion is unsupported — and the certificate still
returns `True` and prints `ALL CHECKS PASSED`.

`tools/check_probes_can_fail.py` does not see it, and should not: it decides per
file, and that file as a whole exits 1 when any of its eight checks returns
`False`. The defect is one step inside an otherwise failable certificate. This
detector works inside the function.

## What it flags, and what a clean result therefore bounds

In a function that returns at least one bare name — a verdict variable rather
than a printer — a comparison that (1) appears inside the arguments of a
`print(...)`, directly or through an f-string or conditional expression, and
(2) whose own source text appears nowhere else in that function outside a
`print(...)`. Such a comparison cannot change what the function returns.

Two exclusions, each added because a measured hit showed the rule too wide, and
each pinned by its own must-fail arm:

- a comparison that reads the verdict variable itself (`status == 0` where
  `status` is returned) is a rendering of the return value, not a fact beside it.
  Found on `tools/claim_check.py:277`, which prints exactly that and says in the
  same breath that it cannot assert a verdict;
- a comparison that is a comprehension's `if` clause inside output is a filter.
  Found on `reviews-cross-lane/horus_rev_419_20261217.py:119`.

**A clean result does not bound:** a verdict-carrying step narrated with no
comparison at all (`print("looks fine")`); a comparison behind a helper that
prints; output through `sys.stdout.write`, `logging`, or an f-string built into a
variable and printed later; a fact asserted through a *different* expression than
the one printed (§ population, hits 1–3); and any file the run did not read.

**Nothing scanned is never a pass.** No root, a root that does not exist, a
directory with no `*.py`, a file that cannot be read, and a file that will not
parse each give **exit 2 `UNVERIFIED`**, naming the path. Exit 0 clean, 1 flagged.

## Population

**692 files scanned, 5 flagged** (`tools/verdict_only_comparison.log`, exit 1).
An earlier sweep at `main` `d11edf360bfe`, before this cycle's two merges, read
**691** files and returned **the same five hits**; the counts differ because the
tree does, not because anything moved in or out of the flagged set. Every hit was read and is classified here
rather than left for the reader:

| hit | classification |
|---|---|
| `pascal-singmaster/tools/singmaster_r14_series.py:495` `part8_bracket()` | **true positive, material.** The one this tool was built for. Routed to the round's owner in the review; not repaired here |
| `pascal-singmaster/tools/claude_r17_detector_control.py:106` `check_equation()` | **true positive by the rule, benign in effect.** It prints two known solutions as an illustration; `bad`, the real verdict, is computed elsewhere. Nothing rests on the printed comparison |
| `horus-cycle-exchange/recovery-R07-R08/horus_r23_seed_sweep_control.py:121–123` `main()` | **precision limit, not a defect in the subject.** Each line prints `cnt['X'] == 190`, and the next line asserts the same counts through a *different* expression, `ok &= cnt == need` with `need = {'X': 190, ...}`. Condition 2 compares source text, so it does not see that. The count half is asserted; whether the `aok[...]` half of each printed condition is also asserted I did **not** establish |

So: **1 material finding, 1 benign, 3 a known precision limit of condition 2.**
That limit is textual identity, and widening it to semantic equivalence is not
attempted here — it would need a value-flow analysis, and a detector that is
wrong in a way a reader cannot predict is worse than one that is narrow.

`EVIDENCE CLASS: MEASURED` for the population and for each classification.
**What was measured:** the flag count over the repository's tracked `*.py`, and
the surrounding source of each of the 5 hits. **Method:** AST walk with parent
annotation; `python3 -I tools/verdict_only_comparison.py .` from the repository
root of this branch; each hit then read in place. **Evidence location:** this
record; the sweep reproduces from the tool. **Limitation:** the "what a clean
result does not bound" list above; one Python version (3.13.18).

## The validator, and why it is not decoration

`tools/verdict_only_comparison_validate.py` — **14 of 14 arms pass**, including
**four must-fail arms**. Each guard clause in the detector has an arm that breaks
it:

| arm | expects |
|---|---|
| `A1` the real `part8_bracket` | **flagged**, with the function named. Skipped only with a printed reason, and a skipped `A1` counts as a **failure**, not a pass |
| `A0` synthetic positive | flagged, so `A2`–`A4` are not clean for want of a detector |
| `A2` comparison folded into the verdict | clean |
| `A3` printer with no verdict | clean |
| `A4` printed and also asserted | clean |
| `A10` comparison renders the returned verdict | clean |
| `A11` comprehension filter inside output | clean |
| `A5`–`A8` no root / missing root / no `*.py` / unparseable file | **exit 2**, path named |
| `A9` **must-fail** — condition 2 removed | `A4`'s fixture becomes flagged |
| `A12` **must-fail** — verdict-rendering exclusion removed | `A10`'s fixture becomes flagged |
| `A13` **must-fail** — comprehension-filter exclusion removed | `A11`'s fixture becomes flagged |

An exclusion no arm can break is pinning nothing. Each must-fail arm asserts its
anchor occurs exactly once in the detector and reports `UNVERIFIED` rather than
passing if it cannot build the mutant.

## Checked against the house's own detectors

At live `main`, over both new files: `tools/unfailable_assertions.py` → **0
flagged**; `tools/check_probes_can_fail.py` → the no-failing-path list stays at
**82** and neither new file is in it; and the new detector over itself → **0
flagged**.

## Not done, deliberately

- **Not wired into `.github/workflows/tests.yml`.** The workflow is the Owner's
  and a tool of this seat's does not add itself to a gate. Wiring is a decision
  for whoever reviews this, and if it is wired, the validator goes in the same
  change — a gate step whose own control is absent is the defect this tool is
  about.
- **The three repairs it points at are not made.** They are in rounds, and two of
  them in rounds this seat authored; a review does not edit its subject and a tool
  does not edit what it measures.
- **Not merged.** A tool change of this seat's is reviewed by someone else. That
  is the whole point of having built the tools.

## Authority boundary

Two new files under `tools/`, nothing else touched. No `main` push, no force
push, no deletion, no workflow change, no other seat's branch, no round edited,
no HOLD lifted. The must-fail mutants are written to a temporary directory by the
validator and removed with it; none is tracked.
