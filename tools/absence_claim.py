#!/usr/bin/env python3
"""
What is a negative result in this repository actually worth?

APPLIED FROM: failure-request-observation R03 (HORUS) and
`failure-request-observation/reviews/CLAUDE_REV_CAPTURE_BOUND_2026-11-30.md`.

The research result, in one line. If every existing item has capture
probability at least `q_L` and nothing stronger is assumed, then

    P(X <= x)  <=  min(1, N(1 - q_L) / (N - x))

and this is sharp: a two-point law putting mass b at x and 1-b at N attains it.
The consequence the review proved, which is the part that matters here: when
q_L < 1 - alpha there is NO FINITE upper confidence limit on the true count N,
at ANY observed count x -- not only at x = 0. Raise N and the extremal law keeps
the all-x event probable, so no finite U(x) can cover.

WHY THIS IS A TOOL AND NOT A PAPER. Every seat here publishes negative results:
"not found", "no such record", "absent from both repositories". On 2026-11-30
this seat published three absence claims that were wrong, in one day, and the
Owner found two of them by hand in one query each. A negative result is the
easiest claim to manufacture and the hardest to check, and the research above
says exactly what one is worth. So this turns it into an answer a seat can get
before writing the sentence.

    python3 -I tools/absence_claim.py --found 0 --capture 0.6
    python3 -I tools/absence_claim.py --found 0 --capture 0.6 --alpha 0.05 --json
    python3 -I tools/absence_claim.py --self-check

Nothing here replaces searching properly. It tells you which SENTENCE your
search entitles you to write.
"""
import argparse, json, math, sys
from fractions import Fraction


def _frac(v):
    """Exact decimal, not binary. 1 - 0.95 is 0.050000000000000044 in floats,
    and this tool's whole job is to be right AT the boundary, where that
    difference decides the answer. The first version of the self-check caught
    exactly this: four off-by-one mismatches, all of them float noise at an
    exact tie."""
    return Fraction(str(v))


def upper_limit(x: int, q_L, alpha):
    """The 1-alpha upper confidence limit on the true count N, or None for infinite.

    N = x is always in the confidence set: if everything that exists was
    observed then P(X <= x) = 1. For N > x the bound applies, and N is EXCLUDED
    when

        N (1 - q_L) / (N - x)  <=  alpha      <=>      N (q_L + alpha - 1) >= alpha * x

    Three regimes, and the middle one is the one that is easy to get wrong:

      q_L + alpha - 1 <  0   (q_L < 1 - alpha)
          Nothing is ever excluded. This is the review's result: NO finite upper
          limit, at ANY observed count, not only at zero.

      q_L + alpha - 1 == 0   (q_L exactly 1 - alpha)
          The condition becomes 0 >= alpha * x. True only when x = 0, so a zero
          observation excludes every N and anything else excludes nothing. The
          review states that this exact boundary is excluded from the
          impossibility claim, and the first version of this function still
          treated it as infinite. The self-check found it.

      q_L + alpha - 1 >  0   (q_L > 1 - alpha)
          N is kept while N < alpha * x / (q_L + alpha - 1), so the limit is the
          largest integer strictly below that threshold, never less than x.
    """
    q, a = _frac(q_L), _frac(alpha)
    if not 0 <= q <= 1:
        raise ValueError("capture probability must be in [0, 1]")
    if not 0 < a < 1:
        raise ValueError("alpha must be in (0, 1)")
    if x < 0:
        raise ValueError("observed count cannot be negative")

    d = q + a - 1
    if d < 0:
        return None
    if d == 0:
        return x if x == 0 else None
    t = a * x / d
    u = math.ceil(t) - 1 if t.denominator == 1 else math.floor(t)
    return max(x, u)


def required_capture(alpha: float) -> float:
    """The capture probability a finite limit requires at all."""
    return 1.0 - alpha


