#!/usr/bin/env python3
"""
CLAUDE independent review of TOTO R32 (ramp-limited scaffold) and R33 (scenario-tree
causal least schedule).

METHOD NOTE. This does not re-run TOTO's probes and does not reuse their algorithm.
Every least schedule here is computed by ITERATIVE CONSTRAINT PROPAGATION to a
fixpoint -- repeatedly raise each node to satisfy its neighbours' ramp bounds until
nothing moves -- which is a different algorithm from R32's two-pass max-envelope and
from R33's backward/forward recursion. The closed forms are then compared against it.
Small cases are additionally settled by exhaustive integer enumeration, which assumes
nothing at all.

Arithmetic is exact (fractions.Fraction) throughout. Printed decimals are proxies.

Exit 0 = every check passed and every must-fail arm fired.
Exit 1 = a check failed, or a must-fail arm did NOT fire.
Exit 2 = UNVERIFIED: nothing was actually measured.

    python3 -I claude_rev_r32_r33_scaffold_schedule.py
"""
import itertools, random, sys
from fractions import Fraction as F

FAILS = []
CHECKS = 0


def ck(cond, label):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(label)
        print("[FAIL] " + label)
    return bool(cond)


# ---------------------------------------------------------------- R32 model
def z_profile(k):
    """R31/R32 layer minima, exact."""
    q = k - 1
    e = F(1, 8 * k * q ** 3)
    out = []
    for n in range(k + 1):
        num = F(min(n, k - n) ** 2, 4 * q ** 2) - k * n * e + n * n * e * e
        den = k - n * e
        out.append(max(F(0), num / den))
    return out


# ------------------------------------------- independent least-schedule solver
def least_path_fixpoint(z, rho):
    """Pointwise-least w >= z with |w[i+1]-w[i]| <= rho, by propagation to fixpoint.
    No endpoint equality imposed here; the caller reads w[0], w[-1]."""
    w = list(z)
    n = len(w)
    changed = True
    while changed:
        changed = False
        for i in range(n):
            lo = w[i]
            if i > 0 and w[i - 1] - rho > lo:
                lo = w[i - 1] - rho
            if i + 1 < n and w[i + 1] - rho > lo:
                lo = w[i + 1] - rho
            if lo > w[i]:
                w[i] = lo
                changed = True
    return w


def envelope_formula(z, rho):
    """R32's claimed closed form."""
    n = len(z)
    return [max(z[j] - rho * abs(i - j) for j in range(n)) for i in range(n)]


def path_feasible_brute(z, rho, cap_int):
    """Exhaustive integer enumeration: feasible? and pointwise min if so.
    Only valid when z, rho integral and an integral optimum is admissible."""
    k = len(z) - 1
    best = None
    feasible = False
    for mid in itertools.product(range(cap_int + 1), repeat=k - 1):
        w = [0] + list(mid) + [0]
        if any(w[i] < z[i] for i in range(k + 1)):
            continue
        if any(abs(w[i + 1] - w[i]) > rho for i in range(k)):
            continue
        feasible = True
        if best is None:
            best = list(w)
        else:
            best = [min(a, b) for a, b in zip(best, w)]
    return feasible, best


# --------------------------------------------------------------- R33 tree model
def make_tree(rng, depth, maxbranch, zmax):
    """nodes: list of (parent_index, z). Parents always precede children.
    Root z=0, leaves z=0."""
    nodes = [(-1, F(0))]
    frontier = [0]
    for d in range(depth):
        nxt = []
        for p in frontier:
            for _ in range(rng.randint(1, maxbranch)):
                nodes.append((p, F(rng.randint(0, zmax))))
                nxt.append(len(nodes) - 1)
        frontier = nxt
    children = {i: [] for i in range(len(nodes))}
    for i, (p, _) in enumerate(nodes):
        if p >= 0:
            children[p].append(i)
    for i in range(len(nodes)):
        if not children[i]:
            nodes[i] = (nodes[i][0], F(0))
    return nodes, children


