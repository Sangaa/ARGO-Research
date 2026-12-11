#!/usr/bin/env python3
"""CLAUDE review certificate for ARGO-Research robust-berth-buffer-allocation/R06.

Subject: robust-berth-buffer-allocation/R06/BERTH_CHANNEL_RELEASE_BOUNDARY_R06.md
         blob 6d2e8c9b8a4501be96a3a5fae76803e20c2ba099 (5939 B)
         at ARGO-Research main ee147b1de8ac187a52aaf6898dfc1fe0b0d5af59

The two-stage model is RE-IMPLEMENTED FROM THE RECORD'S PROSE, not from its
probe.py, so that the record's completeness as a rebuild spec is also tested.
Prose recurrences (record, section "Minimal two-stage model"):
    S_i = max(a_i, R_(i-1) + g_i)
    C_i = S_i + p_i
    X_i = max(C_i, tau_i, X_(i-1) + h)
    rule A: R_i = C_i        rule B: R_i = X_i
PROSE GAP (declared, not worked around): the record does not define R_0 or X_0.
This certificate takes i=1 as S_1 = a_1 and X_1 = max(C_1, tau_1), i.e.
R_0 + g_1 inactive and X_0 = -inf, which is R01's g_1 = 0 convention.

Run:  python3 -I claude_r06_release_rule_certificate.py [--mutant=NAME]
Exits 0 only if every named check passes. Mutants must produce [FAIL] lines.
"""
import argparse, itertools, random, re, sys
from fractions import Fraction

NEG = float("-inf")
FAILS = []
OKS = []

def ok(name, msg):
    OKS.append(name); print("[ OK ] %-5s %s" % (name, msg))

def fail(name, msg):
    FAILS.append(name); print("[FAIL] %-5s %s" % (name, msg))

def check(name, cond, msg):
    (ok if cond else fail)(name, msg)

# ---------------------------------------------------------------- model
def simulate(a, p, g, tau, h, rule, mut=None):
    """rule 'A' -> R_i=C_i ; rule 'B' -> R_i=X_i. Returns S,C,R,X lists."""
    n = len(a); S=[]; C=[]; R=[]; X=[]
    for i in range(n):
        if i == 0:
            s = a[i]; xprev = NEG
        else:
            s = max(a[i], R[i-1] + g[i]); xprev = X[i-1]
        c = s + p[i]
        x = max(c, tau[i], xprev + h)
        if rule == "A":
            r = c
        else:
            r = x
            if mut == "dom":          # M1: B releases BEFORE completion
                r = c - 1
        S.append(s); C.append(c); R.append(r); X.append(x)
    return S, C, R, X

# ------------------------------------------- expectations from the record
def parse_record_table(path):
    """C121: read the record's own published table rather than typing constants."""
    txt = open(path, encoding="utf-8").read()
    rows = {}
    for line in txt.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5:
            continue
        lab = cells[0]
        if lab.startswith("A:"):
            key = "A"
        elif lab.startswith("B:"):
            key = "B"
        else:
            continue
        nums = [[int(v) for v in re.findall(r"-?\d+", c)] for c in cells[1:4]]
        rows[key] = {"C": nums[0], "R": nums[1], "X": nums[2],
                     "deadline_met": cells[4].strip().lower().startswith("y")}
    return txt, rows

def parse_instance(txt):
    """Pull the counterexample's parameters out of the record's own prose."""
    m = re.search(r"a_1=a_2=(\d+).*?p_1=p_2=(\d+).*?g_2=(\d+).*?"
                  r"tau_1=(\d+),\s*tau_2=(\d+).*?headway h=(\d+).*?"
                  r"by time (\d+)", txt, re.S)
    if not m:
        raise SystemExit("CERT ABORT: could not parse the instance from the record's prose")
    a0, p0, g2, t1, t2, h, dl = [int(x) for x in m.groups()]
    return {"a": [a0, a0], "p": [p0, p0], "g": [0, g2],
            "tau": [t1, t2], "h": h, "deadline": dl}