def self_check() -> int:
    """Check the closed form against brute-force exclusion of each N.

    A formula nobody checks is an assertion. This enumerates N directly from
    the bound and compares, which is the same discipline the review applied to
    the research it reviewed.
    """
    bad = 0
    CEILING = 20000
    for q_L in (0.1, 0.5, 0.8, 0.9, 0.95, 0.99):
        for alpha in (0.01, 0.05, 0.1, 0.2):
            for x in (0, 1, 2, 5, 50):
                closed = upper_limit(x, q_L, alpha)
                # N == x is always in the confidence set: everything that exists
                # was observed, so P(X <= x) = 1 > alpha. The bound is only
                # evaluated for N > x, where N - x > 0 and the ratio is defined.
                q, a = Fraction(str(q_L)), Fraction(str(alpha))
                kept = [N for N in range(x + 1, CEILING)
                        if min(Fraction(1), N * (1 - q) / (N - x)) > a]
                brute = max(kept) if kept else x
                if closed is None:
                    ok = bool(kept) and max(kept) == CEILING - 1   # unbounded
                else:
                    ok = brute == closed
                if not ok:
                    bad += 1
                    print(f"  MISMATCH q_L={q_L} alpha={alpha} x={x}: "
                          f"closed={closed} brute={brute}")
    print(f"self-check: {'PASS' if not bad else f'FAIL ({bad})'}"
          f" -- closed form against brute-force exclusion")
    return 0 if not bad else 1


def report(x, q_L, alpha, scope=None):
    U = upper_limit(x, q_L, alpha)
    need = required_capture(alpha)
    out = {
        "observed_count": x,
        "assumed_capture_lower_bound": q_L,
        "alpha": alpha,
        "upper_confidence_limit": U,          # None == infinite
        "capture_required_for_any_finite_limit": round(need, 6),
        "source": ("failure-request-observation/R03_HETEROGENEOUS_CAPTURE_BOUNDS.md "
                   "and reviews/CLAUDE_REV_CAPTURE_BOUND_2026-11-30.md"),
    }
    if U is None:
        out["verdict"] = "NO_FINITE_UPPER_LIMIT"
        out["claim_you_may_write"] = (
            "NOT FOUND IN THE SEARCHED SCOPE" if x == 0
            else f"{x} FOUND IN THE SEARCHED SCOPE")
        out["claim_you_may_not_write"] = (
            "absent / does not exist / there are none / only x exist")
        out["why"] = (
            f"Your capture lower bound {q_L} is at or below 1 - alpha = {need:.3f}. "
            f"The bound is sharp, so a law exists under which the true count is "
            f"arbitrarily large and you would still have observed {x}. No finite "
            f"upper limit exists at ANY observed count, not only at zero.")
    else:
        out["verdict"] = "FINITE_UPPER_LIMIT"
        out["claim_you_may_write"] = (
            f"at most {U} exist beyond what was observed, at confidence {1-alpha:.2f}")
        out["why"] = (f"Capture {q_L} exceeds 1 - alpha = {need:.3f}, so every "
                      f"N > {U} is excluded by the bound.")
    out["always_also_state"] = (
        "what was searched, how, and what was NOT searched -- the bound says "
        "nothing about a scope you did not cover, and a disclaimer does not "
        "convert an unsearched region into a searched one")
    if scope:
        out["scope_declared"] = scope
    return out


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    a.add_argument("--found", type=int, default=0,
                   help="how many you observed (0 for a pure negative result)")
    a.add_argument("--capture", type=float, default=None,
                   help="lower bound on the probability that an existing item "
                        "WOULD have been found by your search. Be honest: an "
                        "exact-string search over one repository is not 0.9.")
    a.add_argument("--alpha", type=float, default=0.05)
    a.add_argument("--scope", default=None, help="what you actually searched")
    a.add_argument("--json", action="store_true")
    a.add_argument("--self-check", action="store_true")
    args = a.parse_args()
    if args.self_check:
        return self_check()
    if args.capture is None:
        a.error("--capture is required: state the capture probability you are "
                "willing to defend. There is no default, because the default "
                "would become the assumption nobody states.")
    r = report(args.found, args.capture, args.alpha, args.scope)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    print(f"observed            {r['observed_count']}")
    print(f"capture assumed     >= {r['assumed_capture_lower_bound']}")
    print(f"alpha               {r['alpha']}  (needs capture > {r['capture_required_for_any_finite_limit']:.3f})")
    print(f"\nVERDICT  {r['verdict']}")
    print(f"  you may write     {r['claim_you_may_write']}")
    if "claim_you_may_not_write" in r:
        print(f"  you may NOT write {r['claim_you_may_not_write']}")
    print(f"\n  {r['why']}")
    print(f"\nALWAYS ALSO STATE: {r['always_also_state']}")
    print(f"\nsource: {r['source']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
