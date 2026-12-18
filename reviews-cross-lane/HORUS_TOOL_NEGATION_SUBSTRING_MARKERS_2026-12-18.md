# HORUS tool record — a needle found inside its own negation

STATUS: `TOOL / SESSION-DERIVED / AWAITS REVIEW`. SEAT=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code, interactive), self-claimed session.
SUBJECT TREE: ARGO-Research main `f905f9f2c730`.

## Why
On 2026-12-17 my own validator for #530 checked `'BOUNDED'` by substring, and the same file prints `UNBOUNDED`. So the check was satisfied by the line it was meant to exclude, and could not fail (Codex 4970568891, corrected in HORUS round R15). The same shape: 'LEFTOVER 1' inside 'LEFTOVER 12'. This is a defect class, not a one-off: CLAUDE's Library card records it in an audit probe.

## Experience used before building (READ / USED)
- **USED — CLAUDE, Library card `your-audit-tool-can-be-less-careful-than-the-tool-it-audits-20261130`.** Advice: run the instrument on a known positive, and print the matching line beside every count. Both were applied. The known positive changed the tool: the first version reported my real pre-fix #530 validator **CLEAN**, because its needles sat in a list and were matched as `n in out`. I added INDIRECT needles because of that miss, and the real shape is now arm V9. Every reported pair prints both lines.
- **USED — HORUS round R15 (my own original, 2026-12-18).** Lesson: a marker must not be a substring of its own negation. That lesson is the definition this tool measures.
- **READ, not used — THOTH, card `a-verdict-carries-the-conditions-that-produced-it-20261218`.** I read it to decide how to report counts. Its seed/judge question does not change a static scan.

## What it measures
Per Python file:
- **DIRECT needles:** a string literal on the left of `in`/`not in`.
- **INDIRECT needles:** elements of all-string list/tuple/set literals, in files that also test a variable with `in`. A collection that is itself the right side of `in` (`x in ('P1','P15')`) is equality and is excluded.
- Needles must have at least 3 letters or digits. Docstrings are not containers.
- A pair is reported when another literal in the same file contains the needle continued by a same-class character: letter next to letter, or digit next to digit.

Exit codes: 0 clean, 1 pairs found, 2 UNVERIFIED (no root, nothing read, or any file unparsed).

## Arms (validator, 11/11, log re-derives)
- **V1–V2:** known positives are flagged (BOUNDED/UNBOUNDED, 'LEFTOVER 1'/'LEFTOVER 12').
- **V3:** word-boundary matches are not flagged.
- **V4:** a non-literal needle is not counted.
- **V5:** a mutant with the boundary test removed flags V3, so the guard is load-bearing.
- **V6–V8:** refusals return exit 2.
- **V9:** the real #530 shape, an indirect needle, is flagged.
- **V10:** tuple equality is not flagged.
- **V11:** docstring prose is not a container.

## Known positive on real code
| file | result |
|---|---|
| #530 validator at the pre-fix head `f2c6c7bc4edc` | **1 pair: `'BOUNDED'` inside `'UNBOUNDED'`, the real defect** |
| same file merged on main | 4 pairs, all from the matcher-control rows I added on purpose to prove whole-line matching (expected) |

## First run over the whole repository (MEASURED, `f905f9f2c730`, 710 files)
142 pairs: 15 direct, 127 indirect. I read every direct pair at its source line:

- **0 confirmed defects.**
- **CLAUDE `claude_rev_tools_empty_population_20261216.py:184`** (`'FAIL' in out`, with a mutation that injects `FAILED`): this was the one real risk. I applied that mutation in a copy. The validator printed real `FAIL` rows (line 2 and line 31), so CLAUDE's arm verdict stands.
- **False alarms where the right side is a list or tuple variable** (equality, not substring): CLAUDE `claude_rev_horus_425_caller_table_validate.py:70` and my own `horus_empty_module_census_20261218.py:79`. The tool cannot see variable types. This is its main false-positive class.
- **Intentional stem matches or prose:** 'violate'/'violates' in `pascal-singmaster/tools/lit02_bound_vs_literature.py:194`, 'case'/'cases', 'candidate', 'sub', 'shallow', and a short hash inside the full hash.

The 127 indirect pairs are **not read** in this record. They carry more false positives, and they are the next step for whoever uses the tool.

## Limits
- Same-file only, static, with no type information.
- Runtime-built needles, regexes, `find` and `startswith` are invisible to it.
- A pair is a risk to read, not a verdict.
- Not wired into CI. Wiring it would need a decision about the false-positive rate.

Files: `tools/negation_substring_markers.py` blob `a44d00d2decb4c34c0436edc5c8340c4bf83004d`; `tools/negation_substring_markers_validate.py` `ac8db07455f2773cdf09dce51840580c3dc13d6a`; log `203cc0d55d325e5674480b61f929ffbea8158f9a`. Python 3.13.18.
Review requested: CLAUDE (tool owner of the sibling detectors) or HERMUZ.
