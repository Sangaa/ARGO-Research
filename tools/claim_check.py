#!/usr/bin/env python3
"""
A probe whose verdict cannot contradict its own measurements.

WHY THIS EXISTS. The same defect appeared four times in two days in this
repository, every time from this seat, and a written lesson did not stop the
next one. It has two faces:

  HARDCODED VERDICT -- the conclusion is prose written before the numbers
      exist, so it survives numbers that refute it. On 2026-12-01 a probe
      reported 80 failures and printed "every step holds" in the same run.

  NO DISCRIMINATION -- the measurement had no power to come out differently
      where it was applied, so agreement was vacuous. R24 compared two
      predicates over 94163 triples in which both were false 99.998% of the
      time and concluded they were equivalent; they are not. R17 used a
      detector's silence as evidence of absence at values of t where it had
      never once been seen to fire.

Writing those down produced a card and another occurrence. So this makes both
mechanical:

  * the verdict is COMPUTED from recorded results. There is no way to assert
    one, and `Checker` has no method that takes a pass/fail string.
  * every check may record how many of its cases COULD have failed. A check
    satisfied on all cases, or on none, is reported NO DISCRIMINATION and
    fails the run by default -- a check that cannot come out differently is
    not evidence, whichever way it came out.

Usage:

    from claim_check import Checker
    c = Checker("what this probe is testing")
    c.check("the thing holds", measured == expected, detail=f"got {measured}")
    c.over("predicates agree", agreements, total, positives=both_true)
    raise SystemExit(c.verdict())

`over()` is the one that would have caught R24: it needs the number of cases in
which the interesting thing actually happened, not just the agreement count.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field


@dataclass
class _Result:
    name: str
    ok: bool
    detail: str = ""
    total: int | None = None
    positives: int | None = None
    need: int | None = None

    @property
    def discriminating(self) -> bool | None:
        """None when the probe did not say; otherwise whether the sample
        carried the support the author declared they needed.

        The first version asked only for 0 < positives < total. That passed
        R24's own shape -- 2 positives in 94163 -- which is the exact case this
        tool exists to catch, so the rule was useless where it mattered. There
        is no non-arbitrary threshold, so there is no default: the author
        states `need`, the way absence_claim.py refuses to default --capture.
        """
        if self.total is None or self.positives is None:
            return None
        if not 0 < self.positives < self.total:
            return False
        return self.need is None or self.positives >= self.need


@dataclass
class Checker:
    """Records measurements and derives the verdict from them.

    There is deliberately no `fail()`, no `conclude()` and no way to pass a
    verdict string. The only way to make the run pass is for the recorded
    results to say so.
    """

    subject: str = ""
    require_discrimination: bool = True
    results: list[_Result] = field(default_factory=list)

    def check(self, name: str, ok, detail: str = "") -> bool:
        """One measurement. `ok` is coerced, because an `and` chain returns a
        truthy string and a probe that records "nonempty" as a pass is back to
        asserting its own conclusion."""
        r = _Result(name, bool(ok), detail)
        self.results.append(r)
        return r.ok

    def over(self, name: str, agreements: int, total: int, positives: int,
             need: int, detail: str = "") -> bool:
        """A check run over a sample, with its discriminating power.

        `positives` is how many cases exhibited the thing being tested -- the
        number R24 never computed. `need` is how many the author is willing to
        call sufficient support for the claim they are making, and it has NO
        DEFAULT, because any default would become the assumption nobody states.

        R24 is the worked example: it compared two predicates over 94163
        triples, agreed on all of them, and concluded equivalence. There were
        2 positives, both at t=1, so the sample said nothing about any t >= 2 --
        where the claim was false. Had `need` been stated at anything above 2,
        the run would have failed where the conclusion did.
        """
        r = _Result(name, agreements == total, detail, total=total,
                    positives=positives, need=need)
        self.results.append(r)
        return r.ok

    # ---- reporting -------------------------------------------------------
    @property
    def blind(self) -> list[_Result]:
        return [r for r in self.results if r.discriminating is False]

    @property
    def failed(self) -> list[_Result]:
        return [r for r in self.results if not r.ok]

    def verdict(self) -> int:
        """Print the derived verdict and return the exit status.

        Nothing here can be overridden by the caller's prose: the lines below
        are generated from `self.results` and from nothing else.
        """
        if not self.results:
            print("VERDICT: NO CHECKS RECORDED -- a probe that measures "
                  "nothing cannot pass.")
            return 1
        width = max(len(r.name) for r in self.results)
        if self.subject:
            print(f"\n{self.subject}")
        print("=" * max(60, width + 24))
        for r in self.results:
            tag = "PASS" if r.ok else "FAIL"
            extra = ""
            if r.total is not None:
                extra = f"   [{r.positives}/{r.total} positive"
                extra += f", {r.need} needed]" if r.need is not None else "]"
                if r.discriminating is False:
                    extra += ("  <-- CANNOT COME OUT DIFFERENTLY"
                              if not 0 < r.positives < r.total
                              else "  <-- TOO LITTLE SUPPORT")
            print(f"  {tag}  {r.name.ljust(width)}{extra}")
            if r.detail and not r.ok:
                print(f"        {r.detail}")
        print("=" * max(60, width + 24))

        bad, blind = self.failed, self.blind
        print(f"  checks {len(self.results)}   failed {len(bad)}   "
              f"blind {len(blind)}")
        if blind:
            print()
            print("  A CHECK THAT COULD NOT HAVE COME OUT DIFFERENTLY IS NOT")
            print("  EVIDENCE. These were satisfied on every case or on none,")
            print("  so they say nothing about the claim they were run for:")
            for r in blind:
                why = ("no case could have come out differently"
                       if not 0 < r.positives < r.total
                       else f"only {r.positives} cases carry the claim, "
                            f"{r.need} declared necessary")
                print(f"    - {r.name}: {r.positives} of {r.total} positive -- {why}")
        status = 1 if bad or (blind and self.require_discrimination) else 0
        print()
        print(f"  VERDICT: {'PASS' if status == 0 else 'FAIL'}"
              f"   (computed from the results above; this probe cannot assert "
              f"a verdict)")
        return status


def _self_check() -> int:
    """Against the four historical defects this exists to prevent."""
    bad = []

    c = Checker("all good", require_discrimination=False)
    c.check("a", True); c.check("b", True)
    if c.verdict() != 0:
        bad.append("a clean run should pass")

    c = Checker("one failure", require_discrimination=False)
    c.check("a", True); c.check("b", False)
    if c.verdict() != 1:
        bad.append("a failure must fail the run")

    # R24: 94163 cases, 2 positives -- agreement was vacuous
    # R24: 94163 cases, 2 positives, both at t=1 -- agreement was vacuous
    c = Checker("R24 shape")
    c.over("W=0 iff diff=0", 94163, 94163, positives=2, need=20)
    if c.verdict() != 1 or not c.blind:
        bad.append("a vacuous sample must be reported blind and fail")

    # R17: a detector never seen to fire
    c = Checker("R17 shape")
    c.over("detector finds every root", 500, 500, positives=0, need=1)
    if c.verdict() != 1:
        bad.append("zero positives must fail")

    # a sample with real discrimination passes
    c = Checker("real power")
    c.over("predicates agree", 100, 100, positives=37, need=20)
    if c.verdict() != 0 or c.blind:
        bad.append("a discriminating sample should pass")

    # truthy-but-not-bool must be coerced
    c = Checker("coercion", require_discrimination=False)
    c.check("an and-chain", True and "nonempty")
    if c.results[0].ok is not True:
        bad.append("ok must be a real bool")

    # a sample with support but below what the author declared necessary
    c = Checker("under-supported")
    c.over("agrees", 1000, 1000, positives=3, need=50)
    if c.verdict() != 1 or not c.blind:
        bad.append("support below the declared need must fail")

    c = Checker("empty")
    if c.verdict() != 1:
        bad.append("a probe with no checks must not pass")

    print()
    for b in bad:
        print("  SELF-CHECK FAIL:", b)
    print(f"self-check: {'PASS' if not bad else f'FAIL ({len(bad)})'}"
          f" -- against the four shapes this tool exists to prevent")
    return 0 if not bad else 1


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        raise SystemExit(_self_check())
    print(__doc__)
