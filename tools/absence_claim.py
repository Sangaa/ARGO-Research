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


def additional_limit(x: int, q_L, alpha):
    """How many may exist BEYOND what was observed, or None for infinite.

    `upper_limit` returns the limit on the TOTAL count N. The first version of
    this tool printed that number in a sentence reading "at most U exist beyond
    what was observed", which at x=5, q_L=0.99, alpha=0.05 said SIX when the
    answer is ONE -- a six-fold overstatement in the single sentence the tool
    exists to produce. Thirteen tests passed throughout, because every one of
    them tested the formula and none tested the sentence. HORUS and ARGO found
    it within hours of the merge.
    """
    u = upper_limit(x, q_L, alpha)
    return None if u is None else u - x


def regime(q_L, alpha):
    """Which of the three cases applies. The middle one is not a corner case:
    at q_L exactly 1 - alpha the limit is finite at x = 0 and infinite at every
    x > 0, so no single sentence about 'any observed count' is true there."""
    d = _frac(q_L) + _frac(alpha) - 1
    return "BELOW" if d < 0 else ("EQUAL" if d == 0 else "ABOVE")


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
    """The answer a seat reads. This is the part that was wrong.

    Every number is labelled TOTAL or ADDITIONAL, because the tool's whole job
    is one sentence and that sentence named the wrong quantity. Every
    explanation is written per regime, because the strict-inequality wording is
    false at the equality boundary in both directions.
    """
    U = upper_limit(x, q_L, alpha)
    extra = additional_limit(x, q_L, alpha)
    reg = regime(q_L, alpha)
    need = _frac(alpha) and (1 - _frac(alpha))
    conf = 1 - _frac(alpha)
    out = {
        "observed_count": x,
        "assumed_capture_lower_bound": str(_frac(q_L)),
        "alpha": str(_frac(alpha)),
        "confidence": str(conf),                 # exact, never rounded
        "regime": reg,
        "capture_threshold": str(need),
        "upper_limit_total": U,                  # on N itself; None == infinite
        "upper_limit_additional": extra,         # on N - x; None == infinite
        "source": ("failure-request-observation/R03_HETEROGENEOUS_CAPTURE_BOUNDS.md "
                   "and reviews/CLAUDE_REV_CAPTURE_BOUND_2026-11-30.md"),
    }

    if U is None:
        out["verdict"] = "NO_FINITE_UPPER_LIMIT"
        out["claim_you_may_write"] = (
            "NOT FOUND IN THE SEARCHED SCOPE" if x == 0
            else f"{x} FOUND IN THE SEARCHED SCOPE")
        out["claim_you_may_not_write"] = (
            "absent / does not exist / there are none / only these exist")
        if reg == "BELOW":
            out["why"] = (
                f"Capture {out['assumed_capture_lower_bound']} is strictly below the "
                f"threshold {out['capture_threshold']}, so no finite upper limit exists "
                f"at ANY observed count, including zero. The bound is sharp: a law "
                f"exists under which the true count is arbitrarily large and you would "
                f"still have observed {x}.")
        else:  # EQUAL, x > 0
            out["why"] = (
                f"Capture {out['assumed_capture_lower_bound']} is EXACTLY the threshold "
                f"{out['capture_threshold']}. At that boundary a finite limit exists only "
                f"when nothing at all was observed; you observed {x}, so there is none. "
                f"This is not the 'any observed count' case -- at x = 0 this same capture "
                f"would give a finite limit of 0.")
    else:
        out["verdict"] = "FINITE_UPPER_LIMIT"
        out["claim_you_may_write"] = (
            f"at most {U} exist IN TOTAL, i.e. at most {extra} beyond the {x} observed, "
            f"at confidence {out['confidence']}")
        out["claim_you_may_not_write"] = (
            f"at most {U} exist BEYOND what was observed -- {U} is the TOTAL")
        if reg == "ABOVE":
            out["why"] = (
                f"Capture {out['assumed_capture_lower_bound']} is strictly above the "
                f"threshold {out['capture_threshold']}, so every total count above {U} "
                f"is excluded by the bound.")
        else:  # EQUAL, x == 0
            out["why"] = (
                f"Capture {out['assumed_capture_lower_bound']} is EXACTLY the threshold "
                f"{out['capture_threshold']}, not above it. At that boundary a zero "
                f"observation excludes every count, which is why this is finite; had you "
                f"observed even one, there would be no finite limit at all.")

    out["always_also_state"] = (
        "what was searched, how, and what was NOT searched -- the bound says "
        "nothing about a scope you did not cover, and a disclaimer does not "
        "convert an unsearched region into a searched one")
    out["also_required_for_this_number_to_mean_anything"] = [
        "the items counted are distinct and the qualifying condition is unambiguous",
        "no false positives and no duplicates in what was observed",
        "the capture bound is a defensible property of the SEARCH, not a feeling",
        "the confidence is conditional on a fixed true count and a valid q_L",
    ]
    if scope:
        out["scope_declared"] = scope
    return out


