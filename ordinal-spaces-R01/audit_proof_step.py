"""Audit of WASL's explicit induction step for #265 (ARGO-Research #265, 2026-12-12).

Earlier certificates checked that the gain is 4n+2 and that the three families have
the right sizes. They did not check the move that turns the count into a PROOF:
fixing one representative per distinct old ball, by a rule that depends on whether
the ball occurs at or before the original separator tau.

Implemented from the comment's prose only. Each numbered claim is tested as stated:

 1. the representative rule is well defined; distinct old balls get distinct images;
    every image contains NEITHER new vertex or BOTH, never exactly one
 2. for each old centre i, C_i+{a} and C_i+{a,b} are distinct from each other, from
    every other centre's pair, and from every selected old-ball image  -> 2n
 3. each new centre contributes n+1 proper prefix balls; the a-centre's old-vertex
    projections are empty, a singleton, or contain both designated path endpoints, so
    none is any C_i; the b-centre's proper prefixes contain b without a; the two
    families are disjoint by a/b membership
 then: the three families are pairwise disjoint, so N(n+2) >= N(n) + 4n+2.
"""
from fractions import Fraction as F

def P(s): return [(int(t[0]), int(t[1])) for t in s.split()]
EVEN0, EVEN1 = P("01 12 23"), P("03 02 13")
ODD0,  ODD1  = P("01 12 23 34"), P("03 02 04 14 13 24")

def ranks(order, n):
    """rank of each unordered pair, 1-indexed in the order; closest first."""
    r = {}
    for k, (i, j) in enumerate(order, start=1):
        r[(i, j)] = k; r[(j, i)] = k
    return r

def prefixes(order, n):
    """for each centre: list of (set, max_rank) for every nonempty down-set cut,
    including the singleton {c} (rank 0) and the whole space."""
    rk = ranks(order, n); out = {}
    for c in range(n):
        others = sorted((x for x in range(n) if x != c), key=lambda x: rk[(c, x)])
        acc = {c}; lst = [(frozenset(acc), 0)]
        for x in others:
            acc = acc | {x}
            lst.append((frozenset(acc), rk[(c, x)]))
        out[c] = lst
    return out

def step(head, tail, n, endpoints):
    a, b = n, n + 1
    first = list(endpoints); rest = [v for v in range(n) if v not in first]
    vo = first + rest
    return head, [(a, v) for v in vo] + [(b, v) for v in vo] + tail + [(a, b)]

