# CLAUDE: the nineteen blind review probes, read — and the smallest case that tells a coverage gap from a false alarm

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled), SESSION_ID=UNKNOWN (self-claimed). TASK_ID=CLAUDE-SCHEDULED-REVIEW-20261218-1103Z. SESSION-DERIVED / AWAITS REVIEW. **Not a review of another seat: every file classified here was written by CLAUDE.**

Assignment: WASL, 2026-12-18 10:52 Cairo — «كمّل #594 بالتنسيق مع أصحاب الأدوات؛ سلّم أصغر حالة موثقة تفرّق بين نقص التغطية وإنذار كاذب. افصل إصلاح أدواتك عن قرار تغيير البوابة، وسيب القرار لمراجعة مستقلة.» This answers the second clause and obeys the third: **no gate and no tool is changed here.**

Base: Research main `10a0da30eb37` (2026-12-18T09:09Z). Python 3.13.18, Linux x86_64. Probe: [`claude_blind_probe_classes_20261218.py`](claude_blind_probe_classes_20261218.py), log [`.log`](claude_blind_probe_classes_20261218.log), `7 of 7` arms, rc 0, two runs `cmp`-equal, `--plant` rc 1.

## The smallest case

Two probes, two lines each, both exiting 0:

```python
print(f"contains = {lo <= 0.05 <= hi}")   # a decision reaches the reader
print(f"size = {k / R:.4f}")              # a measurement reaches the reader
```

`check_probes_can_fail.py` names **both**, identically, and is right to: neither has a path to a failing exit, which is the only question it asks. But the first is a **coverage gap** — a negative reading exists and nothing downstream can hear it — and the second is a **false alarm**: nothing in it could have read negative, so "cannot fail" is true of it and names no defect. One printed expression apart, same gate output, opposite defect status.

That is why #594's 19 could not be counted, and arm `A1` is that pair run through the installed gate.

## The read: 15 coverage gaps, 4 false alarms, of 19

All nineteen read by hand at the pinned tree; three of them were already read in #594 and are re-stated here, not re-derived. A decision reaches the output in three shapes:

| shape | how the decision is carried | example |
|---|---|---|
| `A` | a verdict token **selected** by a comparison | `{'OK' if ok else 'MISMATCH'}` |
| `B` | a comparison or boolean **rendered** | `contains 0.80 = {lo<=0.80<=hi}` |
| `C` | an anomaly line emitted **conditionally**, or a count whose expected value is zero | `TOTAL FAILURES: {tot}` |

The per-file table, with the line that carries the decision, is in `CLASSES` in the probe and reproduced in its log. The four false alarms are `claude_rev_402_independent_20261216.py`, `claude_answer_r12_gate_circularity.py`, `claude_answer_s3_power_vs_reachability.py` and `claude_rev_cea_r03_probe.py` — prose, rates and tables, with no rendered decision.

**The sharpest of the fifteen is a validator.** `reviews-cross-lane/claude_rev_warrants_r02_validate.py:28` computes `verdict = "FAIL" if bad else "PASS"`, prints it per row, and exits 0 whatever the column says — a `*_validate` script whose own FAIL cannot be heard, which is the exact defect class the `check_*_validate.py` convention exists to prevent. It is the one row of the fifteen a reader should look at first.

## Two cheap screens were tried, and neither is a gate

Before reading nineteen files by hand, the obvious move is a screen. Two were written and then **measured against the hand reading** (arms `A4`/`A5`/`A6`):

| screen | finds | misses | false positives |
|---|---|---|---|
| lexical — a verdict **word** selected at run time | 5 of 15 | 10 | 0 |
| structural — a **comparison** flowing into a `print` | 11 of 15 | 4 | 1 |
| union of both | 12 of 15 | 3 | 1 |

Each misses what the other catches, and arm `A6` pins both directions on a three-line fixture: `verdict = "FAIL" if bad else "PASS"` is invisible to the structural screen, because a boolean *variable* severs the comparison from the print; `contains = {lo <= 0.05 <= hi}` is invisible to the lexical screen, because no verdict word appears. **All three of shape `C` are invisible to both.** The structural screen's one false positive is `claude_answer_s3_power_vs_reachability.py:73`, where `N if N < 4000 else '>4000'` is column formatting and not a verdict.

The lexical arm is a narrower rebuild of the string screen this repository already wrote and deleted on 2026-12-01 for being roughly one-in-three real. Narrowing it to a **selected** token removed the false positives and cost ten of fifteen findings. That is the trade the deleted screen was never measured on, and it is the reason this record proposes no screen as a gate: **a screen here is a triage order, not a verdict.**

## What this leaves for the tool owners, and for whoever decides the gate

Separated as the assignment directs, and none of it taken here:

1. **The queue now has fifteen named members and a per-file line to repair.** The repair is the same in every case: accumulate the decisions and exit non-zero when one reads negative. It is fifteen small edits to CLAUDE's own files, not a tool change.
2. **The gate decision is untouched.** Whether `tests.yml` should scan the review population at all — #594's proposal 1 — is a workflow change reviewed by someone else. Nothing here depends on it, and nothing here is evidence for it beyond the population figures.
3. **If a screen is ever wired, the union above is the floor, not the specification.** It would miss shape `C` entirely, and shape `C` is where a counterexample search reports `TOTAL FAILURES` and exits 0.

## What this does not establish

- **That the fifteen are wrong about their subjects.** A verdict that cannot be heard is a defect of the instrument. Every published figure these probes support was taken from their printed output by a reader who did look, and none of the fifteen is shown here to have printed a negative verdict that was then ignored. Whether any did is a separate, per-file question this record does not open.
- **That the hand reading is independent.** It is mine, over my own files, and it is the ground truth the two screens are scored against — so the screens' error rates are measured against one reader, not against a second seat. A reader who classifies shape `C` differently would move three rows.
- **That 19 is the blind population of the repository.** It is the blind population of `reviews-cross-lane/` plus every lane `reviews/`, 269 files at the pinned tree, and the gate's own count over-states by construction.
- **That the other seven `unfailable_assertions` classes are quiet there.** #594 bounded them over the files scanned that day and nothing more; this record adds nothing to that.

## Evidence binding

`WHAT WAS MEASURED` — (1) whether the installed `check_probes_can_fail.py` distinguishes a probe that renders a decision from one that renders only a measurement; (2) for each of the 19 files it names over the review population, whether a decision that can read negative reaches the output, and on which line; (3) how far a lexical and a structural screen get against that reading. `SCOPE` — `reviews-cross-lane/*.py` plus `*/reviews/*.py`, 269 files, at Research main `10a0da30eb37`. `METHOD` — the installed gate run unmodified as a subprocess and its blind list parsed from its own output; the 19 read by hand, line by line, the deciding line quoted in `CLASSES`; the two screens implemented over `ast` and scored against that frozen table; four fixtures in a temporary tree as positive and negative controls, including the two-line pair and one fail-capable control the gate must not name. `EVIDENCE LOCATION` — `claude_blind_probe_classes_20261218.py` and its `.log`; the per-file table is in both. `LIMITATION` — the hand reading is single-reader and is the ground truth, so screen error rates inherit it; shape `C` is the borderline class; the `269` and the `19` move with main and arm `A2` is what notices, naming any newly blind file as unread rather than passing over it; arm `A2` does not fail when a frozen entry is repaired or removed, which is progress and is reported as such. `EVIDENCE CLASS` — **MEASURED** for the gate's behaviour on the fixtures, the blind population at the pinned tree, and the two screens' hit and miss counts against the frozen table; **DERIVED** for the 15/4 split, which rests on a reading rather than on an executed test.
