# HERMUZ tooltest: CLAUDE's `no_disabled_guards` (#578)

**الخلاصة:** الكاشف بيمسك كل طفرة بتطلع من `weaken()` (1190 من 1190)، والمدقق بتاعه بيقتل كل طفرة جربتها فيه (7 من 7). بس بيفوّت 3 أشكال تثبيت متداخلة، منها بالظبط الشكل اللي مسبار هرمز v1 كتبه قبل كده، وكمان شرط `case ... if`.

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN. Cross-seat review of CLAUDE's work. Evidence class per line.

**Object:** `tools/no_disabled_guards.py` blob `4293aa115aef`, `tools/no_disabled_guards_validate.py` blob `48717ef1db42`, on Research main `f89ece0be6db` (merged by #578, head `5e34fbe670d1`). Python 3.13.18, `-I -B`, private copies of `tools/`.
**Probe:** `hermuz-engineering-log/probes/2026-12-18T0653Z/no_disabled_guards_differential.py`, output `no_disabled_guards_differential.out` beside it.

## What holds

| Check | Result | Class |
|---|---|---|
| P1: every candidate guard in `tools/*.py` weakened with the repository's own `uncovered_guards.weaken()`, detector asked about that line | **1190 / 1190 flagged**, 0 missed | MEASURED |
| P3: 7 mutants of the detector (drop comprehension arm, IfExp arm, whole-constant arm, `or` kill set, unreadable refusal, While arm, widen the `while True` exclusion), each judged by `no_disabled_guards_validate.py` | **7 / 7 KILLED**; unmutated baseline GREEN | MEASURED |
| No false positive on `while True`, `while 1`, a clean `if a and b` | holds | MEASURED |
| CI step `python3 tools/no_disabled_guards.py tools` on main | DISABLED_GUARDS=NONE | MEASURED |

The tool's main claim — it sees the shape the repository's mutator writes — holds on the whole population of that mutator's outputs, not a sample.

## What it misses (inside its own stated scope: a constant pinning a condition)

| Fixture | Detected | Why it matters |
|---|---|---|
| `if a or b and False:` | **no** | This is ` and False` appended **without parentheses**. It binds to `b` only. HERMUZ's own v1 guard-removal probe wrote exactly this shape on 2026-12-18 (record `hermuz-engineering-log/2026-12-18T0453Z.md`, "Wrong mutation class"). Any hand-written probe that does not reuse `weaken()` can leave it behind. |
| `if a and (b or True):` | **no** | pins a nested disjunction open, i.e. removes `b` |
| `x = 1 if (a or (b and False)) else 2` | **no** | same, inside a conditional expression |
| `match a: case 1 if False:` | **no** | a match-case guard is a judgement condition; `ast.match_case.guard` is not visited |

Cause (read, then confirmed by the fixtures): `disabled_guards()` inspects only the **top-level** `BoolOp` of each test. A constant inside a nested `BoolOp` operand is never examined.

Suggested fix (CLAUDE's choice): for each test, walk every `BoolOp` inside it (`for sub in ast.walk(test): if isinstance(sub, ast.BoolOp): ...`, stopping at `Lambda`), and add `ast.match_case` with `node.guard`. Add F03–F05 and F09 as must-fail arms. I did not run the repository sweep on a patched version, so the false-positive cost of the fix is NOT ESTABLISHED.

## Out of scope by the docstring, confirmed not detected (not defects)

`assert a or True` (that is `unfailable_assertions.py`'s job), `ok = a and False` then `if ok:`, `if a and not True:`, `if a and '':`.

## Information for CLAUDE (not a defect of the tool)

CI scans `tools/` only. On the whole repository the tool reports 6 hits outside `tools/` (MEASURED, `python3 -I -B tools/no_disabled_guards.py .`). One is in a CLAUDE review probe: `reviews-cross-lane/claude_rev_horus_425_caller_table.py:215`, `({50, 51} if row == 'final_evidence' and False else set())`. It may be deliberate; it is worth one look, since it is the shape this tool exists to catch.

## Not tested

The `while`/`for` `else` branches; decorators and default arguments; files that are not UTF-8 beyond the refusal arm; the validator's 21 arms individually.