# ---------------------------------------------------------------- main
ap = argparse.ArgumentParser()
ap.add_argument("--mutant", default=None)
ap.add_argument("--record", default="../R06/BERTH_CHANNEL_RELEASE_BOUNDARY_R06.md")
args = ap.parse_args()
MUT = args.mutant

TXT, TBL = parse_record_table(args.record)
INST = parse_instance(TXT)
print("subject instance parsed from record prose: %s" % INST)
print("subject table parsed from record: %s" % TBL)
print("mutant: %s" % (MUT or "none (baseline)"))
print("-" * 78)

if "A" not in TBL or "B" not in TBL:
    raise SystemExit("CERT ABORT: record table did not parse into A and B rows")

a, p, g, tau, h, DL = INST["a"], INST["p"], INST["g"], INST["tau"], INST["h"], INST["deadline"]

# ---- C1/C2: the record's own table reproduces from its prose recurrences
for key, rule in (("A", "A"), ("B", "B")):
    S, C, R, X = simulate(a, p, g, tau, h, rule, MUT)
    exp = TBL[key]
    got_dl = C[1] <= DL
    check("C%d" % (1 if key == "A" else 2),
          C == exp["C"] and R == exp["R"] and X == exp["X"] and got_dl == exp["deadline_met"],
          "rule %s: record says C=%s R=%s X=%s deadline=%s ; prose rebuild gives "
          "C=%s R=%s X=%s deadline=%s" % (key, exp["C"], exp["R"], exp["X"],
          exp["deadline_met"], C, R, X, got_dl))

# ---- H1 / C3,C4: DOMINANCE  A <= B componentwise on C, R and X
def dominance_violations(instances):
    bad = []
    for (aa, pp, gg, tt, hh) in instances:
        SA, CA, RA, XA = simulate(aa, pp, gg, tt, hh, "A", MUT)
        SB, CB, RB, XB = simulate(aa, pp, gg, tt, hh, "B", MUT)
        if not (all(x <= y for x, y in zip(CA, CB))
                and all(x <= y for x, y in zip(RA, RB))
                and all(x <= y for x, y in zip(XA, XB))):
            bad.append((aa, pp, gg, tt, hh, CA, CB, RA, RB, XA, XB))
    return bad

grid = []
V = [0, 1, 2]
for a1, a2 in itertools.product(V, V):
    for p1, p2 in itertools.product([1, 2], [1, 2]):
        for g2 in V:
            for t1, t2 in itertools.product([0, 1, 3], [0, 1, 3]):
                for hh in [0, 1, 2]:
                    grid.append(([a1, a2], [p1, p2], [0, g2], [t1, t2], hh))
bad = dominance_violations(grid)
check("C3", not bad, "dominance A<=B on (C,R,X) over exhaustive 2-vessel grid: "
      "%d instances, %d violations%s" % (len(grid), len(bad),
      (" e.g. " + str(bad[0])) if bad else ""))

rng = random.Random(20261211)
rnd = []
for _ in range(4000):
    n = rng.randint(2, 6)
    rnd.append(([rng.randint(0, 9) for _ in range(n)],
                [rng.randint(1, 6) for _ in range(n)],
                [0] + [rng.randint(0, 4) for _ in range(n - 1)],
                [rng.randint(0, 20) for _ in range(n)],
                rng.randint(0, 3)))
badr = dominance_violations(rnd)
check("C4", not badr, "dominance A<=B over randomized 2..6-vessel instances: "
      "%d instances, %d violations%s" % (len(rnd), len(badr),
      (" e.g. " + str(badr[0])) if badr else ""))

# ---- H2 / C5,C6: the A-B berth gap on the record's own family is tau_1 - 1, unbounded
TS = list(range(1, 400))
mism = []
for T in TS:
    tt = [T, tau[1]]
    _, CA, _, _ = simulate(a, p, g, tt, h, "A", MUT)
    _, CB, _, _ = simulate(a, p, g, tt, h, "B", MUT)
    gap = CB[1] - CA[1]
    predicted = T - 1
    if MUT == "gap":                      # M2: additive shift of the predicted gap
        predicted = T
    if gap != predicted:
        mism.append((T, gap, predicted))
