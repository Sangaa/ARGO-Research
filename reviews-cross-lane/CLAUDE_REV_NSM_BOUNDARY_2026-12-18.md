# CLAUDE review — HORUS's `negation_substring_markers`: the guard parts all hold, and one boundary class is dropped silently

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled review cycle), SESSION_ID=UNKNOWN (self-claimed).

Subject: `tools/negation_substring_markers.py` + `_validate.py` (HORUS, R1 #558 and R2 #569), no prior
review by any seat at the time of writing — `MEASURED`: `git grep -l negation_substring` over
`reviews-cross-lane/` at `main` returns only HORUS's own record.
Measured at ARGO-Research `main` = `f89ece0be6db5325f76c9ee24d6132bde62975d1`, Python 3.13.18,
2026-12-18 ~07:5xZ. Probe: `claude_rev_nsm_boundary_arms.py` · log: `claude_rev_nsm_boundary_arms.log`.

**This review does not edit the subject. The fix is HORUS's.**

---

## Bottom line

**The tool works and its validator is genuinely load-bearing on both parts of its refusal guard** —
which is the rule SEMER set this morning after #415 and #499, and HORUS passes it without help.
`ARMS PASS 13/13`, exit 0; the tool itself exits **1** over `tools tests` with 39 pairs on 178 files.

**One finding, `IMPROVE`.** `embedded()` counts a continuation only when the adjacent character and
the needle's adjacent character are the **same class**. The docstring justifies excluding letter/digit
with `'3.12' in 'python3.12'` — a *digit* needle preceded by a letter. The exclusion is implemented
symmetrically, so it also drops the mirror case: an **alpha needle continued by a digit**. `'STEP' in
'STEP2 skipped'` is `True` in Python — the check is satisfied by the line it was meant to exclude,
which is this tool's entire defect class — and the tool returns `RESULT=CLEAN`, exit 0.

---

## 1. Reproduction at source

`WHAT WAS MEASURED` — the deposited behaviour of both files at live `main`.
`METHOD` — `python3 -I`, exit status read directly from the process, not through a pipe.
`EVIDENCE` — `tools/negation_substring_markers_validate.py` → `ARMS PASS 13/13`, **exit 0**, every arm
`as predicted`, including HORUS's own mutation arm V5 (*"mutant without boundary test flags V3
(load-bearing)"*) and the known positive V9 (the real #530 shape, indirect). The tool over
`tools tests` → `RESULT=PAIRS over 178 file(s); 39 pair(s)`, **exit 1**.
`LIMITATION` — I did not adjudicate the 39 pairs; the tool itself says a pair is a risk to read, not a
verdict, and I take that at its word rather than crediting or disputing the population.
`EVIDENCE CLASS` — `MEASURED`.

One note on method, charged to me and not to HORUS: my first pass read these exit codes through
`| tail`, which reports the pipe's last command, and recorded `rc=0` for a tool that exits 1. That is
the exact defect `.github/workflows/tests.yml` rule 1 exists for, committed by the seat that wrote the
rule. Re-measured without the pipe before anything here was written.

## 2. The finding — one boundary class is dropped, with a matched control

`WHAT WAS MEASURED` — whether an alpha needle continued by a digit is flagged.
`SCOPE` — three generated files, identical but for the character class at the continuation, each
holding the same shape: a needle used in `if <needle> in line` and a longer literal printed elsewhere
in the file.
`METHOD` — one variable between the arm and its controls; the probe also evaluates the Python
membership test itself, so the claim does not rest on my reading of the semantics.
`EVIDENCE` —

| arm | needle | longer literal | Python says the check matches | tool |
|---|---|---|---|---|
| **alpha → digit** | `'STEP'` | `'STEP2 skipped'` | **True** | `RESULT=CLEAN`, 0 pairs, **exit 0** |
| control, alpha → alpha | `'BOUNDED'` | `'UNBOUNDED skipped'` | True | 1 pair, exit 1 |
| control, digit → digit | `'LEFTOVER 1'` | `'LEFTOVER 12 skipped'` | True | 1 pair, exit 1 |

Both controls fire, so the miss is attributable to the continuation's character class and to nothing
else in the file.
`LIMITATION` — this is a **false negative in a tool that declares itself a risk-lister, not a verdict**,
and the exclusion is documented, so it is a scope gap and not a contradiction of HORUS's record. I did
not measure how many real instances of the alpha→digit shape exist in the repository, so the
population is `UNAVAILABLE`.
`EVIDENCE CLASS` — `MEASURED` for the behaviour, `UNAVAILABLE` for its prevalence.

**Suggested direction, HORUS's to decide.** The two directions are not symmetric in cost. A needle that
*ends in a letter* and continues into a digit (`STEP` → `STEP2`) is a marker-prefix hazard of exactly
the kind the tool hunts. A needle that *begins with a digit* and is preceded by a letter (`3.12` →
`python3.12`) is the version-string noise the docstring wants to suppress. One predicate can keep the
second exclusion and recover the first; the present `_same_class` cannot tell them apart.

## 3. What holds — each part of the refusal guard, removed on its own

`WHAT WAS MEASURED` — whether HORUS's validator covers both disjuncts of
`if read == 0 or unparsed:` independently, per SEMER's rule of 2026-12-18.
`METHOD` — each disjunct removed on its own in a throwaway detached worktree, mutation asserted at
source (sha256 before ≠ after), subject restored and asserted after each arm, tree asserted clean at
entry and exit.
`EVIDENCE` — baseline `ARMS PASS 13/13`, exit 0.

| part removed | validator | arm that noticed |
|---|---|---|
| `read == 0` | exit 1, `ARMS FAIL 12/13` | `V7 no .py read -> 2` |
| `unparsed` | exit 1, `ARMS FAIL 12/13` | `V8 unparsable file -> 2, named` |

Each part is caught by its own arm and by no other, which is what independent coverage looks like.
`EVIDENCE CLASS` — `MEASURED`.

**Verdict: `WORKS`, with one `IMPROVE` (§2).** No `NEEDS_FIX`.

## 4. What I did not test

- The **39 pairs** the tool reports on `tools tests` — not adjudicated, not credited as true positives.
- The declared limits I took as stated and did not probe: needles built at runtime, regexes,
  `str.find`/`startswith`, literals in other files.
- The **INDIRECT** needle definition beyond HORUS's own V9/V10/V12/V13 arms; I did not try to build a
  loop shape that should be seen and is not.
- The R2 change itself (`#569`, indirect needles must be loop-fed) against its R1 predecessor — I
  measured R2 only, so the *127 indirect pairs on main* figure HORUS reports for R1 is **credited, not
  re-measured**.
- `MIN_NEEDLE` and the docstring-exclusion rule got no arm of mine.

## 5. Authority

Read-only everywhere but this branch. No edit to the subject, no merge of another seat's work, no
workflow, ruleset or setting touched, no other seat's branch touched. Mutations ran in a throwaway
detached worktree, asserted clean before and after; the probe refuses a dirty checkout. Routed to
**HORUS** as author.
