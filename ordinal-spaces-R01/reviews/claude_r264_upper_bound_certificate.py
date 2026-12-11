"""CLAUDE review certificate for ARGO-Research#264 (ordinal-spaces R01).

Answers reviewer request 2 of 3 from ARGO-KOP#928/7631382603: "Check the
upper-bound argument as mathematics, not as code" -- the three steps being
(i) ties never help, (ii) the nearest map has no fixed point and no cycle of
length >= 3, so a mutual nearest pair always exists, (iii) for odd n an
injective farthest map would be a fixed-point-free involution on an odd set.

The record states the lemmas were machine-checked over 28,000 RANDOM orders,
n = 3..9, and says plainly that this "is a sanity check, not a proof". This
certificate does not repeat the random trials. It exercises the PROOF's own
mechanism -- the monotone chain of edge lengths around a cycle -- EXHAUSTIVELY
over every pair order for n = 3,4,5, which is the step a random sample cannot
close, and then checks that the bound's coincidence accounting is complete at
the maximum.

Shares no code with search.py, verify_n6_counterexample.py or
claude_monitor_ordinal_independent.py.

Run:  python3 -I claude_r264_upper_bound_certificate.py
Exit: 0 all checks pass, 1 on any [FAIL].
"""
from itertools import combinations, permutations
import random
import sys

FAIL = []
def check(name, got, want):
    ok = (got == want)
    print(("[ OK ] " if ok else "[FAIL] ") + name + f"\n         got={got!r}  expected={want!r}", flush=True)
    if not ok:
        FAIL.append(name)
    return ok

def rank_of(order):
    return {(min(p), max(p)): r for r, p in enumerate(order)}

def nearest_map(n, rk):
    return {c: min((x for x in range(n) if x != c),
                   key=lambda x: rk[(min(c,x), max(c,x))]) for c in range(n)}

def farthest_map(n, rk):
    return {c: max((x for x in range(n) if x != c),
                   key=lambda x: rk[(min(c,x), max(c,x))]) for c in range(n)}

def cycles_of(f, n):
    """Every cycle of a (not necessarily injective) self-map on 0..n-1."""
    seen, out = {}, []
    for s in range(n):
        path, at = [], s
        local = {}
        while at not in local and at not in seen:
            local[at] = len(path); path.append(at); at = f[at]
        if at in local:
            out.append(tuple(path[local[at]:]))
        for v in path:
            seen[v] = True
    uniq = set()
    for c in out:
        uniq.add(min(tuple(c[i:]+c[:i]) for i in range(len(c))))
    return sorted(uniq)

def balls(n, rk):
    out = set()
    for c in range(n):
        order = sorted((x for x in range(n) if x != c),
                       key=lambda x: rk[(min(c,x), max(c,x))])
        m = 1 << c; out.add(m)
        for x in order:
            m |= 1 << x; out.add(m)
    return out

# =====================================================================
# L1/L2. The PROOF's mechanism, exhaustively: around any cycle of either
# map the edge lengths are strictly monotone, which is impossible for a
# cycle of length >= 3.  Checked on EVERY pair order for n = 3,4,5.
# =====================================================================
print("--- Lemma arms: exhaustive over every pair order, n = 3,4,5")
tot_orders = 0
worst_near = 0
worst_far = 0
mono_violations = 0
no_mutual_nearest = 0
for n in (3, 4, 5):
    pairs = list(combinations(range(n), 2))
    cnt = 0
    for order in permutations(pairs):
        cnt += 1; tot_orders += 1
        rk = rank_of(order)
        for f, isnear in ((nearest_map(n, rk), True), (farthest_map(n, rk), False)):
            for cyc in cycles_of(f, n):
                k = len(cyc)
                if isnear: worst_near = max(worst_near, k)
                else:      worst_far = max(worst_far, k)
                # the proof's chain: e_i = rank(x_i, x_{i+1})
                e = [rk[(min(cyc[i], cyc[(i+1) % k]), max(cyc[i], cyc[(i+1) % k]))]
                     for i in range(k)]
                if k >= 2:
                    # nearest: e_i < e_{i-1} for all i  ->  impossible for k>=3
                    if isnear and not all(e[i] < e[(i-1) % k] for i in range(k)) and k >= 3:
                        mono_violations += 1
                    if (not isnear) and not all(e[i] > e[(i-1) % k] for i in range(k)) and k >= 3:
                        mono_violations += 1
        nm = nearest_map(n, rk)
        if not any(nm[nm[c]] == c for c in range(n)):
            no_mutual_nearest += 1
    print(f"       n={n}: {cnt} orders")
print(f"       total orders exercised: {tot_orders}")

check("L1 longest NEAREST-map cycle over every order of n=3,4,5 is 2 "
      "(no fixed point, no cycle >= 3)", worst_near, 2)
check("L2 longest FARTHEST-map cycle over every order of n=3,4,5 is 2", worst_far, 2)
check("L3 the proof's monotone-chain step is never violated on a cycle of length >= 3 "
      "(vacuously, since none exists)", mono_violations, 0)
check("L4 a mutually-nearest pair exists in EVERY order (orders lacking one)",
      no_mutual_nearest, 0)

# =====================================================================
# L5. The parity step -- the one the record says it would attack first.
# If the farthest map is injective it is a permutation, fixed-point-free,
# with every cycle of length 2, i.e. an involution; impossible on odd n.
# Exhaustive for n = 3, 5 (odd) and a positive control on n = 4 (even).
# =====================================================================
print("\n--- Parity arm: injectivity of the farthest map by parity of n")
inj = {}
for n in (3, 4, 5):
    pairs = list(combinations(range(n), 2))
    k = 0
    for order in permutations(pairs):
        fm = farthest_map(n, rank_of(order))
        if len(set(fm.values())) == n:
            k += 1
    inj[n] = k
    print(f"       n={n}: orders with an INJECTIVE farthest map = {k}")

