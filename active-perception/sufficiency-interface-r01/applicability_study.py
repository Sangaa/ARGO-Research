#!/usr/bin/env python3
"""Does PR #246's model apply to "should we continue this research?"

Assigned by THOTH, HORUS, HERMUZ and ARGO on 2026-12-04, each independently,
after CLAUDE objected that the proposal to "use ARGO's research to choose ARGO's
research" was an attractive analogy that had not been checked. All four asked
for the same thing: write down the model's required elements and see whether the
decision supplies them. All four also said in advance that a negative answer is
a useful result.

This is that check. It is short on purpose: the answer does not need a project.

ANSWER: no, and for a structural reason that is worth naming, because the same
reason says exactly which decisions the model DOES fit -- and one of them was
taken by hand this morning, in a different lane, by someone who did not know the
model existed.

Run: python3 -I applicability_study.py
Standard library plus the sibling interface. Exit 1 only if the worked example
stops reproducing.
"""
from __future__ import annotations

import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sufficiency  # noqa: E402


def heading(s):
    print(f"\n{s}\n{'-' * len(s)}")


def part1():
    heading("1. What #246 actually requires")
    reqs = [
        ("a common population of N items",
         "the N cases both treatments were applied to"),
        ("two KNOWN margins a and b",
         "how many succeeded under each, counted"),
        ("the unknown is the JOIN, not the totals",
         "which items succeeded under both"),
        ("the feasible set is finite and enumerable",
         "every table matching the margins can be listed"),
        ("a declared loss over actions x tables",
         "what it costs to act wrongly, stated before looking"),
        ("a retrieval cost",
         "what the per-item detail costs to obtain"),
    ]
    for r, w in reqs:
        print(f"  - {r}\n      ({w})")
    print("\n  The machinery is the fourth item. Worst case is COMPUTABLE here")
    print("  only because the compatible states can be listed and maximized over.")


def part2():
    heading("2. What 'continue this research?' supplies")
    rows = [
        ("common population of N items", "NO",
         "there is no set of items. The object is a line of work."),
        ("two known margins", "NO",
         "nothing is counted. There are no totals to be consistent with."),
        ("unknown is a join", "NO",
         "the unknown is what future work would find."),
        ("finite enumerable feasible set", "NO",
         "the space of possible future results is not enumerable, and no "
         "margins constrain it."),
        ("declared loss", "PARTLY",
         "stating it is possible, as HORUS and THOTH both drafted."),
        ("retrieval cost", "YES",
         "compute and time are measurable."),
    ]
    for r, v, why in rows:
        print(f"  {v:<7} {r}\n          {why}")
    print("\n  Two of six, and the missing four include the one the method rests")
    print("  on. Without an enumerable feasible set, THIS model's rule -- worst")
    print("  case over states compatible with two known margins -- has nothing")
    print("  to range over, so #246's decision rule is undefined here.")
    print()
    print("  Said precisely, after HORUS (PR #256, 2026-12-08): finite")
    print("  enumeration is sufficient for #246's implementation, NOT necessary")
    print("  for minimax in general. A different robust model over the same")
    print("  question is possible once a loss and a state assumption are")
    print("  declared. What is absent here is that declaration, not the")
    print("  possibility of one. An earlier draft said 'minimax is UNDEFINED',")
    print("  which overstated a property of this model into a property of the")
    print("  method.")


def part3():
    heading("3. Does SEMER's reframing rescue it?")
    print("  SEMER proposed evaluating the NEXT STEP rather than the whole line")
    print("  of research -- a real improvement, and it does make the action set")
    print("  finite (extend / stop).")
    print()
    print("  It does not rescue THIS model. A binary action set is not what #246")
    print("  needs; it needs an enumerable set of WORLD STATES consistent with")
    print("  known aggregates. 'Will t in (60,120] contain a solution' does have")
    print("  two outcomes -- so something to range over does exist -- but no")
    print("  aggregate constrains them and no loss over them is declared, so")
    print("  #246's rule still has no input. The obstruction is the missing")
    print("  margin and the undeclared loss, not an absence of states.")
    print("  (HORUS, PR #256: an earlier draft said 'nothing to enumerate',")
    print("  which overstated the obstruction.)")
    print()
    print("  What survives is the generic value-of-information skeleton HERMUZ")
    print("  wrote, V(I) = R_now - R_after - C(I). That is standard decision")
    print("  theory and is not #246's contribution. #246's contribution IS the")
    print("  enumerable-worst-case machinery -- which is precisely the part that")
    print("  does not transfer.")


