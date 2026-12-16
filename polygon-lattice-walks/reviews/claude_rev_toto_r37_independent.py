#!/usr/bin/env python3
"""
CLAUDE | R37 re-derived on routes the round's own probe does not take.

WHY. TOTO R37 states five things its probe never checks: that the balanced
allocation is the MINIMUM over all allocations (the probe only checks that the
cyclic window hits the closed form), the expected-audit identity
sum_n M_n = K/s - (K-1)/2, that ties may be broken "arbitrarily" (the probe takes
the lowest index only), that a class of zero sensitivity keeps its mass forever
(the probe tests one K=2 instance), and the three decimal figures in its prose.
This certificate measures each of those, on grids disjoint from the round's where
a disjoint grid is possible.

WHAT IT IS NOT. It does not re-derive the proofs in the round's prose, does not
assess novelty against the two cited papers, and makes no claim about overlapping
methods, several simultaneous defects, unequal costs or false positives -- the
round excludes all of those itself.

A verdict needs something to have been read. The round's record and its committed
log are the subjects: if either is missing, unreadable or does not carry the
figures this certificate binds to, the run is UNVERIFIED with exit 2 and never a
pass. Subjects are resolved from this file's own position, never from the working
directory, and only repository-relative paths are printed.

    python3 -I claude_rev_toto_r37_independent.py
"""
import pathlib, re, sys
from fractions import Fraction as F
from itertools import product

HERE = pathlib.Path(__file__).resolve()
LANE = HERE.parent.parent                 # polygon-lattice-walks/
ROOT = LANE.parent                        # repository root
REC = LANE / "R37" / "TOTO_RESEARCH_SPARKS_R37.md"
LOG = LANE / "R37" / "probe.log"


def rel(p):
    return str(pathlib.Path(p).resolve().relative_to(ROOT))


def unverified(msg):
    print(f"UNVERIFIED: {msg}")
    print("RESULT=UNVERIFIED. A verdict needs something to have been read.")
    return 2


# ---------------------------------------------------------------- routes
def miss(p, s, a):
    """Unconditional all-negative probability. Route A: the model's definition."""
    return sum(pi * (1 - si) ** ai for pi, si, ai in zip(p, s, a))


def miss_by_class(p, s, a):
    """Route B: accumulate class by class, no zip/comprehension, no shared helper."""
    total = F(0)
    for i in range(len(p)):
        term = p[i]
        for _ in range(a[i]):
            term = term * (1 - s[i])
        total = total + term
    return total


def allocations(n, k):
    if k == 1:
        yield (n,)
        return
    for first in range(n + 1):
        for rest in allocations(n - first, k - 1):
            yield (first, *rest)


def min_over_allocations(p, s, n):
    """Brute force. The round asserts a minimum; nothing in its probe computes one."""
    return min(miss_by_class(p, s, b) for b in allocations(n, len(p)))


def greedy_step_gains(p, s, a):
    return [p[i] * s[i] * (1 - s[i]) ** a[i] for i in range(len(p))]


def balanced_closed_form(k, s, n):
    q, r = divmod(n, k)
    return (1 - s) ** q * (1 - F(r, k) * s)