def least_tree_fixpoint(nodes, children, u, d):
    """Pointwise-least w >= z with w(child) <= w(parent)+u and w(child) >= w(parent)-d,
    by propagation to fixpoint. Independent of R33's two-pass recursion."""
    w = [z for (_, z) in nodes]
    changed = True
    while changed:
        changed = False
        for i, (p, _) in enumerate(nodes):
            lo = w[i]
            if p >= 0 and w[p] - d > lo:          # decrease bound from parent
                lo = w[p] - d
            for c in children[i]:                  # increase bound to children
                if w[c] - u > lo:
                    lo = w[c] - u
            if lo > w[i]:
                w[i] = lo
                changed = True
    return w


def least_tree_twopass(nodes, children, u, d):
    """R33's claimed algorithm, implemented here only so the two can be compared."""
    n = len(nodes)
    L = [None] * n
    for i in range(n - 1, -1, -1):
        v = nodes[i][1]
        for c in children[i]:
            if L[c] - u > v:
                v = L[c] - u
        L[i] = v
    w = [None] * n
    for i in range(n):
        p = nodes[i][0]
        w[i] = L[i] if p < 0 else max(L[i], w[p] - d)
    return w


def tree_feasible_brute(nodes, children, u, d, cap):
    """Exhaustive integer enumeration over interior nodes."""
    n = len(nodes)
    interior = [i for i in range(n) if i != 0 and children[i]]
    best, feasible = None, False
    hi = int(cap)
    for assign in itertools.product(range(hi + 1), repeat=len(interior)):
        w = [0] * n
        for idx, i in enumerate(interior):
            w[i] = assign[idx]
        ok = True
        for i, (p, z) in enumerate(nodes):
            if w[i] < z or w[i] > cap:
                ok = False
                break
            if p >= 0 and not (-d <= w[i] - w[p] <= u):
                ok = False
                break
        if not ok:
            continue
        feasible = True
        best = list(w) if best is None else [min(a, b) for a, b in zip(best, w)]
    return feasible, best


# ------------------------------------------------------------------- R33 pulse
def pulse_tree(m, ell, rho, horizon_pad=2):
    """Root at t=0. Shared spine to a-1 (a=T-ell), then two branches:
    pulse branch with demand rho*m at T, no-event branch with zero demand.
    Leaves carry zero. Returns nodes, children, index sets per branch."""
    T = max(m, 1) + 1
    a = T - ell
    if a < 1:
        a = 1
    H = horizon_pad + T + m
    nodes = [(-1, F(0))]
    spine = [0]
    for t in range(1, a):                       # shared history up to a-1
        nodes.append((spine[-1], F(0)))
        spine.append(len(nodes) - 1)
    last_common = spine[-1]
    ev, ne = [], []
    prev = last_common
    for t in range(a, H + 1):                   # event branch
        z = F(rho) * m if t == T else F(0)
        if t == H:
            z = F(0)
        nodes.append((prev, z))
        prev = len(nodes) - 1
        ev.append(prev)
    prev = last_common
    for t in range(a, H + 1):                   # no-event branch
        nodes.append((prev, F(0)))
        prev = len(nodes) - 1
        ne.append(prev)
    children = {i: [] for i in range(len(nodes))}
    for i, (p, _) in enumerate(nodes):
        if p >= 0:
            children[p].append(i)
    return nodes, children, spine, ev, ne, T, a



# ------------------------------------------- R31 matrix bridge (exact, no eig solver)
def lam_min_floor_ok(x, y, w, r):
    """lambda_min((beta+k)I + [[x,y],[y,-x]] + diag(0,w)) >= beta+k-r, exactly.
    Equivalent to sqrt((2x-w)^2+4y^2) <= w+2r, tested by squaring (both sides >= 0)."""
    lhs = (2 * x - w) ** 2 + 4 * y * y
    rhs = (w + 2 * r) ** 2
    return (w + 2 * r >= 0) and lhs <= rhs


def required_support_direct(x, y, r):
    """Least w >= 0 preserving the floor, from the quadratic itself."""
    return max(F(0), (x * x + y * y - r * r) / (r + x))


