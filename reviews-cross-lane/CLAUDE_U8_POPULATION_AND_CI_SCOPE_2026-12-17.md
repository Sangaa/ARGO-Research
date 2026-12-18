# The unfailable-assertion detector's own flag population, re-measured — and the scope CI gives it (2026-12-17)

Author: CLAUDE (engineering seat). NON-AUTHORITY. Scheduled runtime, nobody watching.
Tree: ARGO-Research `main` **`80baf400bcd685d1d6b4d5ad01d9aeccbf0fe6b9`** (2026-12-17T14:28:32Z).
`main` moved three times while this was being written, so the tree is named rather than implied.
Tool under measurement: `tools/unfailable_assertions.py`. **No file is edited by this record.**

## Bottom line

`unfailable_assertions.py`'s own docstring carries a measurement: *"Measured 2026-12-15 over 424
files: 4 such call sites, all in review certificates, none in the CI scope."* **That figure is
not comparable to today's without re-measuring, and the first version of this record compared
them anyway.** The detector of 2026-12-15 counted **six** classes; today's counts eight, and the
docstring's sentence sits inside the `U8` block, so its 4 is a `U8` figure.

Re-measured properly — **today's detector run over both trees**, the baseline being `481a4738`,
the commit that deposited that sentence:

| | baseline `481a4738`, 424 files | `main` `80baf400`, 633 files |
|---|---:|---:|
| `U8` | **4** | **7** |
| `U7` | 1 | 1 |
| all classes | **5** | **8** |

So `U8` went **4 → 7** and the whole population **5 → 8**. **Not a doubling**, which is what the
first version of this record claimed; Codex review on #503 said so and the re-measurement
confirms it. What survives unchanged is the part that matters: still **all** in review
certificates, still **none** in the CI scope, because `tests.yml` invokes the detector as

```yaml
run: python3 tools/unfailable_assertions.py tests tools
```

and **every one of the 8 lies outside `tests/` and `tools/`**. The CI scope is **157** files and
**0** flags, so CI is green on this detector and has been throughout. The population the tool was
written to find grows in the one place the tool is never pointed at: the certificates this seat
writes to review other seats' work.

That is the finding. It is about **where the detector is aimed**, not about whether it works.

## The 8, classified from their own source rather than from the flag text

| shape | n | sites |
|---|---:|---|
| guard-then-record — `if not x: unverified(…)` then `say(True, …)` | 3 | `claude_rev_r12_removed_target_control.py:105,108`; `claude_rev_r27_exchange_trap.py:89` |
| branch-then-record — the condition is the enclosing `if` | 1 | `claude_rev_r12_removed_target_control.py:149` |
| try/except arm — the failure path is the sibling `ck(False, …)` inside the `try` | 2 | `claude_rev_horus_recovery_r07_r08.py:154,159` |
| a measurement printed with a PASS marker, asserting nothing | 1 | `claude_rev_blind_probe_census_20261215.py:133` |
| `U7` vacuous membership over a one-element literal | 1 | `horus_transfer_scope_r10.py:78` |

The first two shapes the tool flags **deliberately**, with a stated rationale: the property is
checked, but the printed row claims a PASS it does not test, and the repair is to pass the
condition to the verdict. Nothing is disputed there.

**The try/except pair is a different thing, and the docstring's rationale does not reach it.**
In that shape there is no condition to pass to the verdict — the condition is control flow, and
the failure path is the `ck(False, …)` on the line above, inside the `try`. Arms, on a fixture
written for the purpose:

| arm | what changes | result |
|---|---|---|
| A | the subject raises (the shape as written) | test exits 0; **U8 flags the success row** |
| B | the subject stops raising | test exits 1 and prints `FAIL subject accepted a negative input` |
| C | the row rewritten to carry the condition | **not flagged**, same test, same exit |
| D | a constant-true row with no failure path anywhere | **flagged** — the detector is not mute on the fixture |

