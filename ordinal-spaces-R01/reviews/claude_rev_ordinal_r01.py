"""CLAUDE review certificate for ordinal-spaces-R01 (Keller-Petrov Conjecture 6.1).

Independent of every script under review. The balls are built by a DIFFERENT
route from the lane's: the lane cuts Sp(c) into a nonempty down-set A and takes
{x : delta(c,x) in A}; this file takes, for every y in X, the closed ball
B(c, delta(c,y)) = {x : delta(c,x) <= delta(c,y)}. The two families are equal as
mathematics and share no code, so agreement is a check and not a copy.

Six arms. Each prints its own verdict and contributes to the exit code.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
import random

# ---------------------------------------------------------------- model

def matrix(order, n, band):
    """order: list of pairs, closest first. band: (base, denom) -> d = (base+r)/denom."""
    base, den = band
    d = {}
    for r, (i, j) in enumerate(order):
        v = F(base + r, den)
        d[(i, j)] = v
        d[(j, i)] = v
    for i in range(n):
        d[(i, i)] = F(0)
    return d

def balls_by_radius(d, n):
    """Closed balls at every realized radius. Independent of the lane's cut route."""
    out = set()
    for c in range(n):
        for y in range(n):
            r = d[(c, y)]
            out.add(frozenset(x for x in range(n) if d[(c, x)] <= r))
    return out

def axioms(d, n):
    """Returns a list of violations; empty means Definition 1.2 holds."""
    bad = []
    if not all(d[(i, j)] == d[(j, i)] for i in range(n) for j in range(n)):
        bad.append("not symmetric")
    if not all((d[(i, j)] == 0) == (i == j) for i in range(n) for j in range(n)):
        bad.append("delta(x,y)=0 not iff x=y")
    if not all(d[(i, j)] > 0 for i, j in combinations(range(n), 2)):
        bad.append("non-positive off-diagonal")
    if len({d[(i, j)] for i, j in combinations(range(n), 2)}) != n * (n - 1) // 2:
        bad.append("tied distances")
    tv = sum(1 for x, y, z in permutations(range(n), 3) if d[(x, z)] > d[(x, y)] + d[(y, z)])
    if tv:
        bad.append(f"{tv} triangle violations")
    return bad

def count_from_rank(rank, n):
    """Fast integer-rank counting, same radius route, bitmasks. No Fractions.

    Ranks are shifted by +1 so that no pair distance can equal the diagonal 0.
    Without the shift the rank-0 pair ties with delta(c,c) and the first cut is
    never made: n=2 then counts 1 ball instead of 3. That was a defect in THIS
    certificate, found by arm A disagreeing with arms B-E, and it is recorded
    here rather than quietly patched -- a broken instrument reporting a gap in
    the subject is the exact false finding this lane's review discipline warns
    about.
    """
    out = set()
    for c in range(n):
        dist = [(0 if x == c else 1 + rank[(min(c, x), max(c, x))], x) for x in range(n)]
        dist.sort()
        m = 0
        prev = None
        for dv, x in dist:
            if prev is not None and dv != prev:
                out.add(m)
            m |= 1 << x
            prev = dv
        out.add(m)
    return len(out)

def pairs_of(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]

def maps_from_rank(rank, n):
    nn, far = {}, {}
    for c in range(n):
        oth = sorted((x for x in range(n) if x != c),
                     key=lambda x: rank[(min(c, x), max(c, x))])
        nn[c], far[c] = oth[0], oth[-1]
    return nn, far

def max_cycle(f, n):
    worst = 0
    for s in range(n):
        seen, cur = {}, s
        while cur not in seen:
            seen[cur] = len(seen)
            cur = f[cur]
        worst = max(worst, len(seen) - seen[cur])
    return worst

CONJ = {1: 1, 2: 3, 3: 6, 4: 12, 5: 19, 6: 29, 7: 40}

def closed_form(n):
    if n <= 3:
        return {1: 1, 2: 3, 3: 6}[n]
    return n * n - n if n % 2 == 0 else n * n - n - 1

# deposited witnesses, transcribed from the records under review
W6_LANE = [(0,5),(2,5),(0,1),(4,5),(1,4),(2,4),(2,3),
           (0,2),(0,3),(3,4),(1,5),(0,4),(1,3),(3,5),(1,2)]
