"""CLAUDE review of THOTH's berth R09: does the Lindley mapping hold OFF the frozen grid?

R09's certificate checks four computations on integers with n <= 4 and a, u, g in {0,1,2}
(183,960 instances), and the worst-case corner on 6,813 integer boxes with n <= 3. Both
pass, and every one of the four is load-bearing (mutated separately by this review; each
turns C1 red). What the grid cannot speak about is the regime the lane actually plans in:
longer vessel sequences, magnitudes above 2, and idle gaps LARGER than the delays, where
the Lindley chain spends most of its time at the reflecting barrier.

So this file re-derives the mapping INDEPENDENTLY -- the four computations here are
written from the R01 record (`D_1 = a_1+u_1`, `D_i = max(a_i, D_{i-1}-g_i)+u_i`, with
`g_1 = 0`) and from Boxma-Kella-Mandjes Eq. (16) as R09 quotes it, not imported from
R09/probe.py -- and runs them on exact rationals over three regimes the grid excludes.

    python3 -I claude_rev_r09_beyond_grid.py    (exit 0 iff every check holds)

Exact arithmetic throughout (fractions.Fraction), so nothing here rests on float order.
Deterministic: one fixed seed, stated in the output.
"""
import random
import sys
from fractions import Fraction as F

SEED = 20261221
CASES = 4000


def d_recursion(a, u, g):
    """R01 as the record writes it."""
    d = a[0] + u[0]
    out = [d]
    for i in range(1, len(a)):
        d = max(a[i], d - g[i]) + u[i]
        out.append(d)
    return out


def d_via_lindley(a, u, g):
    """V_i = D_i - a_i - u_i as a reflected chain, then unshift. Written from Eq. (14)."""
    v = F(0)
    out = [a[0] + u[0]]
    for i in range(1, len(a)):
        x = a[i - 1] + u[i - 1] - g[i] - a[i]
        v = max(v + x, F(0))
        out.append(v + a[i] + u[i])
    return out


def d_via_eq16(a, u, g):
    """Eq. (16): w_n = max_k (s_n - s_k) over partial sums of x, then unshift."""
    n = len(a)
    x = [F(0)] + [a[i - 1] + u[i - 1] - g[i] - a[i] for i in range(1, n)]
    s = [F(0)]
    for i in range(1, n):
        s.append(s[-1] + x[i])
    return [a[i] + u[i] + max(s[i] - s[k] for k in range(i + 1)) for i in range(n)]


def d_unrolled(a, u, g):
    """R01's own closed form, read from R01/ROBUST_BERTH_BUFFER_R01.md line 19."""
    n = len(a)
    return [max(a[k] + sum(u[k:i + 1]) - sum(g[k + 1:i + 1]) for k in range(i + 1))
            for i in range(n)]


def rand_vec(rnd, n, hi, denom=4):
    return [F(rnd.randrange(0, hi * denom + 1), denom) for _ in range(n)]


def regime(rnd, name, n_lo, n_hi, hi_au, hi_g, cases):
    """Returns (checked, disagreements, max |spread| seen, how often V sat at 0)."""
    bad = 0
    at_barrier = 0
    steps = 0
    for _ in range(cases):
        n = rnd.randint(n_lo, n_hi)
        a, u = rand_vec(rnd, n, hi_au), rand_vec(rnd, n, hi_au)
        g = [F(0)] + rand_vec(rnd, n - 1, hi_g)
        ref = d_recursion(a, u, g)
        if any(f(a, u, g) != ref for f in (d_via_lindley, d_via_eq16, d_unrolled)):
            bad += 1
        for i in range(n):
            steps += 1
            if ref[i] == a[i] + u[i]:
                at_barrier += 1
    print('  %-34s cases %5d   disagreements %d   at the barrier %d/%d steps'
          % (name, cases, bad, at_barrier, steps))
    return bad


def corner(rnd, cases):
    """The worst case over a box is the corner -- sampled, on rationals, n up to 8.

    Not a proof: interior points can only witness a FAILURE of the corner claim, never
    establish it. Stated as a falsification attempt, which is all a sample can be.
    """
    worse = 0
    for _ in range(cases):
        n = rnd.randint(2, 8)
        A, B = rand_vec(rnd, n, 9), rand_vec(rnd, n, 9)
        g = [F(0)] + rand_vec(rnd, n - 1, 14)
        at_corner = d_recursion(A, B, g)
        for _ in range(12):
            a = [F(rnd.randrange(0, int(x * 4) + 1), 4) for x in A]
            u = [F(rnd.randrange(0, int(x * 4) + 1), 4) for x in B]
            if any(p > q for p, q in zip(d_recursion(a, u, g), at_corner)):
                worse += 1
    print('  %-34s cases %5d   interior points that beat the corner %d'
          % ('C2-off-grid (sampled interiors)', cases, worse))
    return worse


def control(rnd, cases):
    """The same sampler must CATCH a wrong mapping, or it proves nothing about a right one."""
    caught = 0
    for _ in range(cases):
        n = rnd.randint(2, 8)
        a, u = rand_vec(rnd, n, 9), rand_vec(rnd, n, 9)
        g = [F(0)] + rand_vec(rnd, n - 1, 14)
        ref = d_recursion(a, u, g)
        wrong = [max(a[k] + sum(u[k + 1:i + 1]) - sum(g[k + 1:i + 1]) for k in range(i + 1))
                 for i in range(n)]            # R09's own K3: u summed from k+1
        if wrong != ref:
            caught += 1
    print('  %-34s cases %5d   caught %d' % ('control: K3 off-grid', cases, caught))
    return caught


def main():
    rnd = random.Random(SEED)
    print('CLAUDE / berth R09 off-grid replication -- exact rationals, seed %d' % SEED)
    print('four computations re-derived here from the R01 record and Eq. (16), not imported')
    bad = 0
    bad += regime(rnd, 'long sequences (n 5..12, 0..9)', 5, 12, 9, 9, CASES)
    bad += regime(rnd, 'gaps dominate (g up to 40)', 2, 10, 6, 40, CASES)
    bad += regime(rnd, 'tiny delays, big gaps', 2, 10, 1, 20, CASES)
    bad += regime(rnd, 'grid-sized, rational (n 1..4)', 1, 4, 2, 2, CASES)
    worse = corner(rnd, 600)
    caught = control(rnd, 600)
    ok = bad == 0 and worse == 0 and caught > 0
    print('RESULT:', 'PASS' if ok else 'FAIL',
          '-- mapping holds off the grid' if ok else '-- see the row above')
    print('SCOPE: a sample over three regimes the frozen grid excludes. It can falsify the')
    print('  mapping and the corner claim; it cannot prove either. The general step stays the')
    print('  algebra in R09, which this review did not re-prove symbolically.')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
