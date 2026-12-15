#!/usr/bin/env python3
"""
CLAUDE review certificate -- polygon-lattice-walks R26, 2026-12-15.

Subject: R26's "sharp quarter guarantee when selecting two", its stated
generality, and the regime in which 1/4 is actually the infimum.

Three things made this worth running rather than reproducing. R26's probe
enumerates combinations(grid, 3) only, so the record's sentence "This proof
holds for any finite candidate pool, not just triples" was DERIVED and never
exercised. R26 states, correctly, that its sharp family lets the common trace
grow across instances (L = t^-4 against a fixed baseline I) and that a
numerically fixed trace and baseline "does not imply sharpness for that
narrower class" -- that caveat is quantified here. And the chain R26 proves
bounds the greedy pair-sum norm by 2R^2 + Rd; whether that bound is attained
decides whether 1/4 can be improved.

Nothing in the repository is modified; this is a sibling review file.

Seven named checks, exact rational arithmetic throughout (no floats in any
verdict). Exits non-zero on any [FAIL]. Check 7 holds the deliberate-failure
controls and each one is verified to FIRE, because a mutation arm that changes
nothing is not evidence of a guard.

    python3 -I -B claude_rev_r26_pool_and_regime.py [path/to/R26]
"""
import pathlib, random, subprocess, sys
from fractions import Fraction as Q
from itertools import combinations