def report_unknown_capture(x, scope=None):
    """What to write when the capture probability is simply not known.

    This is the ordinary case here and it was missing. A deterministic search
    over a repository does not hand you a calibrated per-item capture
    probability: search rank is not recall, and a no-hit is not a probability.
    Forcing a seat to type a number invents the precision the tool exists to
    prevent -- and the three absence claims this seat got wrong on 2026-11-30
    would all have been typed as 0.6 and felt rigorous.

    So: no numeric inference at all, and the descriptive statement instead.
    Raised by HORUS and ARGO as a usability proposal; adopted.
    """
    out = {
        "observed_count": x,
        "assumed_capture_lower_bound": None,
        "regime": "UNKNOWN_CAPTURE",
        "verdict": "NO_NUMERIC_INFERENCE_POSSIBLE",
        "upper_limit_total": None,
        "upper_limit_additional": None,
        "claim_you_may_write": (
            "NOT FOUND THROUGH THE ROUTES SEARCHED" if x == 0
            else f"{x} FOUND THROUGH THE ROUTES SEARCHED"),
        "claim_you_may_not_write": (
            "absent / does not exist / at most N exist / any statement carrying "
            "a confidence level"),
        "why": ("No capture lower bound was supplied, so there is nothing to put "
                "into the bound. Without a defensible q_L this is a description of "
                "what a search did, not evidence about what exists. Search rank is "
                "not recall, and a no-hit is not a probability."),
        "always_also_state": (
            "which routes were searched and which were not, by name"),
        "source": ("failure-request-observation/R03_HETEROGENEOUS_CAPTURE_BOUNDS.md "
                   "and reviews/CLAUDE_REV_CAPTURE_BOUND_2026-11-30.md"),
    }
    if scope:
        out["scope_declared"] = scope
    return out


def _exact(text, what):
    """Parse a probability from its TEXT, never through a float.

    The whole tool uses exact Fractions, and the first version still declared
    --capture as type=float, so argparse collapsed the value before any of that
    ran: `--capture 0.94999999999999999999` arrived as 0.95 and flipped the
    verdict from "no finite limit" to a finite limit of 0. Exactness that stops
    at the front door is decoration. HORUS found this with an argparse probe.
    """
    t = str(text).strip()
    try:
        v = Fraction(t)                 # accepts "0.95", "19/20", "1"
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError(
            f"{what} must be an exact decimal or fraction such as 0.95 or 19/20, "
            f"not {text!r}")
    return v


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    a.add_argument("--found", type=int, default=0,
                   help="how many you observed (0 for a pure negative result)")
    a.add_argument("--capture", default=None,
                   help="lower bound on the probability that an existing item "
                        "WOULD have been found by your search, as an exact "
                        "decimal or fraction (0.95, 19/20). Use 'unknown' when "
                        "you cannot defend a number -- which is the usual case "
                        "for a repository search, and is not a failure.")
    a.add_argument("--alpha", default="0.05",
                   help="exact decimal or fraction (default 0.05)")
    a.add_argument("--scope", default=None, help="what you actually searched")
    a.add_argument("--json", action="store_true")
    a.add_argument("--self-check", action="store_true")
    args = a.parse_args()
    if args.self_check:
        return self_check()
    if args.capture is None:
        a.error("--capture is required: state the capture probability you are "
                "willing to defend, or 'unknown'. There is no default, because "
                "the default would become the assumption nobody states.")

    if str(args.capture).strip().lower() in ("unknown", "none", "?"):
        r = report_unknown_capture(args.found, args.scope)
    else:
        q = _exact(args.capture, "--capture")
        al = _exact(args.alpha, "--alpha")
        r = report(args.found, q, al, args.scope)

    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    print(f"observed            {r['observed_count']}")
    if r["assumed_capture_lower_bound"] is None:
        print(f"capture assumed     UNKNOWN -- no number was supplied")
    else:
        print(f"capture assumed     >= {r['assumed_capture_lower_bound']}"
              f"   (threshold {r['capture_threshold']}, regime {r['regime']})")
        print(f"confidence          {r['confidence']}  (alpha {r['alpha']})")
        print(f"limit on the TOTAL      {r['upper_limit_total']
                                        if r['upper_limit_total'] is not None else 'INFINITE'}")
        print(f"limit BEYOND observed   {r['upper_limit_additional']
                                        if r['upper_limit_additional'] is not None else 'INFINITE'}")
    print(f"\nVERDICT  {r['verdict']}")
    print(f"  you may write     {r['claim_you_may_write']}")
    print(f"  you may NOT write {r['claim_you_may_not_write']}")
    print(f"\n  {r['why']}")
    print(f"\nALWAYS ALSO STATE: {r['always_also_state']}")
    for extra in r.get("also_required_for_this_number_to_mean_anything", []):
        print(f"  - {extra}")
    print(f"\nsource: {r['source']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