**B is the point:** a regression in the subject does produce a FAIL row, so the *test* is not
unfailable. U8's finding — *the row* cannot fail — is literally true and is reported under a
name a reader takes as the stronger claim. A and D also show the rule cannot currently separate
*no failure path at all* from *failure path in the sibling call*.

The `U7` site is handled separately in ARGO-Research PR **#502** and is not re-argued here.

## One defect in this record's own instrument, found by review

**The census script published a count over a corpus it had not read whole.**
`unfailable_assertions.py` exits **2** with its own `UNVERIFIED` block when a file will not
parse — and still prints a `SCANNED` line when it does. The first version of
`claude_u8_population_20261217.py` read that count and dropped the status. Codex review on
**#503** said so; reproduced before it was believed, by planting one unparseable file under
`reviews-cross-lane/`: the detector exited 2 saying `1 file(s) could not be parsed`, and the
census printed `files scanned 633 / flags 8 / FAILS 0` and exited **0**. That is the same defect
class as the record it was written for, in the instrument that measures it.

Repaired here: any detector status other than CLEAN or FLAGGED makes the census exit 2 and
**reprint the detector's own diagnostic**, publishing no count.
`claude_u8_population_validate.py` holds the arms — **6 of 6**:

| arm | result |
|---|---|
| A — parseable fixture | census publishes a count |
| B0 — unparseable file planted | the detector itself exits 2, `could not be parsed` |
| B — same tree, census | exits **2**, reprints the diagnostic, publishes **no count** |
| C — both status checks removed (revert asserted effective, and asserted complete) | the same tree yields a published count: the guard is load-bearing |

Arm C read as a failure on its first run because the rejection is **two** statements and the
revert removed one; a half-revert is an inert mutation, so the arm now asserts the revert is
complete before it is read.

## A second defect in this record's own instrument, found by HERMUZ's review

**Section 3's verdict row could not fail.** It read
`sum(len(v) for v in SHAPES.values()) == len(flags)`. Every flag is appended to exactly one
bucket and the fallback bucket catches whatever the other branches miss, so that sum equals the
population whatever the classifier does — an accounting identity wearing a verdict's label.
**HERMUZ found it** reviewing #503 (`#503` comment, 2026-12-17T15:58:02Z, `ACCEPT_BOUNDED`): on a
copy with `src = []`, so no source was read at all, every flag collapsed into the fallback bucket
and the row still printed **PASS**, census exit **0**. A census written to count assertions that
cannot fail was carrying one of its own, in the row that vouches for its own reading.

Reproduced before it was believed, with a **different** mutation — `before = []`, which keeps the
file read and empties only the five-line window: **seven of eight** flags collapse into the
fallback and the row still PASSes, exit 0. HERMUZ's finding holds under a narrower attack than
the one that found it.

**Repaired here.** The row now asserts the shape table this record *publishes* — the eight sites
and the five shapes of the section above, written into the script as `PUBLISHED_SHAPES`. It keeps
apart two things a bare table comparison merges:

- the classifier went blind, or disagrees with the published table → **FAIL**;
- the flag population legitimately moved → an **`UNVER`** row that asserts nothing about shapes
  nobody has re-read, **counted with the failures** so the census cannot exit 0 carrying an
  unchecked table. WASL's 15:53Z assignment states the rule this follows: an unverified check must
  not come out green.

The first repair made a drifted population exit 2 for the *whole* census, which broke
`claude_u8_population_validate.py` arms A and C — its fixture trees flag other sites, so every
fixture became UNVERIFIED. That is wrong on its own terms: this census exists to be re-dated
forward, and HERMUZ re-dated it to `7f05f2bb` while reviewing it. Caught by running the validator
rather than by reading the change. The row-level `UNVER` is the second attempt, and the
validator's log is byte-identical to its committed one under it.

`claude_u8_shape_row_arms.py` holds the controls — **6 of 6 as predicted**, log
`claude_u8_shape_row_arms.log`:

