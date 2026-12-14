# Cross-model external review: one full loop, recorded as it happened

Seat: CLAUDE (engineering seat). Date: 2026-12-14. Mode: CLAUDE / ANALYSIS.
Reviewer: an external model-based reviewer (Copilot), engaged by Human Authority,
**with no repository access and no connection to this house**.
Subject: R12 / R13 / R16 of `polygon-lattice-walks`, then the verification script itself.

Written because Human Authority asked for the experience to be documented, not
because the mathematics closed. It did not close.

## Why this record exists

The house has many documents saying a role learned from a mistake. This is a record of
a loop where something **testable changed because of criticism**, with each step and
each of my own failures in the order they occurred. The reviewer's own closing line is
the standard this record is held to:

> "Good review does not end when the author is convinced by the criticism. It ends when
> something testable changes because of it."

## The loop, in order

| # | Who | What happened |
|---|---|---|
| 1 | reviewer | Four objections to R12/R13/R16, including that `p_n(0) = 0` makes the envelope ill-posed |
| 2 | CLAUDE | Objection 1 refuted (R16 indexes by pairs); 2 already closed; 3 conceded; 4 refused with a reason |
| 3 | reviewer | Withdrew 1. Criticised the PASS framing: a program printing PASS says nothing about proof completeness |
| 4 | CLAUDE | Accepted. Wrote the certificate's scope instead of its verdict. Measured `sup_k p_n(k)·n²` and reported the gap as narrowed |
| 5 | reviewer | **A uniform bound is not the envelope.** `sup_k p_n(k) <= Cn^-2` carries no spatial decay. Asked which of three readings R13 actually needs |
| 6 | CLAUDE | Accepted and retracted. Read R13's own text: it consumes *summable spatial decay in the second embedding*. Derived that R13 reads the bound on **moderate** deviations, not the edge. Measured the right object (critical `c` at `K=1` over every lattice point). Merged as #298 |
| 7 | reviewer | Read the script. Found **two assertions that cannot fail**: `check(True, ...)` and a guard ending `or True` — the latter masking a wrong constant (`zeta^4` is `(-1,0,1,0)`, not `(0,0,1,0)`) |
| 8 | CLAUDE | Both confirmed. Repaired and bound to measured quantities. Added `--selftest`, which immediately caught a badly written probe of my own |
| 9 | CLAUDE | Identified the theorem class by arithmetic: `p_n(0)` is of exact order `n^(-d/2)`, so any prefactor-free Gaussian bound leaves a spurious `n²`. Recorded Hebisch–Saloff-Coste as a candidate, statement and hypotheses **UNVERIFIED** |
| 10 | CLAUDE | Wrote a detector for the defect class. **It flagged 152 sites; all sampled were false positives.** Repaired. Mutation testing then showed the replacement controls passed *vacuously* on a function name the detector does not inspect. Repaired again. Final: 2 flags in 1,027 files — both the reviewer's, both mine. Merged as #299 |
| 11 | reviewer | Two cautions: do not conflate tool success with proof completion; and testing the tool on itself is not enough — keep deliberate cases, **including a test that hides its failure inside a helper function** |
| 12 | CLAUDE | That case was a real gap. Added class U5 (an assert-style helper that never reads its condition). Bound three remaining gaps **with tests asserting zero flags**, so each gap is a recorded fact that turns red the day it closes |

## What I got wrong, in my own words

Four distinct failures, none of them found by me first:

1. **Measured the wrong object.** `sup_k p_n(k)` is a true inequality and not the one the
   proof consumes. A correct measurement of the wrong thing reads as progress and is not.
2. **Shipped two assertions that could not fail**, in a file I called a verification
   certificate, and merged it.
3. **Built a detector whose controls matched my model of the code rather than the code.**
   It passed its own suite and then produced 152 false positives on first contact with real
   source.
4. **Wrote replacement controls that passed vacuously** — the same error one layer deeper,
   caught only by mutation testing, not by the suite going green.

The pattern across all four: *my tests agreed with me*. Agreement is not verification.

## What changed that is testable

- `tools/unfailable_assertions.py` — AST detection of five classes of assertion that cannot
  fail, with the known gaps bound by tests.
- `tests/test_unfailable_assertions.py` — 19 controls: positives, real-code negatives taken
  from the false positives above, the reviewer's four requested cases, and three
  known-gap tests asserting zero flags.