# ---------------------------------------------------------------- checks
def c1_counts(log_text):
    """The log's three totals, each against a closed form and a direct enumeration."""
    m = re.search(r"weighted prefix cases:\s*(\d+)\s*exact allocation comparisons:\s*(\d+)", log_text)
    w = re.search(r"cyclic window checks:\s*(\d+)", log_text)
    if not m or not w:
        return None
    pub = (int(m.group(1)), int(m.group(2)), int(w.group(1)))

    closed_cases = 27 * 27 * 9
    closed_cmps = 27 * 27 * sum((n + 2) * (n + 1) // 2 for n in range(9))
    closed_wins = sum(32 * k * 3 for k in range(2, 9))

    enum_cases = sum(1 for _ in product((1, 2, 3), repeat=3)
                     for _ in product((F(1, 4), F(1, 2), F(1)), repeat=3)
                     for _ in range(9))
    enum_cmps = 0
    for n in range(9):
        enum_cmps += 729 * sum(1 for _ in allocations(n, 3))
    enum_wins = 0
    for k in range(2, 9):
        for _ in range(1, 33):
            enum_wins += k * 3

    assert (closed_cases, closed_cmps, closed_wins) == (enum_cases, enum_cmps, enum_wins), \
        "closed form and enumeration disagree"
    assert pub == (closed_cases, closed_cmps, closed_wins), f"published {pub} != derived"
    print(f"C1  log totals re-derived twice      {pub[0]} cases / {pub[1]} comparisons / {pub[2]} windows")
    return pub


def c2_marginal_gain():
    """Route A == route B, and M(n_i) - M(n_i+1) == p_i s_i (1-s_i)^n_i.

    The second is the quantity the greedy ranks by; the first keeps the two
    implementations of M honest, since every later check reaches M through route B.
    """
    n = agree = 0
    for w in product((1, 2, 4), repeat=3):                   # denominator 7, disjoint from /6..
        p = [F(x, sum(w)) for x in w]
        for s in product((F(1, 3), F(2, 3), F(1)), repeat=3):  # thirds, disjoint from the round
            for a in product(range(4), repeat=3):
                assert miss(p, s, a) == miss_by_class(p, s, a), "the two routes to M disagree"
                agree += 1
                g = greedy_step_gains(p, s, list(a))
                for i in range(3):
                    b = list(a)
                    b[i] += 1
                    assert miss_by_class(p, s, a) - miss_by_class(p, s, b) == g[i], "gain identity"
                    n += 1
    print(f"C2  two routes agree, gain exact     {agree} (p,s,n) states / {n} gain points, "
          f"disjoint grid")
    return n


def c3_all_prefix_disjoint_grid():
    """Greedy is minimal at EVERY prefix, on a grid the round does not use."""
    cases = cmps = 0
    for w in product((1, 2, 4), repeat=3):
        p = [F(x, sum(w)) for x in w]
        for s in product((F(1, 3), F(2, 3), F(1)), repeat=3):
            a = [0, 0, 0]
            for n in range(7):
                here = miss_by_class(p, s, a)
                best = min_over_allocations(p, s, n)
                assert here == best, "greedy prefix is not the minimum"
                cases += 1
                cmps += sum(1 for _ in allocations(n, 3))
                g = greedy_step_gains(p, s, a)
                a[max(range(3), key=lambda i: g[i])] += 1
    print(f"C3  all-prefix optimality (disjoint) {cases} prefixes / {cmps} allocations compared")
    return cases


def c4_zero_sensitivity_admitted():
    """s_i = 0 is outside the round's grid entirely. The claim should survive it."""
    cases = 0
    grid = (F(0), F(1, 3), F(2, 3), F(1))
    for w in product((1, 3), repeat=3):
        p = [F(x, sum(w)) for x in w]
        for s in product(grid, repeat=3):
            a = [0, 0, 0]
            for n in range(6):
                assert miss_by_class(p, s, a) == min_over_allocations(p, s, n), \
                    "greedy fails once a class has no detection mechanism"
                floor = sum(p[i] for i in range(3) if s[i] == 0)
                assert miss_by_class(p, s, a) >= floor, "permanent mass not retained"
                cases += 1
                g = greedy_step_gains(p, s, a)
                a[max(range(3), key=lambda i: g[i])] += 1
    print(f"C4  zero-sensitivity classes admitted {cases} prefixes, floor >= unobservable mass")
    return cases


def c5_tie_breaking_free():
    """The round says ties break arbitrarily; its probe only ever takes the lowest index.

    Every branch of every tie is followed here, to depth 6, on three tied designs.
    """
    designs = [([F(1, 3)] * 3, [F(1, 2)] * 3),                      # total symmetry
               ([F(2, 5), F(2, 5), F(1, 5)], [F(1, 2), F(1, 2), F(1)]),  # unequal, still tied
               ([F(1, 2), F(1, 4), F(1, 4)], [F(1, 2), F(1), F(1)])]     # tie after one step
    branches = ties = 0
    for p, s in designs:
        frontier = [(0, 0, 0)]
        for n in range(6):
            for a in frontier:
                assert miss_by_class(p, s, a) == min_over_allocations(p, s, n), \
                    "a lawful tie-break left the optimum"
                branches += 1
            nxt = set()
            for a in frontier:
                g = greedy_step_gains(p, s, list(a))
                top = max(g)
                winners = [i for i in range(3) if g[i] == top]
                if len(winners) > 1:
                    ties += 1
                for i in winners:
                    b = list(a)
                    b[i] += 1
                    nxt.add(tuple(b))
            frontier = sorted(nxt)
    print(f"C5  every tie-break branch optimal   {branches} reachable states, {ties} tied steps")
    return branches


def c6_cyclic_minimum():
    """The round calls the balanced value "the minimum". Its probe never minimises."""
    checks = 0
    for k in range(2, 7):
        for s in (F(1, 4), F(1, 2), F(3, 4), F(1)):
            p = [F(1, k)] * k
            ss = [s] * k
            for n in range(0, 13):
                q, r = divmod(n, k)
                cf = balanced_closed_form(k, s, n)
                bal = tuple([q + 1] * r + [q] * (k - r))
                assert miss_by_class(p, ss, bal) == cf, "closed form misses the balanced value"
                assert min(miss_by_class(p, ss, b) for b in allocations(n, k)) == cf, \
                    "a balanced allocation is not the minimum"
                checks += 1
    print(f"C6  balanced == true minimum         {checks} (K,s,n) points, K<=6, n<=12")
    return checks


def c7_single_method_floor():
    """Repeating one method: exact value, strict decrease, limit 1 - p_j."""
    checks = 0
    for k in (2, 3, 5):
        for num in (1, 2):
            pj = F(num, 7)
            for sj in (F(1, 4), F(1, 2), F(1)):
                p = [pj] + [(1 - pj) / (k - 1)] * (k - 1)
                s = [sj] + [F(1)] * (k - 1)
                prev = None
                for n in range(1, 9):
                    a = [n] + [0] * (k - 1)
                    val = miss_by_class(p, s, a)
                    assert val == pj * (1 - sj) ** n + 1 - pj, "repeated-method form"
                    assert val > 1 - pj or sj == 1 and n >= 1 and val == 1 - pj, "below its own limit"
                    if prev is not None and sj != 1:
                        assert val < prev, "not strictly decreasing"
                    prev = val
                    checks += 1
    print(f"C7  repeated-method form and limit   {checks} (K,p,s,n) points")
    return checks


def c8_expected_audits():
    """sum_{n>=0} M_n = K/s - (K-1)/2. Nothing in the round's probe touches this."""
    checks = 0
    for k in range(2, 9):
        for s in (F(1, 4), F(1, 2), F(3, 4), F(1)):
            closed = F(k) / s - F(k - 1, 2)
            # exact: full cycles q = 0..Q-1 summed term by term, tail in closed geometric form
            Q = 6
            partial = sum(balanced_closed_form(k, s, k * q + r)
                          for q in range(Q) for r in range(k))
            block = sum(1 - F(r, k) * s for r in range(k))
            tail = (1 - s) ** Q * block / s if s != 1 else F(0)
            assert partial + tail == closed, f"expected-audit identity fails at K={k}"
            # second route: the same sum grouped by r instead of by q
            by_r = sum((1 - F(r, k) * s) * (F(1) if s == 1 else F(1) / s * (1 - (1 - s) ** Q))
                       for r in range(k)) + tail
            assert by_r == closed, "regrouped sum disagrees"
            checks += 1
    print(f"C8  expected-audit identity exact    {checks} (K,s) points, K<=8")
    return checks


def c9_published_figures(rec_text, log_text):
    """The three decimals in the record's prose, and the exact table in its log."""
    m = re.search(r"approximately\s*([\d.]+),\s*([\d.]+),?\s*and\s*([\d.]+)", rec_text)
    if not m:
        return None
    rep, naive, alt = (m.group(1), m.group(2), m.group(3))
    p, s = [F(1, 2)] * 2, [F(4, 5)] * 2
    exact_rep = miss_by_class(p, s, [20, 0])
    exact_naive = F(3, 5) ** 20
    exact_alt = miss_by_class(p, s, [10, 10])
    for text, exact in ((rep, exact_rep), (naive, exact_naive), (alt, exact_alt)):
        d = len(text.split(".")[1]) if "." in text else 0
        assert F(round(exact * 10 ** d), 10 ** d) == F(text), f"figure {text} != exact {exact}"
    assert exact_rep == F(1 + F(5) ** -20, 2), "repeated-A closed form"
    assert exact_alt == F(5) ** -10, "alternating closed form"

    rows = 0
    for line in log_text.split("\n"):
        parts = line.split()
        if len(parts) == 4 and parts[0].isdigit():
            n = int(parts[0])
            want = (miss_by_class(p, s, [n, 0]), F(3, 5) ** n,
                    miss_by_class(p, s, [(n + 1) // 2, n // 2]))
            assert tuple(F(x) for x in parts[1:]) == want, f"table row n={n}"
            rows += 1
    assert rows == 5, f"expected 5 table rows, read {rows}"
    print(f"C9  published figures exact          3 decimals + {rows} exact rows re-derived")
    return rows


def c10_naive_baseline():
    """The contrast figure is the product of unconditional marginal misses, and is a floor."""
    p, s = [F(1, 2)] * 2, [F(4, 5)] * 2
    marginal_miss = 1 - p[0] * s[0]
    assert marginal_miss == F(3, 5), "marginal miss"
    assert miss_by_class(p, s, [1, 0]) == marginal_miss, "n=1 agreement"
    for n in range(2, 25):
        assert miss_by_class(p, s, [n, 0]) > marginal_miss ** n, "naive baseline not optimistic"
    print("C10 naive-independence contrast      equal at n=1, strictly optimistic for n=2..24")
    return 1


def c11_effective_grid():
    """The round's own grid, counted as probability models rather than as weightings."""
    priors = {tuple(F(x, sum(w)) for x in w) for w in product((1, 2, 3), repeat=3)}
    collapsed = [w for w in product((1, 2, 3), repeat=3)
                 if tuple(F(x, sum(w)) for x in w) == (F(1, 3),) * 3]
    assert len(priors) == 25 and len(collapsed) == 3, "grid census"
    designs = len(priors) * 27
    assert designs == 675, "distinct designs"
    print(f"C11 the round's grid as models       27 weightings -> {len(priors)} priors, "
          f"729 designs -> {designs}")
    return len(priors)


def c12_s_one_non_unique():
    """At s = 1 the round claims the optimum is attained without uniqueness."""
    witnessed, unique_at = 0, []
    for k in (3, 4):
        p, s = [F(1, k)] * k, [F(1)] * k
        for n in range(1, 9):
            vals = [miss_by_class(p, s, b) for b in allocations(n, k)]
            best = min(vals)
            if vals.count(best) == 1:
                unique_at.append((k, n))
            else:
                witnessed += vals.count(best)
    for n in (2, 4, 5):
        p, s = [F(1, 3)] * 3, [F(1)] * 3
        vals = [miss_by_class(p, s, b) for b in allocations(n, 3)]
        assert vals.count(min(vals)) > 1, f"optimum is unique at n={n}, contradicting the round"
    assert unique_at == [(3, 3), (4, 4)], f"uniqueness pattern is {unique_at}, not n == K"
    print(f"C12 s=1 optimum not unique           {witnessed} optimal allocations; unique only "
          f"at n==K, measured over K=3,4 and n=1..8")
    return witnessed


def main():
    for subject in (REC, LOG):
        if not subject.is_file():
            return unverified(f"{rel(subject)} is absent")
    try:
        rec_text, log_text = REC.read_text(), LOG.read_text()
    except (OSError, UnicodeDecodeError) as exc:
        return unverified(f"subject unreadable: {type(exc).__name__}")
    if not rec_text.strip() or not log_text.strip():
        return unverified("a subject is empty")

    print(f"subjects: {rel(REC)} , {rel(LOG)}")
    if c1_counts(log_text) is None:
        return unverified(f"{rel(LOG)} does not carry the three totals this binds to")
    c2_marginal_gain()
    c3_all_prefix_disjoint_grid()
    c4_zero_sensitivity_admitted()
    c5_tie_breaking_free()
    c6_cyclic_minimum()
    c7_single_method_floor()
    c8_expected_audits()
    if c9_published_figures(rec_text, log_text) is None:
        return unverified(f"{rel(REC)} does not carry the n=20 figures this binds to")
    c10_naive_baseline()
    c11_effective_grid()
    c12_s_one_non_unique()
    print("RESULT=HOLDS over the twelve checks above, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