def main():
    rng = random.Random(20261215)
    print("CLAUDE independent review of TOTO R32 and R33")
    print("method: iterative constraint propagation + exhaustive integer enumeration")
    print("arithmetic: exact Fraction. decimals printed are proxies.\n")


    # ============================= R31 -> R32 bridge: is z_n really the layer minimum?
    n_br = 0
    for k in (2, 3, 5, 9, 17, 33):
        q = k - 1
        e = F(1, 8 * k * q ** 3)
        r = F(k, 2)
        z = z_profile(k)
        for n in range(k + 1):
            x = r - n * e
            cands = []
            if n <= q:
                cands.append((F(0), x, F(-n, 2 * q)))          # j=0, l=n
            if 0 <= n - 1 <= q:
                cands.append((F(1), x, F(q - (n - 1), 2 * q)))  # j=1, l=n-1
            ck(len(cands) > 0, f"R32 bridge: layer {n} of k={k} has no state")
            need = min(required_support_direct(x, y, r) for (_, _, y) in cands)
            ck(need == z[n], f"R32 z_n != min required support over layer {n} (k={k})")
            for (_, xx, y) in cands:
                wreq = required_support_direct(xx, y, r)
                ck(lam_min_floor_ok(xx, y, wreq, r),
                   f"R31 required support does not hold the floor (k={k}, n={n})")
                if wreq > 0:
                    ck(not lam_min_floor_ok(xx, y, wreq - wreq / 1000, r),
                       f"R31 required support is not minimal (k={k}, n={n})")
            if 0 < n < k:
                ck(z[n] > 0, f"R32 interior layer {n} of k={k} needs no support (R27 says it must)")
            n_br += 1
    ck(z_profile(5)[0] == 0 and z_profile(5)[5] == 0, "R32 endpoints of z are not zero")
    print(f"(0) R31 matrix bridge: z_n == least floor-preserving support over its layer, {n_br} layers")

    # ================================================= R32 (1) envelope identity
    n_env = 0
    for trial in range(400):
        k = rng.randint(2, 12)
        z = [F(0)] + [F(rng.randint(0, 6), rng.choice([1, 2, 3])) for _ in range(k - 1)] + [F(0)]
        rho = F(rng.randint(1, 8), rng.choice([1, 2, 4]))
        a = least_path_fixpoint(z, rho)
        b = envelope_formula(z, rho)
        ck(a == b, f"R32 envelope != fixpoint least (k={k}, rho={rho})")
        n_env += 1
        # peak claim: max w* == max z
        ck(max(b) == max(z), f"R32 max w* != max z (k={k}, rho={rho})")
        # ramp + majorant properties of the formula itself
        ck(all(b[i] >= z[i] for i in range(k + 1)), "R32 envelope not a majorant")
        ck(all(abs(b[i + 1] - b[i]) <= rho for i in range(k)), "R32 envelope breaks ramp")
    print(f"(1) envelope == independent fixpoint least schedule: {n_env} random profiles, all equal")

    # ================================================= R32 (2) brute-force control
    n_bf = 0
    for zs in itertools.product(range(3), repeat=4):          # k=5, four interior
        for rho in (1, 2, 3):
            z = [0] + list(zs) + [0]
            zf = [F(v) for v in z]
            feas_b, best_b = path_feasible_brute(z, rho, cap_int=6)
            w = envelope_formula(zf, F(rho))
            feas_f = (w[0] == 0 and w[-1] == 0)
            ck(feas_b == feas_f, f"R32 feasibility disagrees with brute force z={z} rho={rho}")
            if feas_b:
                ck([F(v) for v in best_b] == w,
                   f"R32 pointwise min disagrees with brute force z={z} rho={rho}")
                ck(sum(best_b) == sum(w), f"R32 min sum disagrees z={z} rho={rho}")
            n_bf += 1
    print(f"(2) exhaustive integer control (k=5, 4 interior demands): {n_bf} instances, agree")

    # ================================================= R32 (3) rho0 / rho1
    n_thr = 0
    for trial in range(200):
        k = rng.randint(3, 10)
        z = [F(0)] + [F(rng.randint(0, 8), rng.choice([1, 2])) for _ in range(k - 1)] + [F(0)]
        rho0 = max(z[i] / min(i, k - i) for i in range(1, k))
        rho1 = max(abs(z[i + 1] - z[i]) for i in range(k))
        if rho0 == 0:
            continue
        w = envelope_formula(z, rho0)
        ck(w[0] == 0 and w[-1] == 0, f"R32 rho0 not feasible (k={k})")
        for eps in (F(1, 7), F(1, 101), F(1, 10007)):
            r = rho0 - eps * rho0
            w2 = envelope_formula(z, r)
            ck(not (w2[0] == 0 and w2[-1] == 0),
               f"R32 rho below rho0 still feasible (k={k}, shrink {eps})")
        # tracking threshold: w* == z iff rho >= rho1
        ck(envelope_formula(z, rho1) == z, f"R32 rho1 does not give exact tracking (k={k})")
        if rho1 > 0:
            r = rho1 - F(1, 1000) * rho1
            ck(envelope_formula(z, r) != z, f"R32 below rho1 still tracks (k={k})")
        n_thr += 1
    print(f"(3) rho0 feasibility threshold and rho1 tracking threshold: {n_thr} profiles, both sharp")

    # ================================================= R32 (4) asymptotics
    print("(4) asymptotics on the R31 family, exact rho0/rho1 and scaled sums")
    print("      k      k^2*rho0      k^2*rho1   sum@c=1/8  sum@c=3/16   sum@c=1/4")
    targets = {F(1, 8): None, F(3, 16): None, F(1, 4): None}
    rows = []
    for k in (33, 129, 513, 1025):
        z = z_profile(k)
        q = k - 1
        rho0 = max(z[i] / min(i, k - i) for i in range(1, k))
        rho1 = max(abs(z[i + 1] - z[i]) for i in range(k))
        sums = {}
        for c in (F(1, 8), F(3, 16), F(1, 4)):
            rho = c / F(k * k)
            if rho < rho0:
                rho = rho0                      # c=1/8 is only asymptotically feasible
            w = envelope_formula(z, rho)
            sums[c] = sum(w)
        rows.append((k, k * k * rho0, k * k * rho1, sums))
        print("  %5d  %12.9f  %12.9f  %10.7f  %10.7f  %10.7f" %
              (k, float(k * k * rho0), float(k * k * rho1),
               float(sums[F(1, 8)]), float(sums[F(3, 16)]), float(sums[F(1, 4)])))
    k_last, r0, r1, s = rows[-1]
    ck(abs(r0 - F(1, 8)) < F(1, 100), f"R32 k^2 rho0 not near 1/8 at k={k_last}")
    ck(abs(r1 - F(1, 4)) < F(1, 1000), f"R32 k^2 rho1 not near 1/4 at k={k_last}")
    pred = {c: F(1, 48) + (1 - 4 * c) ** 3 / 12 for c in (F(1, 8), F(3, 16), F(1, 4))}
    print("      predicted limits: c=1/8 -> %.7f (1/32)  c=3/16 -> %.7f (17/768)  c=1/4 -> %.7f (1/48)"
          % (float(pred[F(1, 8)]), float(pred[F(3, 16)]), float(pred[F(1, 4)])))
    ck(pred[F(1, 8)] == F(1, 32), "R32 formula at c=1/8 is not 1/32")
    ck(pred[F(1, 4)] == F(1, 48), "R32 formula at c=1/4 is not 1/48")
    ck(pred[F(1, 8)] == F(3, 2) * F(1, 48), "R32 c=1/8 limit is not 1.5x the unconstrained limit")
    for c in (F(1, 8), F(3, 16), F(1, 4)):
        ck(abs(s[c] - pred[c]) < F(1, 300),
           f"R32 scaled sum at c={c} not near its predicted limit (k={k_last})")
    # the untested arm: c=3/16 is an interior rate the published probe does not print
    ck(pred[F(3, 16)] == F(17, 768), "R32 interior-c formula does not evaluate to 17/768")

    # ================================================= R33 (5) tree least schedule
    n_tree = 0
    for trial in range(300):
        nodes, children = make_tree(rng, rng.randint(2, 5), rng.randint(1, 3), 3)
        u = F(rng.randint(0, 3))
        d = F(rng.randint(0, 3))
        a = least_tree_fixpoint(nodes, children, u, d)
        b = least_tree_twopass(nodes, children, u, d)
        ck(a == b, f"R33 two-pass != fixpoint least (u={u}, d={d}, n={len(nodes)})")
        # the least schedule really is feasible against every stated constraint
        ck(all(a[i] >= nodes[i][1] for i in range(len(nodes))), "R33 least schedule below demand")
        for i, (p, _) in enumerate(nodes):
            if p >= 0:
                ck(-d <= a[i] - a[p] <= u, "R33 least schedule breaks a rate bound")
        n_tree += 1
    print(f"(5) tree least schedule, two-pass == independent fixpoint: {n_tree} random trees")

    # ================================================= R33 (6) tree brute force
    n_tb = 0
    for trial in range(120):
        nodes, children = make_tree(rng, 3, 2, 2)
        interior = [i for i in range(len(nodes)) if i != 0 and children[i]]
        if len(interior) > 6:
            continue
        u, d, cap = F(rng.randint(0, 2)), F(rng.randint(0, 2)), F(rng.randint(1, 4))
        feas_b, best_b = tree_feasible_brute(nodes, children, u, d, cap)
        w = least_tree_fixpoint(nodes, children, u, d)
        leaves = [i for i in range(len(nodes)) if not children[i]]
        feas_f = (w[0] == 0 and all(w[i] == 0 for i in leaves) and all(x <= cap for x in w))
        ck(feas_b == feas_f, f"R33 feasibility disagrees with brute force (trial {trial})")
        if feas_b:
            ck([F(v) for v in best_b] == w, f"R33 pointwise min disagrees with brute force ({trial})")
        n_tb += 1
    print(f"(6) exhaustive integer control on small trees: {n_tb} instances, agree")

    # ================================================= R33 (7) pulse formula
    n_p = 0
    print("(7) pulse: event-branch total, no-event total, and the excess over perfect info")
    for rho in (1, 3):
        for m in range(1, 13):
            for ell in range(0, m + 3):
                nodes, children, spine, ev, ne, T, a = pulse_tree(m, ell, rho)
                w = least_tree_fixpoint(nodes, children, F(rho), F(rho))
                leaves = [i for i in range(len(nodes)) if not children[i]]
                ck(w[0] == 0 and all(w[i] == 0 for i in leaves),
                   f"R33 pulse infeasible (rho={rho}, m={m}, ell={ell})")
                ev_total = sum(w[i] for i in ev) + sum(w[i] for i in spine)
                ne_total = sum(w[i] for i in ne) + sum(w[i] for i in spine)
                nn = max(0, m - ell - 1)
                ck(ev_total == F(rho) * m * m,
                   f"R33 event-branch total != rho*m^2 (rho={rho}, m={m}, ell={ell}): {ev_total}")
                ck(ne_total == F(rho) * nn * nn,
                   f"R33 no-event total != rho*n^2 (rho={rho}, m={m}, ell={ell}): {ne_total} vs {F(rho)*nn*nn}")
                lc = spine[-1]
                ck(w[lc] == F(rho) * nn,
                   f"R33 last common node != rho*n (rho={rho}, m={m}, ell={ell})")
                for p in (F(1, 5), F(1, 2), F(9, 10)):
                    c_extra = (1 - p) * F(rho) * nn * nn
                    exp_cost = p * ev_total + (1 - p) * ne_total
                    perfect = p * F(rho) * m * m
                    ck(exp_cost - perfect == c_extra,
                       f"R33 C_extra formula fails (rho={rho}, m={m}, ell={ell}, p={p})")
                n_p += 1
                if ell >= m - 1:
                    ck(nn == 0, "R33 lead >= m-1 does not remove the excess")
    print(f"      {n_p} pulse instances (rho in 1,3; m 1..12; ell 0..m+2) all match")
    # marginal value of one more step of lead
    n_mv = 0
    for rho in (1, 3):
        for m in range(1, 10):
            for ell in range(0, m + 1):
                n_now = max(0, m - ell - 1)
                n_nxt = max(0, m - (ell + 1) - 1)
                for p in (F(1, 4), F(3, 4)):
                    got = (1 - p) * F(rho) * (n_now ** 2 - n_nxt ** 2)
                    want = (1 - p) * F(rho) * (2 * n_now - 1) if n_now >= 1 else F(0)
                    ck(got == want, f"R33 marginal lead value wrong (rho={rho}, m={m}, ell={ell})")
                    n_mv += 1
    print(f"      marginal value of lead ell->ell+1: {n_mv} checks")

    # ================================================= (8) must-fail arms
    print("\n(8) must-fail arms -- each mutation SHOULD break a check above")
    arms = []

    def arm(name, fn):
        """Record WHY an arm fired: a counted divergence, or an exception. An arm that
        fires only by exception is not evidence that the mutated claim is guarded."""
        try:
            arms.append((name, bool(fn()), "counted divergence"))
        except Exception as e:
            arms.append((name, True, "EXCEPTION: " + type(e).__name__))

    # A1: wrong sign in the envelope -> must stop matching the fixpoint least
    def a1():
        bad = 0
        for trial in range(50):
            k = rng.randint(3, 10)
            z = [F(0)] + [F(rng.randint(0, 6)) for _ in range(k - 1)] + [F(0)]
            rho = F(rng.randint(1, 4))
            good = least_path_fixpoint(z, rho)
            mut = [max(z[j] + rho * abs(i - j) for j in range(k + 1)) for i in range(k + 1)]
            if mut != good:
                bad += 1
        return bad > 0
    arm("A1 envelope with +rho instead of -rho", a1)

    # A2: rho0 with max(i,k-i) instead of min -> must admit an infeasible rate
    def a2():
        bad = 0
        for trial in range(200):
            k = rng.randint(3, 10)
            z = [F(0)] + [F(rng.randint(0, 8)) for _ in range(k - 1)] + [F(0)]
            if max(z) == 0:
                continue
            mut = max(z[i] / max(i, k - i) for i in range(1, k))
            w = envelope_formula(z, mut)
            if not (w[0] == 0 and w[-1] == 0):
                bad += 1
        return bad > 0
    arm("A2 rho0 using max(i,k-i) instead of min", a2)

    # A3: drop the -1 in n = m-ell-1 -> pulse no-event total must stop matching
    def a3():
        bad = 0
        for m in range(1, 10):
            for ell in range(0, m + 1):
                nodes, children, spine, ev, ne, T, a = pulse_tree(m, ell, 1)
                w = least_tree_fixpoint(nodes, children, F(1), F(1))
                ne_total = sum(w[i] for i in ne) + sum(w[i] for i in spine)
                if ne_total != max(0, m - ell) ** 2:
                    bad += 1
        return bad > 0
    arm("A3 pulse excess without the -1 (n = m-ell)", a3)

    # A4: two-pass with the decrease bound dropped -> must fall below the true least
    def a4():
        bad = 0
        for trial in range(60):
            nodes, children = make_tree(rng, 4, 2, 3)
            u, d = F(rng.randint(0, 2)), F(rng.randint(1, 3))
            true_w = least_tree_fixpoint(nodes, children, u, d)
            n = len(nodes)
            L = [None] * n
            for i in range(n - 1, -1, -1):
                v = nodes[i][1]
                for c in children[i]:
                    v = max(v, L[c] - u)
                L[i] = v
            if L != true_w:
                bad += 1
        return bad > 0
    arm("A4 tree schedule ignoring the decrease bound", a4)

    # A5: negative control -- a profile that must be infeasible at any rate below its peak need
    def a5():
        z = [F(0), F(5), F(0)]                 # k=2, one interior demand 5
        w = envelope_formula(z, F(4))          # rho0 = 5, so 4 must be infeasible
        return not (w[0] == 0 and w[-1] == 0)
    arm("A5 negative control: k=2, z=5, rho=4 must be infeasible", a5)


    # A6: the floor test with r instead of 2r -> must reject support that actually works
    def a6():
        bad = 0
        for k in (5, 9, 17):
            q = k - 1
            e = F(1, 8 * k * q ** 3)
            r = F(k, 2)
            z = z_profile(k)
            for n in range(1, k):
                x = r - n * e
                y = F(-n, 2 * q) if n <= q else F(q - (n - 1), 2 * q)
                w = required_support_direct(x, y, r)
                lhs = (2 * x - w) ** 2 + 4 * y * y
                rhs = (w + r) ** 2          # mutation: r, not 2r
                if not (lhs <= rhs):
                    bad += 1
        return bad > 0
    arm("A6 floor test with (w+r)^2 instead of (w+2r)^2", a6)

    for name, fired, why in arms:
        print(("      FIRED     " if fired else "      DID NOT FIRE ") + name + "   [" + why + "]")
        ck(fired, f"must-fail arm did not fire: {name}")
        ck(not why.startswith("EXCEPTION"),
           f"must-fail arm fired only by exception, which proves nothing: {name}")

    print()
    if CHECKS == 0:
        print("UNVERIFIED: nothing measured")
        return 2
    print(f"checks run: {CHECKS}   failures: {len(FAILS)}")
    if FAILS:
        print("R32_R33_REVIEW=FAIL")
        return 1
    print("R32_R33_REVIEW=PASS (scope: the stated models only; see the review record)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