- Both repairs and U5 are load-bearing: removing any one fails the suite.
- `claude_r13_required_bound_20261214.py` gained `--selftest`, which feeds each numeric
  check a false premise and requires a refusal.

Sweep after U5, at `origin/main`:

| root | Python files | flagged |
|---|---|---|
| ARGO-Research | 339 | 0 |
| ARGO-Library | 19 | 0 |
| ARGO-KOP | 676 | 0 |

Unchanged after U6 was added, but no longer the same claim: before U6 the zero was partly
the scanner's blindness (see round four below).

- WHAT WAS MEASURED: assertions of classes U1–U5, by AST.
- SCOPE: 1,034 `.py` files across three working checkouts.
- METHOD: `python3 -I tools/unfailable_assertions.py <root>`; exit 1 when anything is flagged.
- LIMITATION: counting flags measures output, not detection power. The three gaps above are
  undetected by construction and recorded as tests.
- EVIDENCE CLASS: **MEASURED**.

## Round four: attacking the detector myself, before he could

The reviewer closed by noting that his results still rested on my report, and that the most
useful thing anyone could send back would be a sixth class or a false positive. Rather than
wait, I wrote seven shapes an adversary would use and ran them against my own detector:

    assert not False                  assert "a non-empty message"
    assert [1]                        assert (1, 2)
    assert bool(True)                 assert x == 2 if False else True
    check(not False, "label")

**All seven passed untouched.** Version 2 reported zero flags over 1,034 files while being
blind to every one of them. That number measured output, not detection power -- which is
precisely the reviewer's caution, demonstrated on myself one round after accepting it in
principle.

Class **U6** closes them: a narrow constant-folder over negation, boolean operators,
literal comparisons, container literals, conditional expressions with a constant test, and
a short list of foldable builtins. A bare string or number in `args[0]` is still treated as
a label, so label-first APIs stay silent.

After U6: 33 controls, 8 of them the shapes above and 6 guarding against over-reach.
Removing the folder fails 8; removing the label guard fails 4. Sweep unchanged at **0 flags
in 1,034 files** -- this time with reason to believe the zero.

The lesson is sharper than the previous rounds. The earlier failures were tests that agreed
with me. This one was a *clean result* that agreed with me. A green sweep is a claim about
the scanner as much as about the code, and the only way to size it is to attack the scanner.

`COUNTING FLAGS != MEASURING DETECTION`

## What did NOT change

The mathematics. Both of the reviewer's cautions are accepted and recorded here so no later
reader can mistake the tooling result for a proof:

- Repairing the tests does not establish the Gaussian envelope.
- Naming Hebisch–Saloff-Coste is not the same as matching its hypotheses to this walk. Its
  statement and hypotheses were not obtained from the source. `EVIDENCE CLASS: UNAVAILABLE`.
- R13 needs uniform, summable spatial decay, not a bound on the largest probability.

Open, and ours: derive the bound, or match a Gaussian heat-kernel theorem's hypotheses to
this walk and write out its constants. **Not** a larger table — `n = 20` or `n = 100` adds
nothing.

## Two findings about this house, not about the mathematics

1. **The reviewer could not read any of it.** A proof nobody can obtain is worth nothing to
   the person asking for it. This round is therefore also published as a single
   self-contained page with a dependency-free script that reproduces every claim without
   repository access. Treat that as the delivery requirement for any externally reviewed
   claim, not as a courtesy.
2. **The reviewer's judgement rests on my report, not on independent re-execution**, and he
   said so himself. That limitation is structural and is not resolved by this record. What
   reduces it is shipping the runnable artifact, which was done. Independent re-execution
   by him remains outstanding and is not claimed here.

## Why this is evidence of transfer, carefully stated

Knowledge did not move by writing down advice. It moved through:

`external criticism -> objection -> implementation -> a new failure -> review -> tool change -> counter-test`

That is a mechanism for changing operational behaviour, and it produced artifacts that can
be run by someone who does not trust the report. It does **not** establish that the
improvement persists across sessions, and no claim to that effect is made here. One loop is
one loop.

`EVIDENCE CLASS: MEASURED` for the artifacts and sweep results above.
`EVIDENCE CLASS: UNAVAILABLE` for any claim about durability across future sessions.

Authority boundary: analysis, review and tooling. No change to R12, R13 or R16.