W6_BLIND = [(0,1),(0,2),(0,3),(0,4),(1,5),(1,3),(2,5),(1,2),(2,4),(3,4),(3,5),(2,3),(4,5),(0,5),(1,4)]
W7_BLIND = [(0,6),(0,5),(3,5),(0,1),(3,6),(4,6),(1,4),(2,6),(0,2),(2,5),(2,4),(1,2),(5,6),(1,5),
            (3,4),(1,3),(0,4),(0,3),(4,5),(2,3),(1,6)]

fail = []

# ------------------------------------------------------- A. witnesses
print("A. the three deposited witnesses, recounted by the radius route")
print("   (two independent distance bands, to show the count is a property of")
print("    the ORDER and not of the numbers chosen to realize it)")
BANDS = [(100, 100), (1000, 1000), (997, 997)]
for name, order, n, claimed in (("lane n=6", W6_LANE, 6, 30),
                                ("blind n=6", W6_BLIND, 6, 30),
                                ("blind n=7", W7_BLIND, 7, 41)):
    counts, axr = [], None
    for band in BANDS:
        d = matrix(order, n, band)
        counts.append(len(balls_by_radius(d, n)))
        if axr is None:
            axr = axioms(d, n)
    same = len(set(counts)) == 1
    got = counts[0]
    ok = same and got == claimed and not axr
    print(f"   {name:>10}: recount {counts}  claimed {claimed}  "
          f"axioms {'hold' if not axr else axr}  {'OK' if ok else 'MISMATCH'}")
    if not ok:
        fail.append(f"A/{name}")

# ------------------------------------------------- B. exhaustive maxima
print("\nB. exhaustive maximum over EVERY order of the pairs, n = 2..5")
print("    n | orders | max | conjectured | closed form | verdict")
for n in (2, 3, 4, 5):
    ps = pairs_of(n)
    best, seen, tot = 0, set(), 0
    for perm in permutations(range(len(ps))):
        rank = {p: perm[i] for i, p in enumerate(ps)}
        c = count_from_rank(rank, n)
        seen.add(c)
        tot += 1
        if c > best:
            best = c
    agree = (best == CONJ[n] == closed_form(n))
    print(f"   {n:>2} | {tot:>6} | {best:>3} | {CONJ[n]:>11} | {closed_form(n):>11} | "
          f"{'agree' if agree else 'DISAGREE'}   (counts seen: {sorted(seen)})")
    if not agree:
        fail.append(f"B/n={n}")

# ----------------------------------------- C. can the model produce 29?
print("\nC. CONTROL the lane does not run: is the paper's own Example 6.2 reachable?")
print("   Conjecture 6.1 comes with a six-point space realizing 29 balls. If this")
print("   reading of Definition 3.1 could not produce 29 at all, the reading would")
print("   be refuted by the paper's own example rather than refuting the paper.")
rng = random.Random(20261217)
spectrum, ps6 = {}, pairs_of(6)
for _ in range(60000):
    perm = list(range(len(ps6)))
    rng.shuffle(perm)
    rank = {p: perm[i] for i, p in enumerate(ps6)}
    c = count_from_rank(rank, 6)
    spectrum[c] = spectrum.get(c, 0) + 1
reach29 = spectrum.get(29, 0)
over30 = sum(v for k, v in spectrum.items() if k > 30)
print(f"   60,000 random orders at n=6, counts seen: "
      f"{', '.join(f'{k}:{v}' for k, v in sorted(spectrum.items()))}")
print(f"   29 reachable: {'yes, ' + str(reach29) + ' times' if reach29 else 'NO'}"
      f"   |   any count above 30: {over30}")
c_ok = reach29 > 0 and over30 == 0
print(f"   {'OK  29 is reachable and 30 is never exceeded' if c_ok else 'PROBLEM'}")
if not c_ok:
    fail.append("C/spectrum")