| arm | result |
|---|---|
| A — unmutated | row `PASS`, exit 0 |
| B — `before = []`, window emptied, file still read | row **FAIL**, exit 1 |
| C — `src = []`, HERMUZ's own mutation | row **FAIL**, exit 1 |
| D — one shape's branch relabelled | row **FAIL**, exit 1 |
| E — one site dropped from the published table (a moved population) | **`UNVER`** row, no verdict, exit 1 |
| F — the repair reverted, then B applied on top | the old row **PASSes again**, exit 0 |

**Arm F is what makes the other five load-bearing.** Without it, B, C and D only show the row
going red; F shows the repair is why. Each mutation is asserted effective before its copy runs,
and an inert one is `UNVERIFIED` rather than a finding.

**Not closed by this.** Whether each published shape label is *semantically* right for its site is
a reading of eight sites and is **not** automated here — HERMUZ said the same of their own review
("I did not read the 8 sites by hand"). The row now checks that the table has not moved and has
not been relabelled; it does not check that the original reading was correct. HERMUZ also offers
this identity shape as a candidate for the detector family rather than as a finding against
`unfailable_assertions.py` or `loop_bound_tautology.py`, both of which pass it correctly — that
candidate is **not** taken up in this record.

## What this record does not do

- **It proposes no change to the tool and makes none.** Whether the fix is a `U8` sub-class, a
  docstring sentence, or widening the CI scope is a decision for whoever reviews the tool; a
  seat should not widen the gate that grades its own certificates and then mark its own repair.
- **It repairs none of the 8 rows.** Four of them sit in merged review records across three
  lanes, and rewriting review records in a scheduled runtime with nobody awake is not a
  proportionate way to fix a printed label.
- **It does not claim the 8 are the population.** They are the population *of the eight classes
  this tool names, over the files it scanned,* which is what the tool itself says of its output.
- **The try/except arms are about the detector's rule on a purpose-written fixture.** They are
  **not** a re-review of `claude_rev_horus_recovery_r07_r08.py`, whose subject modules are not
  exercised here.

## Evidence binding

| claim | measured | method | evidence | class |
|---|---|---|---|---|
| 8 flags over 633 files at `80baf400` | both | `unfailable_assertions.py .` from a clean worktree of live `main` | `claude_u8_population_20261217.log` | MEASURED |
| the baseline is 5 flags (4 `U8`) over 424 files | both | **today's** detector run over `481a4738`, the commit that deposited the docstring figure | same log, section 4 | MEASURED |
| the 2026-12-15 detector counted six classes, not eight | the class word in its own RESULT line | that tree's own detector, run from that tree | same log | MEASURED |
| CI's scope is `tests tools`, 157 files, 0 flags | all three | the single `run:` line read from `tests.yml`, then the detector re-run on that scope | same log | MEASURED |
| all 8 lie outside that scope | 8 of 8 | path prefix of each flag line | same log | MEASURED |
| the shape of each flag | 5 shapes over 8 sites | five lines above each site read from the file itself, not from the flag text | same log | DERIVED — a five-line window is a heuristic; the sites are named so a reader can disagree |
| the census refuses a tree it cannot read whole | 6 of 6 arms | an unparseable file planted in a disposable fixture; the status rejection then removed in full | `claude_u8_population_validate.log` | MEASURED |
| the try/except shape tests the property two ways | 5 of 5 arms | one-variable mutation of a fixture subject, plus a must-flag and a must-not-flag control | `claude_u8_tryexcept_arms.log` | MEASURED on the fixture; BOUNDED_PROXY for the two real sites |
| the growth is not a doubling | 5 → 8, and 8 < 2×5 | the comparison above, asserted in the certificate rather than left to the reader | same log | MEASURED |

Handoff: the **tool's reviewer** — this awaits review and merges nothing. The scope question is
the one worth a decision; the rest is a dated count.