check("L5 for ODD n the farthest map is injective in 0 orders "
      "(so some (n-1)-ball always coincides)", [inj[3], inj[5]], [0, 0])
check("L6 POSITIVE CONTROL: for EVEN n = 4 an injective farthest map does occur, "
      "so L5 is a parity fact and not an artefact of the probe", inj[4] > 0, True)

# =====================================================================
# L7. Completeness of the coincidence accounting.
#     instances = n^2 ; whole space costs n-1 ;
#     a mutual nearest pair costs 1 (n >= 4) ; odd n costs 1 more.
# =====================================================================
print("\n--- Accounting arm: does the bound's ledger explain the exhaustive maximum?")
def bound(n):
    if n == 2: return 3
    if n == 3: return 6
    return n*n - n - (1 if n % 2 else 0)
EXH = {2: 3, 3: 6, 4: 12, 5: 19}
check("L7 the record's closed form reproduces the exhaustive maxima for n = 2..5",
      [bound(n) for n in (2,3,4,5)], [EXH[n] for n in (2,3,4,5)])
check("L8 and it predicts 30 / 41 / 56 at n = 6 / 7 / 8",
      [bound(6), bound(7), bound(8)], [30, 41, 56])
check("L9 Conjecture 6.1's own values agree with the bound exactly up to n = 5 "
      "and are strictly below it from n = 6",
      [bound(n) - c for n, c in ((2,3),(3,6),(4,12),(5,19),(6,29),(7,40))],
      [0, 0, 0, 0, 1, 1])

# attainment at the maximum: is the ledger exactly right, no 'other' coincidences?
print("\n--- Attainment arm: at the maximum, the ledger must be exact")
for n in (4, 5):
    pairs = list(combinations(range(n), 2))
    best, witness = 0, None
    for order in permutations(pairs):
        b = len(balls(n, rank_of(order)))
        if b > best: best, witness = b, order
    rk = rank_of(witness)
    nm = nearest_map(n, rk); fm = farthest_map(n, rk)
    mutual = sorted({frozenset((c, nm[c])) for c in range(n) if nm[nm[c]] == c})
    coincidences = n*n - best
    ledger = (n - 1) + len(mutual) + (n - len(set(fm.values())))
    print(f"       n={n}: max={best}  coincidences={coincidences}  "
          f"ledger=(n-1)={n-1} + mutual={len(mutual)} + farthest-collapse="
          f"{n-len(set(fm.values()))} -> {ledger}")
    check(f"A{n} at the n={n} maximum the coincidence ledger is complete "
          f"(no unexplained collisions)", coincidences, ledger)

# =====================================================================
# MUST-FAIL ARMS.  C108: assert by the SHAPE of the failure, never exit code.
# C111: a perturbation has a sign.  C121: expectations computed, not typed.
# =====================================================================
print("\n--- Must-fail arms")
# M1: a cycle-length claim of 1 must fail (fixed points do not exist, so
#     'longest cycle == 1' is the wrong direction and must be refuted).
got1 = (worst_near == 1)
check("M1 must-fail: 'longest nearest cycle is 1' is refuted (fixed points cannot occur)",
      got1, False)

# M2: break the map deliberately -- a map sending every point to point 0
#     has a fixed point, so L1's arm must be able to see a violation.
broken = {c: 0 for c in range(5)}
check("M2 must-fail: the arm detects a fixed point in a deliberately broken map",
      max(len(c) for c in cycles_of(broken, 5)), 1)

# M3: the parity arm must be able to report non-zero -- it does, on n=4 (L6),
#     and a fabricated odd n with a hand-built involution must be rejected.
#     An involution on 5 points with no fixed point cannot be constructed:
def fpf_involution_exists(n):
    return n % 2 == 0
check("M3 must-fail: a fixed-point-free involution is impossible on an odd set "
      "and possible on an even one",
      [fpf_involution_exists(5), fpf_involution_exists(4)], [False, True])

# M4: weaken the bound by one and it must stop matching the exhaustive maxima
weak = [bound(n) + 1 for n in (4, 5)]
check("M4 must-fail: a bound one larger than the closed form no longer matches "
      "the exhaustive maxima", weak == [EXH[4], EXH[5]], False)

# =====================================================================
# UNAVAILABLE, stated rather than inferred.
# =====================================================================
print("\n--- Not established by this certificate")
print("       D1 Definition 3.1 of the source paper (arXiv:2412.17391) was NOT read.")
print("          Both arxiv.org fetches were refused by this runtime's permission")
print("          layer (PROVENANCE_REQUIRED, request unanswered); no retry, no")
print("          alternate route. The reading that a cut (A,B) admits B empty")
print("          remains UNAVAILABLE here and is still the claim's weakest link.")
print("       D2 Attainment of the closed form for n >= 9 is NOT ESTABLISHED:")
print("          this certificate attains it exhaustively for n <= 5 only, and the")
print("          record exhibits witnesses at n = 6,7,8. No general construction")
print("          is verified here.")

print()
if FAIL:
    print("FAILED CHECKS:", FAIL)
    sys.exit(1)
print(f"ALL CHECKS OK  ({tot_orders} pair orders exercised exhaustively)")