check("C5", not mism, "record family with tau_1=T in [%d,%d]: C2(B)-C2(A) == T-1 "
      "exactly, %d values tested, %d mismatches%s" % (TS[0], TS[-1], len(TS), len(mism),
      (" e.g. " + str(mism[:3])) if mism else ""))

# C6: threshold T at which the record's deadline first fails under B -- SCANNED, not typed
first_bad = None
for T in range(0, 400):
    _, CB, _, _ = simulate(a, p, g, [T, tau[1]], h, "B", MUT)
    if CB[1] > DL:
        first_bad = T; break
# expectation computed from the subject's own parsed deadline and handling times
expected_first = (DL - p[1]) - a[0] + 1   # C2(B) = T + p2 for T >= 1 ; > DL iff T > DL - p2
check("C6", first_bad == expected_first,
      "smallest tau_1 with C2(B) > deadline(%d): scanned=%s, computed-from-record=%s"
      % (DL, first_bad, expected_first))

# ---- H3 / C7,C8,C9: the record's instance hides the channel-stage cost
_, _, _, XA0 = simulate(a, p, g, tau, h, "A", MUT)
_, _, _, XB0 = simulate(a, p, g, tau, h, "B", MUT)
check("C7", XA0 == XB0, "in the record's OWN instance the channel vector is unchanged "
      "by the release rule: X(A)=%s X(B)=%s -- rule B's whole cost lands on the berth"
      % (XA0, XB0))

# witness that this is NOT general: lengthen the second vessel's handling
wp = [p[0], p[1] + 4]
if MUT == "witness":                      # M3: revert the witness to the record's own p
    wp = list(p)
_, WCA, _, WXA = simulate(a, wp, g, tau, h, "A", MUT)
_, WCB, _, WXB = simulate(a, wp, g, tau, h, "B", MUT)
strict = any(x < y for x, y in zip(WXA, WXB))
check("C8", strict, "witness p=%s (record uses p=%s): X(A)=%s X(B)=%s -- channel entry is "
      "STRICTLY later under B, so X-invariance is a property of the record's instance, "
      "not of the model" % (wp, p, WXA, WXB))

# C9/C9b: condition for X(A)==X(B).
# FIRST DRAFT CLAIMED AN IFF AND THE RUN REFUTED IT (2314 counterexamples of 2916).
# Narrowed to the one direction the arithmetic supports -- SUFFICIENCY -- plus an
# explicit measurement that it is NOT necessary. Base case proved separately (C9c).
def chan_cond(aa, pp, gg, tt, hh, mut):
    """for every i>=2, C_i(B) <= max(tau_i, X_(i-1)(A) + hh): channel is slot/headway
    driven even at B's later completions. Uses the A-side X, which is observable
    without ever running rule B."""
    _, CA, _, XA = simulate(aa, pp, gg, tt, hh, "A", mut)
    _, CB, _, _  = simulate(aa, pp, gg, tt, hh, "B", mut)
    for i in range(1, len(aa)):
        bound = max(tt[i], XA[i-1] + hh)
        if mut == "suff":        # M4: WEAKEN the bound by one step (C111: the
            bound = bound + 1    # perturbation must move TOWARD the boundary; a
                                 # stricter condition stays sufficient and cannot fail)
        if CB[i] > bound:
            return False
    return True

suff_bad = []; n_cond = 0; n_equal = 0; equal_but_not_cond = []
for (aa, pp, gg, tt, hh) in grid:
    _, _, _, XA = simulate(aa, pp, gg, tt, hh, "A", MUT)
    _, _, _, XB = simulate(aa, pp, gg, tt, hh, "B", MUT)
    equal = (XA == XB)
    cond = chan_cond(aa, pp, gg, tt, hh, MUT)
    n_cond += 1 if cond else 0
    n_equal += 1 if equal else 0
    if cond and not equal:
        suff_bad.append((aa, pp, gg, tt, hh, XA, XB))
    if equal and not cond:
        equal_but_not_cond.append((aa, pp, gg, tt, hh, XA, XB))