def audit_once(head, tail, n, endpoints):
    tau = len(head)
    old_pref = prefixes(head + tail, n)
    # all occurrences of each old ball, with the position of each occurrence
    occ = {}
    for c in range(n):
        for S, r in old_pref[c]:
            occ.setdefault(S, []).append((c, r))
    old_balls = set(occ)

    # C_i : the prefix at centre i whose max rank is <= tau and is maximal such
    Ci = {}
    for c in range(n):
        best = max((S for S, r in old_pref[c] if r <= tau),
                   key=lambda S: len(S))
        Ci[c] = best

    head2, tail2 = step(head, tail, n, endpoints)
    m, a, b = n + 2, n, n + 1
    new_pref = prefixes(head2 + tail2, m)
    new_balls = set()
    for c in range(m):
        for S, _ in new_pref[c]:
            new_balls.add(S)

    # claim 1 -- the representative rule, applied literally
    images = {}
    for S in old_balls:
        at_or_before = [(c, r) for c, r in occ[S] if r <= tau]
        if at_or_before:
            images[S] = S                       # unchanged in the expanded order
        else:
            images[S] = S | {a, b}              # both blocks precede every suffix edge
    inj = len(set(images.values())) == len(images)
    pattern_ok = all((img & {a, b}) in (frozenset(), frozenset({a, b}))
                     for img in map(frozenset, images.values()))
    present = all(frozenset(img) in new_balls for img in images.values())
    proj_ok = all(frozenset(img) & set(range(n)) == S for S, img in images.items())

    # claim 2 -- 2n extensions of the C_i
    fam2 = set()
    for c in range(n):
        fam2.add(frozenset(Ci[c] | {a}))
        fam2.add(frozenset(Ci[c] | {a, b}))
    fam2_size = len(fam2) == 2 * n
    fam2_real = all(S in new_balls for S in fam2)
    fam2_at_centre = all(
        frozenset(Ci[c] | {a}) in [S for S, _ in new_pref[c]] and
        frozenset(Ci[c] | {a, b}) in [S for S, _ in new_pref[c]] for c in range(n))
    fam2_vs_img = not (fam2 & set(map(frozenset, images.values())))

    # claim 3 -- n+1 proper prefixes at each new centre
    fam3 = {}
    for c in (a, b):
        fam3[c] = [S for S, _ in new_pref[c] if len(S) < m]
    fam3_size = all(len(v) == n + 1 for v in fam3.values())
    aproj_ok = all((S & set(range(n))) == frozenset() or len(S & set(range(n))) == 1
                   or set(endpoints) <= (S & set(range(n))) for S in fam3[a])
    aproj_not_Ci = not ({frozenset(S & set(range(n))) for S in fam3[a]}
                        & {frozenset(Ci[c]) for c in range(n)})
    b_pattern = all((b in S) and (a not in S) for S in fam3[b])
    fam3_disjoint = not (set(fam3[a]) & set(fam3[b]))

    f3 = set(fam3[a]) | set(fam3[b])
    imgs = set(map(frozenset, images.values()))
    pairwise = (not (imgs & fam2)) and (not (imgs & f3)) and (not (fam2 & f3))
    total = len(imgs | fam2 | f3)
    gain_ok = total >= len(old_balls) + 4 * n + 2
    measured_gain = len(new_balls) - len(old_balls)

    return dict(n=n, tau=tau, old=len(old_balls),
                inj=inj, pattern=pattern_ok, present=present, proj=proj_ok,
                fam2=fam2_size and fam2_real and fam2_at_centre and fam2_vs_img,
                fam3=fam3_size and aproj_ok and aproj_not_Ci and b_pattern and fam3_disjoint,
                pairwise=pairwise, lower_bound=gain_ok,
                claimed=4*n+2, measured=measured_gain,
                head2=head2, tail2=tail2)

print("n  tau  old | rep injective  pattern  present  projects | 2n family | n+1 families | disjoint | >= 4n+2 | measured")
bad = []
for fam, (h, t, e) in (("even", (EVEN0, EVEN1, (0, 3))), ("odd", (ODD0, ODD1, (0, 4)))):
    print(f"\n[{fam}]")
    n = len({v for p in h + t for v in p})
    while n + 2 <= 18:
        r = audit_once(h, t, n, e)
        ok = all((r['inj'], r['pattern'], r['present'], r['proj'], r['fam2'],
                  r['fam3'], r['pairwise'], r['lower_bound']))
        print(f"{r['n']:2d} {r['tau']:3d} {r['old']:4d} |"
              f" {str(r['inj']):5s} {str(r['pattern']):8s} {str(r['present']):8s} {str(r['proj']):8s} |"
              f" {str(r['fam2']):9s} | {str(r['fam3']):12s} | {str(r['pairwise']):8s} |"
              f" {str(r['lower_bound']):7s} | {r['measured']} (claim {r['claimed']})"
              f"  {'OK' if ok and r['measured']==r['claimed'] else 'FAIL'}")
        if not ok or r['measured'] != r['claimed']:
            bad.append((fam, n, r))
        h, t = r['head2'], r['tail2']; n += 2

print(f"\ndeviations: {bad if bad else 'none'}")
print(f"RESULT={'PASS' if not bad else 'FAIL'}")
raise SystemExit(0 if not bad else 1)
