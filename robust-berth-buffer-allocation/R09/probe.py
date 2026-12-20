"""R09 containment check: R01's unrolled worst-case delay is the solved Lindley recursion.

Source (read 2026-12-21, full text of Section 3): Boxma, Kella & Mandjes,
"On fluctuation-theoretic decompositions via Lindley-type recursions",
arXiv:2212.01811 (dated 6 Dec 2022), Eq. (14)-(16):
    w_n = (w_{n-1} + x_n)^+,  w_0 = 0   =>   w_n = max_{k in 0..n} (s_n - s_k),
    s_0 = 0, s_n = x_1 + ... + x_n.

R01 recursion (R01/ROBUST_BERTH_BUFFER_R01.md):
    D_1 = a_1 + u_1,   D_i = max(a_i, D_{i-1} - g_i) + u_i.
Change of variables (THOTH, this round):
    V_i = D_i - a_i - u_i   gives   V_1 = 0,  V_i = (V_{i-1} + x_i)^+,
    x_i = a_{i-1} + u_{i-1} - g_i - a_i.
So V is the Lindley chain started at index 1, and the source's Eq. (16) gives
    D_i = a_i + u_i + max_{1<=k<=i} sum_{m=k+1..i} x_m
        = max_{1<=k<=i} [ a_k + sum_{m=k..i} u_m - sum_{m=k+1..i} g_m ],
which with a=A, u=B is R01's D_i*. The mapping is a change of variables, not
term-for-term identity, so R09 classifies Q1 as STRUCTURAL_MATCH.

The probe checks, on every small integer instance in a bounded grid:
  C1  R01 recursion == Lindley chain via the substitution == Eq.(16) closed form
      == R01's unrolled formula (four independent computations).
  C2  the worst case over the integer box [0,A]x[0,B] equals the formula at (A,B).
Controls that must fire (each is run and must DISAGREE somewhere):
  K1  substitution without the -a_i term
  K2  Eq.(16) with min instead of max
  K3  R01 formula summing u from k+1 instead of k
If any control agrees everywhere it is inert, and the probe exits 1.

Run: python3 -I probe.py   (exit 0 iff every check holds; stdout is byte-stable)
"""
import itertools
import sys


def r01_recursion(a, u, g):
    d = a[0] + u[0]
    out = [d]
    for i in range(1, len(a)):
        d = max(a[i], d - g[i]) + u[i]
        out.append(d)
    return out


def lindley_chain(a, u, g, drop_a=False):
    v = 0
    out = [a[0] + u[0]]
    for i in range(1, len(a)):
        x = a[i - 1] + u[i - 1] - g[i] - (0 if drop_a else a[i])
        v = max(v + x, 0)
        out.append(v + a[i] + u[i])
    return out


def eq16_closed(a, u, g, use_min=False):
    n = len(a)
    xs = [0] + [a[i - 1] + u[i - 1] - g[i] - a[i] for i in range(1, n)]
    s = [0]
    for i in range(1, n):
        s.append(s[-1] + xs[i])
    pick = min if use_min else max
    return [a[i] + u[i] + pick(s[i] - s[k] for k in range(0, i + 1)) for i in range(n)]


def r01_unrolled(a, u, g, shift_u=False):
    n = len(a)
    out = []
    for i in range(n):
        terms = []
        for k in range(i + 1):
            lo = k + 1 if shift_u else k
            terms.append(a[k] + sum(u[lo:i + 1]) - sum(g[k + 1:i + 1]))
        out.append(max(terms))
    return out


def instances():
    for n in (1, 2, 3, 4):
        for a in itertools.product(range(3), repeat=n):
            for u in itertools.product(range(3), repeat=n):
                for gtail in itertools.product(range(3), repeat=n - 1):
                    yield list(a), list(u), [0] + list(gtail)


def main():
    checked = 0
    fails = 0
    k1 = k2 = k3 = 0
    for a, u, g in instances():
        ref = r01_recursion(a, u, g)
        others = (lindley_chain(a, u, g), eq16_closed(a, u, g), r01_unrolled(a, u, g))
        checked += 1
        if any(o != ref for o in others):
            fails += 1
        if lindley_chain(a, u, g, drop_a=True) != ref:
            k1 += 1
        if eq16_closed(a, u, g, use_min=True) != ref:
            k2 += 1
        if r01_unrolled(a, u, g, shift_u=True) != ref:
            k3 += 1
    print("C1 instances (n<=4, a,u,g in 0..2):", checked)
    print("C1 disagreements among four computations:", fails)

    worst_checked = 0
    worst_fails = 0
    for n in (1, 2, 3):
        for A in itertools.product(range(3), repeat=n):
            for B in itertools.product(range(3), repeat=n):
                for gtail in itertools.product(range(3), repeat=n - 1):
                    g = [0] + list(gtail)
                    best = None
                    for a in itertools.product(*[range(x + 1) for x in A]):
                        for u in itertools.product(*[range(x + 1) for x in B]):
                            d = r01_recursion(list(a), list(u), g)
                            best = d if best is None else [max(p, q) for p, q in zip(best, d)]
                    worst_checked += 1
                    if best != r01_unrolled(list(A), list(B), g):
                        worst_fails += 1
    print("C2 boxes (n<=3, A,B,g in 0..2):", worst_checked)
    print("C2 worst case != formula at (A,B):", worst_fails)
    print("K1 drop -a_i, instances that disagree:", k1)
    print("K2 min for max, instances that disagree:", k2)
    print("K3 u from k+1, instances that disagree:", k3)

    ok = fails == 0 and worst_fails == 0 and k1 > 0 and k2 > 0 and k3 > 0
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
