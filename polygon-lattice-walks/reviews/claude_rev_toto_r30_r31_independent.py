"""CLAUDE independent re-derivation of TOTO R30 and R31.

Written from the prose model in the two rounds, NOT from their probe.py.
Different algorithms on purpose: brute-force simple-path enumeration and a
layer DP replace TOTO's DFS-reachability (R30) and heap Dijkstra (R31);
the PSD test is done by leading principal minors, not by his single
determinant comparison; the sqrt comparisons are done a second time with a
certified integer-sqrt bound instead of his squared rearrangement.
Exit 0 only if every arm agrees. Any disagreement exits 1. Nothing scanned
or nothing compared exits 2.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt
import sys

FAIL = []
NOTE = []
ARMS = 0


def ck(cond, msg):
    global ARMS
    ARMS += 1
    if not cond:
        FAIL.append(msg)
    return cond


# ---------------------------------------------------------------- model
# R30/R31 prose: q>=1, k=q+1, e=1/(8kq^3), r=k/2.
# state (j,l), j in {0,1}, 0<=l<=q; x=r-(j+l)e, y=(jq-l)/(2q)
# H=(beta+k)I+[[x,y],[y,-x]], E0=beta+k-r.
def model(q):
    k = q + 1
    return k, F(1, 8 * k * q ** 3), F(k, 2)


def state_xy(q, j, l):
    k, e, r = model(q)
    return r - (j + l) * e, F(j * q - l, 2 * q)


def psd_minors(q, j, l, w):
    """H+diag(0,w)-E0*I = [[r+x, y],[y, r-x+w]]; PSD by leading minors."""
    k, e, r = model(q)
    x, y = state_xy(q, j, l)
    m11 = r + x
    m22 = r - x + w
    det = m11 * m22 - y * y
    return m11 >= 0 and m22 >= 0 and det >= 0


def need_indep(q, j, l):
    """Least w>=0 making the above PSD. Derived here, not copied."""
    k, e, r = model(q)
    x, y = state_xy(q, j, l)
    # m11 = r+x > 0 always in this family, so PSD <=> det>=0 <=> w >= (y^2-(r^2-x^2))/(r+x)
    return max(F(0), (y * y - (r * r - x * x)) / (r + x))


def states(q):
    return [(j, l) for j in (0, 1) for l in range(q + 1)]


def edges(q, u):
    """|dj|<=1, |dl|<=1, |dn|<=1 with n=j+l: a single replacement moves the
    count by at most one. Same edge set R30/R31 use; inherited from R28."""
    j, l = u
    for dj, dl in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, -1), (-1, 1)):
        v = (j + dj, l + dl)
        if 0 <= v[0] <= 1 and 0 <= v[1] <= q:
            yield v


# ------------------------------------------------- arm A: brute force paths
def all_simple_paths(q):
    s, t = (0, 0), (1, q)
    out, stack = [], [(s, [s], {s})]
    while stack:
        u, path, seen = stack.pop()
        if u == t:
            out.append(path)
            continue
        for v in edges(q, u):
            if v not in seen:
                stack.append((v, path + [v], seen | {v}))
    return out


def brute_optima(q):
    """min over ALL simple paths of (max need, sum need, count of need>0)."""
    best_max = best_sum = best_cnt = None
    for p in all_simple_paths(q):
        ws = [need_indep(q, *u) for u in p]
        mx, sm, ct = max(ws), sum(ws), sum(1 for z in ws if z > 0)
        best_max = mx if best_max is None else min(best_max, mx)
        best_sum = sm if best_sum is None else min(best_sum, sm)
        best_cnt = ct if best_cnt is None else min(best_cnt, ct)
    return best_max, best_sum, best_cnt


# ------------------------------------------------- arm B: layer DP (no heap)
def layer_dp(q):
    """Bellman-Ford style relaxation over the whole state graph, for the three
    monotone objectives. Independent of Dijkstra: relax |V| times."""
    k, e, r = model(q)
    S = states(q)
    s, t = (0, 0), (1, q)
    res = {}
    for name, comb, wfun in (
        ("max", max, lambda u: need_indep(q, *u)),
        ("sum", lambda a, b: a + b, lambda u: need_indep(q, *u)),
        ("cnt", lambda a, b: a + b, lambda u: 1 if need_indep(q, *u) > 0 else 0),
    ):
        INF = None
        d = {u: INF for u in S}
        d[s] = wfun(s)
        for _ in range(len(S)):
            changed = False
            for u in S:
                if d[u] is None:
                    continue
                for v in edges(q, u):
                    z = comb(d[u], wfun(v))
                    if d[v] is None or z < d[v]:
                        d[v] = z
                        changed = True
            if not changed:
                break
        res[name] = d[t]
    return res["max"], res["sum"], res["cnt"]


# ------------------------------------------------- closed forms under review
def w_star_r30(q):
    """R30: w* = Delta/(k-m e), Delta = f(0,m)-r^2, m = ceil(q/2)."""
    k, e, r = model(q)
    m = (q + 1) // 2
    x, y = state_xy(q, 0, m)
    delta = x * x + y * y - r * r
    return delta / (k - m * e), delta, m


def z_n_r31(q, n):
    """R31: z_n = max(0,[min(n,k-n)^2/(4q^2) - k n e + n^2 e^2]/[k-n e])."""
    k, e, r = model(q)
    return max(F(0), (F(min(n, k - n) ** 2, 4 * q * q) - k * n * e + n * n * e * e) / (k - n * e))


# ------------------------------------------------- certified sqrt comparison
def sqrt_bounds(fr, prec=10 ** 30):
    """Rational lo<=sqrt(fr)<=hi with hi-lo <= 1/prec, by integer sqrt."""
    assert fr >= 0
    scaled = fr * prec * prec
    n = isqrt(scaled.numerator // scaled.denominator)
    return F(n, prec), F(n + 1, prec)


def main():
    if len(states(1)) == 0:
        print("[UNVERIFIED] no states enumerated")
        return 2

    # ---- A. brute force vs closed forms, small q (full path enumeration)
    small = [1, 2, 3, 4, 5, 6, 7]
    for q in small:
        k, e, r = model(q)
        bm, bs, bc = brute_optima(q)
        ws, delta, m = w_star_r30(q)
        layers = [z_n_r31(q, n) for n in range(k + 1)]
        ck(bm == ws, f"q={q}: brute minimax {bm} != R30 w* {ws}")
        ck(bs == sum(layers), f"q={q}: brute min-sum {bs} != sum z_n {sum(layers)}")
        ck(bc == q, f"q={q}: brute min active visits {bc} != q={q}")
        ck(bm == max(layers), f"q={q}: brute minimax != max z_n")
        npaths = len(all_simple_paths(q))
        NOTE.append(f"q={q}: {npaths} simple paths enumerated")

    # ---- B. Bellman-Ford vs closed forms, wider q
    for q in [1, 2, 3, 8, 13, 32, 64]:
        k, e, r = model(q)
        dm, ds, dc = layer_dp(q)
        ws, delta, m = w_star_r30(q)
        layers = [z_n_r31(q, n) for n in range(k + 1)]
        ck(dm == ws, f"q={q}: DP minimax {dm} != w*")
        ck(ds == sum(layers), f"q={q}: DP min-sum != sum z_n")
        ck(dc == q, f"q={q}: DP min active visits {dc} != q")

    # ---- C. PSD by leading minors agrees with the need formula, all states
    checked = 0
    for q in [1, 2, 3, 5, 9, 17, 33, 65, 128]:
        for (j, l) in states(q):
            wn = need_indep(q, j, l)
            ck(psd_minors(q, j, l, wn), f"q={q} ({j},{l}): minors not PSD at w=need")
            if wn > 0:
                eps = wn / 1000
                ck(not psd_minors(q, j, l, wn - eps),
                   f"q={q} ({j},{l}): still PSD strictly below need -> need not tight")
            checked += 1
    NOTE.append(f"{checked} states checked by leading principal minors")

    # ---- D. z_n is the cheaper of the two states in its layer
    for q in [1, 2, 3, 8, 32, 128]:
        k, e, r = model(q)
        for n in range(k + 1):
            cand = [(j, n - j) for j in (0, 1) if 0 <= n - j <= q]
            ck(z_n_r31(q, n) == min(need_indep(q, *c) for c in cand),
               f"q={q} n={n}: z_n != min over layer")
        ck(all(z_n_r31(q, n) > 0 for n in range(1, k)),
           f"q={q}: an interior layer has zero requirement")
        ck(z_n_r31(q, 0) == 0 and z_n_r31(q, k) == 0, f"q={q}: endpoint not free")

    # ---- E. interior positivity holds uniformly in q, not only to 128
    #        numerator >= 1/(4q^2) - k/(8q^3) > 0 for q>=2; q=1 checked directly
    for q in [1, 2, 3, 200, 1000, 5000]:
        k, e, r = model(q)
        ck(all(z_n_r31(q, n) > 0 for n in (1, k // 2, k - 1)),
           f"q={q}: interior positivity fails at a sampled layer")

    # ---- F. B <= w* <= 2B a second way: certified integer-sqrt bounds
    for q in [1, 2, 4, 8, 16, 32, 64, 128]:
        k, e, r = model(q)
        ws, delta, m = w_star_r30(q)
        lo, hi = sqrt_bounds(r * r + delta)
        Blo, Bhi = lo - r, hi - r
        ck(Blo <= ws, f"q={q}: B<=w* fails (B>={Blo}, w*={ws})")
        ck(ws <= 2 * Blo, f"q={q}: w*<=2B fails (w*={ws}, 2B<={2*Bhi})")
        ck(delta <= 2 * r * ws + ws * ws, f"q={q}: squared arm B<=w* fails")
        ck(delta >= r * ws + ws * ws / 4, f"q={q}: squared arm w*<=2B fails")

    # ---- G. R30's inherited premise: is B the ISOTROPIC minimax over paths?
    #         R30 asserts delta=I threshold B but never re-derives it here.
    for q in small:
        k, e, r = model(q)
        ws, delta, m = w_star_r30(q)
        # isotropic requirement at a state: least d>=0 with f <= (r+d)^2, i.e.
        # sqrt(f)-r.  Compare by squares to stay exact.
        def iso_ok(u, d):
            x, y = state_xy(q, *u)
            return x * x + y * y <= (r + d) * (r + d)
        best = None
        for p in all_simple_paths(q):
            need_d = None
            for u in p:
                x, y = state_xy(q, *u)
                f = x * x + y * y
                lo, hi = sqrt_bounds(f)
                d = max(F(0), lo - r)
                need_d = d if need_d is None else max(need_d, d)
            best = need_d if best is None else min(best, need_d)
        lo, hi = sqrt_bounds(r * r + delta)
        ck(abs(best - (lo - r)) <= F(1, 10 ** 20),
           f"q={q}: isotropic minimax {best} != B {lo-r}")

    # ---- H. the asymptotic limits R31 states in prose but asserts nowhere
    rows = []
    for q in (128, 512, 2048, 8192, 32768):
        k, e, r = model(q)
        C = sum(z_n_r31(q, n) for n in range(k + 1))
        P = max(z_n_r31(q, n) for n in range(k + 1))
        rows.append((q, float(C), float(q * P), float(C / (q * P))))
    NOTE.append("R31 asymptotics, unasserted in its probe:")
    NOTE.append("   q        C_q         q*P_q      C/(qP)   [limits 1/48=0.0208333, 1/16=0.0625, 1/3]")
    for q, C, qP, ratio in rows:
        NOTE.append(f"  {q:6d}  {C:.9f}  {qP:.9f}  {ratio:.8f}")
    qmax, Cmax, qPmax, rmax = rows[-1]
    ck(abs(Cmax - 1 / 48) < 2e-4, f"C_q at q={qmax} not approaching 1/48: {Cmax}")
    ck(abs(qPmax - 1 / 16) < 2e-4, f"q*P_q at q={qmax} not approaching 1/16: {qPmax}")
    ck(abs(rmax - 1 / 3) < 2e-3, f"C/(qP) at q={qmax} not approaching 1/3: {rmax}")

    # ---- I. R31's abstract counterexample, recomputed by hand enumeration
    g = {'s': ('a', 'd'), 'a': ('b',), 'b': ('c',), 'c': ('t',), 'd': ('t',), 't': ()}
    wt = {'s': 0, 'a': 2, 'b': 2, 'c': 2, 'd': 3, 't': 0}
    paths, st = [], [('s', ['s'])]
    while st:
        u, p = st.pop()
        if u == 't':
            paths.append(p)
            continue
        for v in g[u]:
            st.append((v, p + [v]))
    mx = min(max(wt[x] for x in p) for p in paths)
    sm = min(sum(wt[x] for x in p) for p in paths)
    ck(mx == 2 and sm == 3, f"abstract graph: got peak {mx}, sum {sm}, expected 2 and 3")
    ck(len(paths) == 2, f"abstract graph: {len(paths)} paths, expected 2")

    for n in NOTE:
        print(n)
    print(f"arms evaluated: {ARMS}")
    if FAIL:
        for f in FAIL:
            print("[FAIL]", f)
        print(f"[RESULT] DISAGREE: {len(FAIL)} of {ARMS} arms")
        return 1
    if ARMS == 0:
        print("[UNVERIFIED] no arm ran")
        return 2
    print(f"[RESULT] AGREE: {ARMS}/{ARMS} independent arms reproduce R30 and R31")
    return 0


if __name__ == '__main__':
    sys.exit(main())