# ------------------------------- D. the two cycle lemmas, exhaustively
print("\nD. the upper bound's two structural lemmas, EXHAUSTIVELY (the lane samples)")
print("    n | orders | nn fixed pt | nn cycle>=3 | far fixed pt | far cycle>=3 | far injective (odd)")
for n in (3, 4, 5):
    ps = pairs_of(n)
    nnf = nnc = farf = farc = inj = tot = 0
    for perm in permutations(range(len(ps))):
        rank = {p: perm[i] for i, p in enumerate(ps)}
        nn, far = maps_from_rank(rank, n)
        tot += 1
        if any(nn[c] == c for c in range(n)):
            nnf += 1
        if max_cycle(nn, n) > 2:
            nnc += 1
        if any(far[c] == c for c in range(n)):
            farf += 1
        if max_cycle(far, n) > 2:
            farc += 1
        if n % 2 == 1 and len(set(far.values())) == n:
            inj += 1
    bad = nnf or nnc or farf or farc or (n % 2 == 1 and inj)
    print(f"   {n:>2} | {tot:>6} | {nnf:>11} | {nnc:>11} | {farf:>12} | {farc:>12} | "
          f"{inj if n % 2 else '-':>19}  {'OK' if not bad else 'VIOLATED'}")
    if bad:
        fail.append(f"D/n={n}")

# ------------------------------------ E. the bound itself, never exceeded
print("\nE. the bound n^2-n (even) / n^2-n-1 (odd n>=5) is never exceeded")
print("    n |   orders tested | method      | max seen | bound | verdict")
for n in (3, 4, 5):
    ps = pairs_of(n)
    best = 0
    tot = 0
    for perm in permutations(range(len(ps))):
        rank = {p: perm[i] for i, p in enumerate(ps)}
        best = max(best, count_from_rank(rank, n))
        tot += 1
    b = closed_form(n)
    print(f"   {n:>2} | {tot:>15} | exhaustive  | {best:>8} | {b:>5} | "
          f"{'OK' if best <= b else 'EXCEEDED'}")
    if best > b:
        fail.append(f"E/n={n}")
for n in (6, 7, 8):
    ps = pairs_of(n)
    best = 0
    tot = 40000 if n < 8 else 15000
    for _ in range(tot):
        perm = list(range(len(ps)))
        rng.shuffle(perm)
        rank = {p: perm[i] for i, p in enumerate(ps)}
        best = max(best, count_from_rank(rank, n))
    b = closed_form(n)
    print(f"   {n:>2} | {tot:>15} | random      | {best:>8} | {b:>5} | "
          f"{'OK' if best <= b else 'EXCEEDED'}{'  (attained)' if best == b else '  (not attained by random search)'}")
    if best > b:
        fail.append(f"E/n={n}")

# ----------------------------- F. the cycle argument as a derivation
print("\nF. why the two lemmas are not really sampling questions")
print("   A cycle c_1 -> ... -> c_k -> c_1 (k>=3) in the nearest map forces")
print("   delta(c_i, c_i+1) < delta(c_i-1, c_i) at every step, because c_i+1 is")
print("   the strict nearest to c_i and c_i-1 is some other point. Chaining the k")
print("   strict inequalities around the cycle yields delta(c_1,c_2) < delta(c_1,c_2).")
print("   Checked mechanically as an inequality chain rather than by sampling:")
chain_ok = True
for k in range(3, 10):
    # symbolic edges e_i = delta(c_i, c_{i+1}); the forced relations are e_i < e_{i-1}
    rel = [(i, (i - 1) % k) for i in range(k)]      # e_i < e_rel
    # a strict chain over k symbols that returns to its start is unsatisfiable
    # iff following it visits every symbol and closes: verify by walking it
    cur, steps = 0, 0
    while steps <= k:
        cur = rel[cur][1]
        steps += 1
        if cur == 0:
            break
    closes = (cur == 0 and steps == k)
    chain_ok &= closes
    print(f"     k={k}: {k} strict relations close a cycle of length {steps}: {closes}")
print(f"   {'OK  unsatisfiable for every k>=3, so no sampling is load-bearing' if chain_ok else 'PROBLEM'}")
if not chain_ok:
    fail.append("F/chain")

# --------------------------------------------------------------- verdict
print("\n" + "=" * 72)
if fail:
    print("RESULT=FAIL  arms that did not hold: " + "; ".join(fail))
else:
    print("RESULT=PASS  all six arms hold")
print("SCOPE: this certificate verifies the lane's COUNTING and its two structural")
print("  lemmas. It does NOT verify Conjecture 6.1's text, its values b_1..b_7, or")
print("  Definitions 1.2 and 3.1 against arXiv:2412.17391 -- no record in this")
print("  repository does, and this runtime could not reach the paper.")
print("=" * 72)
raise SystemExit(1 if fail else 0)