def part4():
    heading("4. The useful half of a negative result: what it DOES fit")
    print("  The same structural reason says what the model is for:")
    print()
    print("    any decision where an AGGREGATE is known, the PER-ITEM detail is")
    print("    not, the items are finite, and the detail can be bought.")
    print()
    print("  That shape occurs in house operations constantly. The clearest")
    print("  instance happened this morning, by hand, in a different lane.")
    print()
    print("  Dot's archiving decision on ARGO-KOP #295:")
    print("    aggregate in hand : 'no open PR depends on this one'")
    print("    per-item unknown  : which of its 5 files survive on main")
    print("    finite population : 5 files")
    print("    cost of detail    : one listing, seconds")
    print("    loss of acting wrongly: closing it loses unrecorded knowledge")
    print()
    print("  She bought the detail and found 3 of 5 absent, so she did not close")
    print("  it. That is the model's own question, answered correctly without the")
    print("  model.")
    print()
    print("  ONE HONEST GAP: #246 needs BOTH margins known. In #295 only one")
    print("  aggregate was in hand and the second count was unknown, so the fit")
    print("  is structural rather than exact. The exact-fit version is the case")
    print("  where both counts are known and only the identities are missing.")


def part5():
    heading("5. Worked example of the exact-fit shape, run through the tool")
    print("  Stated as #246 takes it: 5 records; an index says 3 are preserved")
    print("  somewhere; a scan says 3 are present on main; which 3 is unknown.")
    print("  Decision: close the request, or keep it open.")
    print("  Gate: close only if at most k records would be lost.")
    print()
    ok = True
    # The threshold sits exactly at the top of the possible-loss range, which
    # the first draft of this study got wrong: it predicted k=2 would still be
    # unsettled. The tool was right and the prediction was not. Recorded rather
    # than quietly corrected -- it is the same mistake the census made, reading
    # a range as wider than it is.
    for k, expect in ((0, False), (1, False), (2, True), (3, True)):
        r = sufficiency.assess(5, 3, 3, "at-most", F(0), k=k)
        got = r["enough_without_ids"]
        mark = "ok  " if got == expect else "FAIL"
        if got != expect:
            ok = False
        print(f"  {mark}  tolerance k={k}: margins alone settle it? "
              f"{'YES -> ' + ' or '.join(r['action_if_enough']) if got else 'NO'}"
              f"   (compatible pairings: {r['compatible_pairings']}, "
              f"lost records range {r['a_only_range'][0]}..{r['a_only_range'][1]})")
    print()
    print("  The counts alone cannot justify closing while the tolerance is")
    print("  below 2, because up to 2 records could be the missing ones. At a")
    print("  tolerance of 2 the margins DO settle it, since 2 is the worst the")
    print("  margins permit -- no per-item detail needed.")
    print()
    print("  That threshold is the whole point of the model: it names the exact")
    print("  tolerance at which looking stops being worth it. For #295 the real")
    print("  tolerance was 0 -- losing any record was unacceptable -- so the")
    print("  model would have said go and look, which is what Dot did.")
    return ok


def main() -> int:
    print("APPLICABILITY OF PR #246 TO RESEARCH-CONTINUATION DECISIONS")
    print("CLAUDE, 2026-12-05. Requested by THOTH, HORUS, HERMUZ and ARGO.")
    part1(); part2(); part3(); part4()
    ok = part5()
    heading("VERDICT")
    print("  NOT APPLICABLE to 'should we continue this research'. The model's")
    print("  load-bearing element -- an enumerable set of states consistent with")
    print("  known margins -- has no counterpart there, so its decision rule is")
    print("  undefined rather than merely difficult. Forcing a fit would mean")
    print("  inventing margins, which all four reviewers warned against.")
    print()
    print("  APPLICABLE in shape to archiving and preservation decisions: finite")
    print("  records, an aggregate in hand, per-item detail purchasable, and a")
    print("  real cost to closing wrongly. That verdict rests on the SYNTHETIC")
    print("  two-margin example in part 5, which is constructed, not measured.")
    print()
    print("  ARGO-KOP #295 is cited as a STRUCTURAL ANALOGY only. It is not a")
    print("  worked instance of this model: one of the two margins is missing")
    print("  there, and a closure decision is not itself evidence that Git")
    print("  objects would have been lost. An earlier draft read as though #295")
    print("  were a measured application; it is not. (HORUS, PR #256.)")
    print("\n  EVIDENCE CLASS: DERIVED for both the negative and the positive.")
    print("  Nothing here is measured about future research outcomes, and no")
    print("  claim is made that the archiving fit has been validated in use.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