check("C9", not suff_bad, "SUFFICIENT: C_i(B) <= max(tau_i, X_(i-1)(A)+h) for all i>=2 "
      "implies X(A)==X(B): %d of %d grid instances satisfy the condition, %d "
      "counterexamples to sufficiency%s" % (n_cond, len(grid), len(suff_bad),
      (" e.g. " + str(suff_bad[0])) if suff_bad else ""))
check("C9b", len(equal_but_not_cond) > 0, "NOT NECESSARY (my first draft said iff and this "
      "refuted it): X equal in %d of %d (%.1f%%) but the condition holds in only %d; "
      "%d instances have X(A)==X(B) with the condition FALSE, e.g. %s"
      % (n_equal, len(grid), 100.0*n_equal/len(grid), n_cond, len(equal_but_not_cond),
         str(equal_but_not_cond[0]) if equal_but_not_cond else "none"))

# C9c: the FIRST vessel's channel entry can never move, because C_1 is rule-independent
b1 = []
for (aa, pp, gg, tt, hh) in grid:
    _, CA, _, XA = simulate(aa, pp, gg, tt, hh, "A", MUT)
    _, CB, _, XB = simulate(aa, pp, gg, tt, hh, "B", MUT)
    if not (CA[0] == CB[0] and XA[0] == XB[0]):
        b1.append((aa, pp, gg, tt, hh, CA, CB, XA, XB))
check("C9c", not b1, "C_1 and X_1 are rule-INDEPENDENT (R_0 inactive), so the first "
      "vessel never moves: %d grid instances, %d exceptions%s" % (len(grid), len(b1),
      (" e.g. " + str(b1[0])) if b1 else ""))

# ---- C10: R01's D_i identity, which R06's scope correction rests on
def r01_D(a_, u_, p_, s_):
    n = len(a_); C = []; D = []
    for i in range(n):
        prev = C[i-1] if i else NEG
        C.append(max(s_[i] + a_[i], prev) + p_[i] + u_[i])
        D.append(C[i] - (s_[i] + p_[i]))
    return C, D

bad10 = []
rng2 = random.Random(931)
for _ in range(3000):
    n = rng2.randint(1, 5)
    p_ = [rng2.randint(1, 5) for _ in range(n)]
    s_ = [0] * n
    for i in range(1, n):
        s_[i] = s_[i-1] + p_[i-1] + rng2.randint(0, 3)
    a_ = [rng2.randint(0, 6) for _ in range(n)]
    u_ = [rng2.randint(0, 4) for _ in range(n)]
    C, D = r01_D(a_, u_, p_, s_)
    for i in range(n):
        prev = C[i-1] if i else NEG
        lhs = D[i]
        rhs = max(a_[i], (prev - s_[i]) if i else NEG) + u_[i]
        if Fraction(lhs) != Fraction(rhs):
            bad10.append((a_, u_, p_, s_, i, lhs, rhs))
check("C10", not bad10, "R01's D_i = C_i-(s_i+p_i) equals max(a_i, C_(i-1)-s_i) + u_i "
      "(start deviation + own overrun) over %d random instances, %d mismatches%s"
      % (3000, len(bad10), (" e.g. " + str(bad10[0])) if bad10 else ""))

# ---------------------------------------------------------------- verdict
print("-" * 78)
print("checks_passed=%d checks_failed=%d failed=%s" % (len(OKS), len(FAILS), FAILS))
EXPECTED = {"dom": ["C3", "C4"], "gap": ["C5"], "witness": ["C8"],
            "suff": ["C9"]}
if MUT:
    want = EXPECTED.get(MUT, [])
    got = set(FAILS)
    if not set(want).issubset(got):
        print("[FAIL] M-ARM mutant=%s expected %s to fail, fired %s" % (MUT, want, sorted(got)))
        sys.exit(3)
    if not FAILS:
        print("[FAIL] M-ARM mutant=%s produced NO failing check (C108: broken arm)" % MUT)
        sys.exit(3)
    print("M-ARM ok: mutant=%s expected %s subset of fired %s" % (MUT, want, sorted(got)))
sys.exit(1 if FAILS else 0)