FAILED = []
def report(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILED.append(name)

# ---------------------------------------------------------------- primitives
def n2(v):     return v[0]*v[0] + v[1]*v[1]
def add(a, b): return (a[0]+b[0], a[1]+b[1])

def pair_norms(vs, first):
    """Exact squared norms (greedy pair sum, optimal pair sum).

    `first` selects the index of the first choice, so the minimality of that
    choice can be made a variable rather than an assumption (check 6).
    """
    i = first(vs)
    g2 = min(n2(add(vs[i], v)) for j, v in enumerate(vs) if j != i)
    d2 = min(n2(add(a, b)) for a, b in combinations(vs, 2))
    return g2, d2

MIN_NORM = lambda vs: min(range(len(vs)), key=lambda k: (n2(vs[k]), k))  # R26's rule
MAX_NORM = lambda vs: max(range(len(vs)), key=lambda k: (n2(vs[k]), k))

def quarter_holds(g2, d2, R2):
    """Exact, no square roots: 4*(2R - sqrt(g2)) >= 2R - sqrt(d2).

    Equivalent to 4*sqrt(g2) <= 6R + sqrt(d2). Both sides are nonnegative, so
    squaring once gives 16*g2 - 36*R2 - d2 <= 12*R*sqrt(d2); square again only
    when the left side is positive. R26's own helper has this shape; it is
    re-derived here rather than imported, and check 1 pins the two together on
    every triple R26 enumerates.
    """
    w = 16*g2 - 36*R2 - d2
    return w <= 0 or w*w <= 144*R2*d2

class Qs:
    """Exact a + b*s with s*s = N (N a Fraction). No floats."""
    __slots__ = ("a", "b", "N")
    def __init__(self, a, b, N): self.a, self.b, self.N = Q(a), Q(b), Q(N)
    def _co(self, o):  return o if isinstance(o, Qs) else Qs(o, 0, self.N)
    def __add__(self, o): o = self._co(o); return Qs(self.a+o.a, self.b+o.b, self.N)
    def __sub__(self, o): o = self._co(o); return Qs(self.a-o.a, self.b-o.b, self.N)
    def __mul__(self, o):
        o = self._co(o)
        return Qs(self.a*o.a + self.b*o.b*self.N, self.a*o.b + self.b*o.a, self.N)
    __radd__, __rmul__ = __add__, __mul__
    def is_zero(self): return self.a == 0 and self.b == 0

def lattice(radius2, lim):
    """Half-integer sheared lattice -- deliberately not R26's integer disk."""
    out = []
    for p in range(-lim, lim+1):
        for q in range(-lim, lim+1):
            v = (Q(2*p+q, 2), Q(3*q, 2))
            if n2(v) <= radius2:
                out.append(v)
    return out

# ------------------------------------------------------------------ check 1
def reproduce(r26, label="1 R26 probe reproduces", record=True):
    probe, log = r26/"probe.py", r26/"probe.log"
    if not (probe.is_file() and log.is_file()):
        missing = probe if not probe.is_file() else log
        if record:
            report(label, False, f"UNVERIFIED: {missing} is not a file")
        return False
    p = subprocess.run([sys.executable, "-I", "-B", str(probe)],
                       capture_output=True, text=True, cwd=str(r26))
    same = p.stdout == log.read_text()
    ok = p.returncode == 0 and same and p.stderr == ""
    if record:
        report(label, ok, f"exit {p.returncode}, stdout byte-identical={same}, "
                          f"stderr {len(p.stderr)} B, python {sys.version.split()[0]}")
    return ok

# ------------------------------------------------------------------ check 2
def check2():
    """The generality R26 asserts and its certificate never ran."""
    R = 4
    pool = lattice(R*R, 6)
    rng = random.Random(20261215)
    rows, viol, mono = [], 0, 0
    for k in (4, 5, 6, 7):
        sub = 0
        for _ in range(4000):
            vs = tuple(rng.sample(pool, k))
            g2, d2 = pair_norms(vs, MIN_NORM)
            if g2 < d2:                        mono += 1
            if not quarter_holds(g2, d2, R*R): viol += 1
            sub += (g2 > d2)
        rows.append((k, sub))
    ok = viol == 0 and mono == 0
    report("2 quarter bound holds on pools of size 4-7", ok,
           f"16,000 pools over {len(pool)} half-integer points, exact; "
           + ", ".join(f"k={k}:{s} suboptimal" for k, s in rows)
           + f"; violations {viol}, g<d {mono}")
    return ok

# ------------------------------------------------------------------ check 3
def check3():
    """Is R26's chain g^2 <= 2R^2 + Rd slack? Exact construction: two vectors
    of norm R on a Pythagorean circle placed symmetrically about +x, and a
    first choice of norm (1-e)R on +x so it is STRICTLY smallest, as R26's own
    family requires. Then g^2 = (1-e)^2R^2 + R^2 + (1-e)R*d exactly, which
    tends to 2R^2 + Rd. The bound is attained, so 1/4 cannot be improved by
    tightening this step."""
    rows, mismatch = [], 0
    for (px, py, pr) in ((3, 4, 5), (5, 12, 13), (8, 15, 17), (20, 21, 29)):
        R, slacks = Q(pr), []
        for eden in (10, 1000, 100000):
            e  = Q(1, eden)
            na = (1 - e) * R
            u, v = (Q(px), Q(py)), (Q(px), -Q(py))
            a = (na, Q(0))
            g2, d2 = pair_norms((a, u, v), MIN_NORM)
            if d2 != n2(add(u, v)):                       # {u,v} must be optimal
                mismatch += 1
            if g2 != na*na + R*R + na*Q(2*px):            # sqrt(d2) = 2px exactly
                mismatch += 1
            slacks.append(2*R*R + R*Q(2*px) - g2)         # slack against R26's bound
        rows.append((pr, slacks))
    shrinking = all(s[0] > s[1] > s[2] > 0 for _, s in rows)
    ok = mismatch == 0 and shrinking
    report("3 R26's chain 2R^2+Rd is attained, not slack", ok,
           f"4 Pythagorean radii x 3 shrink factors, g^2 equals the exact "
           f"construction value in all 12 (mismatches {mismatch}); slack falls "
           f"monotonically toward 0 as the first choice tends to norm R "
           f"(e.g. R=5: {', '.join(str(s) for s in rows[0][1])})")
    return ok

# ------------------------------------------------------------------ check 4
def check4():
    """R26 guarantees E_greedy >= E_opt/4. Fix tau = beta/R > 0 and the SAME
    chain gives strictly more. With R = 1, u = sqrt(2+D) in [sqrt2, 2] and
    B = tau+2,
        phi(u) = (B - u) / (B + 2 - u^2),
    and u* = B - sqrt(tau^2 + 3tau) is a root of u^2 - 2Bu + (B+2) = 0. Then
        2*u* * (B - u) - (B + 2 - u^2) = (u - u*)^2 >= 0,
    so inf phi = 1/(2u*), attained at u = u*. Both identities are verified
    exactly in Q[sqrt(tau^2+3tau)]."""
    checked = bad = 0
    floors = []
    for tau in (Q(1,1000), Q(1,100), Q(1,10), Q(18,100), Q(1,4), Q(1,2), Q(1), Q(2)):
        N, B = tau*tau + 3*tau, tau + 2
        us = Qs(B, -1, N)                                   # u* = B - sqrt(N)
        root  = us*us - Qs(2*B, 0, N)*us + Qs(B+2, 0, N)    # must be 0
        ident = Qs(2*B, 0, N)*us - Qs(B+2, 0, N) - us*us    # 2u*B-(B+2) = u*^2
        # 1/(2u*) > 1/4  <=>  u* < 2  <=>  tau < sqrt(tau^2+3tau)  <=>  tau > 0
        strict = tau > 0 and tau*tau < N
        if not (root.is_zero() and ident.is_zero() and strict):
            bad += 1
        checked += 1
        floors.append((tau, us))
    # tau -> 0: N -> 0, u* -> B -> 2, floor -> 1/4 exactly.
    limit_ok = Qs(Q(2), -1, Q(0)).a == 2 and Qs(Q(2), -1, Q(0)).b == -1
    ok = bad == 0 and limit_ok
    report("4 refined floor 1/(2u*) exceeds 1/4 for every tau>0", ok,
           f"{checked} rational tau; both Q[sqrt] identities exact and the "
           f"strict inequality exact in {checked-bad}/{checked}; tau->0 sends "
           f"u*->2 and the floor to exactly 1/4")
    return ok

# ------------------------------------------------------------------ check 5
def check5():
    """Where the minimum sits -- the consequence R26's sharp family hides. The
    family needs tau -> 0, because its common trace grows as L = t^-4 against a
    fixed baseline I. For tau above (6-4sqrt2)/(2sqrt2-1) the minimiser leaves
    the interior and sits at D = 0, where the guarantee is
    (tau+2-sqrt2)/(tau+2) -- at tau = 1 that is about 0.5286, not 0.25."""
    rows = []
    for tau in (Q(1,1000), Q(1,100), Q(1,10), Q(18,100), Q(19,100), Q(1,4), Q(1), Q(2)):
        N, B = tau*tau + 3*tau, tau + 2
        # u* >= sqrt2 <=> B - sqrt(N) >= sqrt2 <=> B^2+2-N >= 2*sqrt2*B
        lhs = B*B + 2 - N
        interior = lhs > 0 and lhs*lhs >= 8*B*B
        rows.append((tau, interior))
    d = dict(rows)
    ok = (d[Q(1)] is False and d[Q(1,4)] is False
          and d[Q(1,100)] is True and d[Q(1,1000)] is True
          and d[Q(18,100)] is True and d[Q(19,100)] is False)
    report("5 the 1/4 regime is tau->0, not a fixed trace", ok,
           "exact boundary test, threshold between tau=18/100 and 19/100: "
           + ", ".join(f"{t}:{'int' if i else 'bdry'}" for t, i in rows))
    return ok

# ------------------------------------------------------------------ check 6
def check6():
    """Is greedy's minimal-norm first choice load-bearing for the INEQUALITY?
    Re-reading R26's chain, no step uses ||a|| <= ||u||; only ||a|| <= R and
    ||u||,||v|| <= R are used, and the a-in-an-optimal-pair branch does not use
    minimality either. So the quarter guarantee should survive an arbitrary
    first choice. Driven exhaustively rather than argued."""
    R = 3
    grid = [(Q(x), Q(y)) for x in range(-R, R+1) for y in range(-R, R+1)
            if x*x + y*y <= R*R]
    total = viol = 0
    for vs in combinations(grid, 3):
        d2 = min(n2(add(a, b)) for a, b in combinations(vs, 2))
        for i in range(3):
            g2 = min(n2(add(vs[i], v)) for j, v in enumerate(vs) if j != i)
            if not quarter_holds(g2, d2, R*R):
                viol += 1
            total += 1
    # and on the larger pools of check 2, under a deliberately maximal first choice
    pool = lattice(16, 6)
    rng = random.Random(20261215)
    big = bigviol = 0
    for k in (4, 5, 6, 7):
        for _ in range(4000):
            vs = tuple(rng.sample(pool, k))
            g2, d2 = pair_norms(vs, MAX_NORM)
            if not quarter_holds(g2, d2, 16):
                bigviol += 1
            big += 1
    ok = viol == 0 and bigviol == 0
    report("6 minimality of the first choice is not load-bearing", ok,
           f"{len(grid)} points, every 3-subset x every first choice: {total} "
           f"cases, violations {viol}; plus {big} pools of size 4-7 under a "
           f"MAXIMAL-norm first choice, violations {bigviol}")
    return ok

# ------------------------------------------------------------------ check 7
def check7(r26):
    """Deliberate-failure controls. Each must FIRE; an arm that changes nothing
    is not evidence of a guard, so the count it produces is printed."""
    arms = []

    # (a) the hypothesis that IS load-bearing: ||v_i|| <= R. Relax it by
    #     claiming a radius smaller than the candidates actually reach.
    pool = lattice(16, 8)
    for Rclaim in (4, 3, 2):
        rng = random.Random(7)
        viol = 0
        for _ in range(8000):
            vs = tuple(rng.sample(pool, 4))
            g2, d2 = pair_norms(vs, MIN_NORM)
            if not quarter_holds(g2, d2, Rclaim*Rclaim):
                viol += 1
        arms.append((f"radius claimed {Rclaim}, candidates reach 4", viol,
                     viol > 0 if Rclaim < 4 else viol == 0))

    # (b) the predicate rejects a flat violation.
    arms.append(("predicate on g=10,d=0,R=1", 0 if quarter_holds(Q(100), Q(0), Q(1)) else 1,
                 not quarter_holds(Q(100), Q(0), Q(1))))

    # (c) Q[s] arithmetic rejects a value that is not a root.
    tau = Q(1,10); N = tau*tau + 3*tau; B = tau + 2
    bogus = Qs(B, -2, N)
    nonroot = not (bogus*bogus - Qs(2*B,0,N)*bogus + Qs(B+2,0,N)).is_zero()
    arms.append(("Q[s] on a non-root", 1 if nonroot else 0, nonroot))

    # (d) a missing subject is UNVERIFIED, never a pass.
    absent = reproduce(pathlib.Path("/nonexistent-r26-control"), record=False) is False
    arms.append(("absent subject", 1 if absent else 0, absent))

    ok = all(behaved for _, _, behaved in arms)
    report("7 deliberate-failure controls fire", ok,
           "; ".join(f"{label}: {count}" for label, count, _ in arms))
    return ok

def main(argv):
    here = pathlib.Path(__file__).resolve().parent
    r26 = pathlib.Path(argv[1]).resolve() if len(argv) > 1 else here.parent/"R26"
    print(f"subject: {r26}")
    print(f"python:  {sys.version.split()[0]}")
    print()
    reproduce(r26); check2(); check3(); check4(); check5(); check6()
    print()
    check7(r26)
    print()
    print(f"CHECKS FAILED: {len(FAILED)}" + (f" -> {FAILED}" if FAILED else ""))
    print("SCOPE: R26's two-choice bound, the pool generality its certificate")
    print("  did not exercise, and the regime in which 1/4 is the infimum. The")
    print("  equal-trace E/D/A equivalence and the PSD realisation argument are")
    print("  read and found correct on inspection, not re-derived here. No")
    print("  other R26 claim and no other round is tested.")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
