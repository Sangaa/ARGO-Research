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


def _ints(where: str, **vals):
    for k, v in vals.items():
        if isinstance(v, bool) or not isinstance(v, int):
            raise TypeError(f"{where}: {k} must be an int, got "
                            f"{type(v).__name__} {v!r}")


@dataclass
class _Result:
    name: str
    ok: bool
    detail: str = ""
    total: int | None = None
    positives: int | None = None
    need: int | None = None
    starved: list = field(default_factory=list)
    missing: list = field(default_factory=list)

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
        """One measurement. `ok` must be a real bool.

        The first version coerced with bool(), which HORUS, THOTH and the
        maintainer review all flagged on the same day: `check("FAIL")` recorded
        a PASS, and so did `check({"ok": False})`. A probe whose measurement
        helper returns a status string or a result object would have had its
        failures silently converted into successes -- by the guard written to
        stop exactly that. My own test asserted the coercion was correct.

        So: strict. Write `check("x", a == b)`, not `check("x", a and b)`.
        """
        if ok is not True and ok is not False:
            raise TypeError(
                f"check({name!r}) needs a real bool, got {type(ok).__name__} "
                f"{ok!r}. A truthy string or object would be recorded as a "
                f"pass; write an explicit comparison instead of an `and` chain.")
        r = _Result(name, ok, detail)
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
        _ints(name, agreements=agreements, total=total, positives=positives,
              need=need)
        if total < 1:
            raise ValueError(f"over({name!r}): total must be >= 1")
        if not 0 <= agreements <= total:
            raise ValueError(f"over({name!r}): agreements must be in 0..total")
        if not 0 <= positives <= total:
            raise ValueError(f"over({name!r}): positives must be in 0..total")
        if not 1 <= need <= total:
            raise ValueError(
                f"over({name!r}): need must be in 1..total. need=0 or None "
                f"would make the support requirement vacuous, which is the "
                f"hole this parameter exists to close.")
        r = _Result(name, agreements == total, detail, total=total,
                    positives=positives, need=need)
        self.results.append(r)
        return r.ok

    def across(self, name: str, strata: dict, need_each: int, domain=None,
               detail: str = "") -> bool:
        """A claim over several regions, requiring support in EVERY region.

        This is the R24 fix that `over()` alone does not give, and all three
        reviewers said so independently. R24's claim ranged over t = 1..6; its
        two positive cases were BOTH at t = 1. Pooled, that is "2 positives",
        and any `need` of 2 or less passes it. Stratified, t = 2..6 each carry
        ZERO support and the claim fails where it was actually false.

        `strata` maps a region name to (agreements, total, positives). A region
        with fewer than `need_each` positives is unsupported, and the check
        fails -- a claim is only evidenced where it was tested, and pooling
        destroys exactly that information.

        `domain` is every region the claim is ABOUT. It matters because the
        caller chooses `strata`, so without it the check is satisfied by
        SILENCE: the maintainer review found that omitting a region entirely
        makes `across()` pass, and R24 would have passed by simply not
        mentioning t = 2..6. A region in `domain` with no entry in `strata` is
        UNTESTED and fails, which is the same verdict as unsupported and for
        the same reason.

        It is optional only so that a genuinely exhaustive `strata` need not be
        written twice; passing it is the safe default and omitting it is a
        statement that `strata` IS the domain.
        """
        if not strata:
            raise ValueError(f"across({name!r}): no strata given")
        if not isinstance(need_each, int) or isinstance(need_each, bool) \
                or need_each < 1:
            raise ValueError(f"across({name!r}): need_each must be an int >= 1")
        missing = sorted(set(domain) - set(strata)) if domain else []
        if domain and not set(strata) <= set(domain):
            raise ValueError(
                f"across({name!r}): strata outside the declared domain: "
                f"{sorted(set(strata) - set(domain))}")
        agree = tot = pos = 0
        starved = []
        for region, triple in sorted(strata.items()):
            a, t, pz = triple
            _ints(f"{name}:{region}", agreements=a, total=t, positives=pz)
            if t < 1 or not 0 <= a <= t or not 0 <= pz <= t:
                raise ValueError(f"across({name!r}): bad counts for {region!r}")
            agree += a; tot += t; pos += pz
            if pz < need_each:
                starved.append((region, pz))
        d = detail
        parts = []
        if missing:
            parts.append(f"{len(missing)} of {len(domain)} declared regions were "
                         f"NOT TESTED ({', '.join(missing[:6])})")
        if starved:
            shown = ", ".join(f"{r}={n}" for r, n in starved[:6])
            parts.append(f"{len(starved)} of {len(strata)} tested regions below "
                         f"{need_each} positives ({shown})")
        if parts:
            d = "; ".join(parts + ([detail] if detail else []))
        n_regions = len(domain) if domain else len(strata)
        r = _Result(name, agree == tot and not starved and not missing, d,
                    total=tot, positives=pos,
                    need=need_each * n_regions)
        r.starved = starved
        r.missing = missing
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
        unsupported = [r for r in self.results if r.discriminating is None]
        print(f"  checks {len(self.results)}   failed {len(bad)}   "
              f"blind {len(blind)}   without support data {len(unsupported)}")
        if unsupported and len(unsupported) == len(self.results):
            print("  Every check here is a bare assertion with no sample behind")
            print("  it. That is fine for a deterministic fact and says nothing")
            print("  about a claim over a population -- use over() or across()")
            print("  for those.")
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

    # a non-bool must be REFUSED, not coerced. The first version coerced, so
    # check("FAIL") recorded a pass -- in the guard written to stop exactly
    # that kind of thing.
    for value in ("FAIL", "nonempty", {"ok": False}, 1, 0, None):
        try:
            Checker(require_discrimination=False).check("x", value)
        except TypeError:
            pass
        else:
            bad.append(f"check() accepted a non-bool: {value!r}")

    # over() must refuse counts that make the support requirement vacuous
    for kwargs in ({"need": 0}, {"need": 11}, {"positives": 20},
                   {"positives": -1}, {"agreements": 11}):
        args = {"agreements": 10, "total": 10, "positives": 3, "need": 2}
        args.update(kwargs)
        try:
            Checker().over("x", **args)
        except (ValueError, TypeError):
            pass
        else:
            bad.append(f"over() accepted {kwargs}")
    for kwargs in ({"need": None}, {"positives": 1.5}, {"total": True}):
        args = {"agreements": 10, "total": 10, "positives": 3, "need": 2}
        args.update(kwargs)
        try:
            Checker().over("x", **args)
        except (ValueError, TypeError):
            pass
        else:
            bad.append(f"over() accepted {kwargs}")

    # R24 stratified: support exists only in one region out of six
    c = Checker("R24 stratified")
    c.across("W=0 iff diff=0",
             {"t=1": (300, 300, 2), **{f"t={t}": (15000, 15000, 0) for t in range(2, 7)}},
             need_each=1)
    if c.verdict() != 1:
        bad.append("a claim supported in only one region must fail")

    # omitting the region that would break the claim must not pass
    c = Checker("omission")
    c.across("claim", {"t=1": (300, 300, 2)}, need_each=1,
             domain=[f"t={t}" for t in range(1, 7)])
    if c.verdict() != 1:
        bad.append("omitting a declared region must fail")

    try:
        Checker().across("x", {"a": (1, 1, 1), "z": (1, 1, 1)}, need_each=1,
                         domain=["a", "b"])
    except ValueError:
        pass
    else:
        bad.append("a stratum outside the declared domain must be refused")

    c = Checker("supported everywhere")
    c.across("holds", {f"t={t}": (100, 100, 7) for t in range(1, 6)}, need_each=5)
    if c.verdict() != 0:
        bad.append("support in every region should pass")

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
