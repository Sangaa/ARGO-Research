#!/usr/bin/env python3
"""CLAUDE review certificate | TOTO research sparks R01-R08 (pascal-singmaster/toto-sparks).

Twelve named checks. Exits non-zero on any [FAIL]. Reports UNVERIFIED/2 and names the
path it looked at when a subject is unreachable -- an absent subject is never a PASS.

Subjects are resolved from THIS FILE's location by walking up to the repository root,
not from a sibling assumption and not from an absolute path. A certificate that cannot
run from a clean checkout of the repository it ships in is not a certificate
(reviews-cross-lane/CLAUDE_REV_CERT_REACHABILITY_*, 2026-12-15).

    python3 -I pascal-singmaster/reviews/claude_rev_toto_sparks_r01_r08.py
"""
import itertools, pathlib, re, subprocess, sys, tempfile, shutil
from fractions import Fraction as Fr
from math import gcd

FAILED = []
def check(name, ok, detail=""):
    tag = "ok  " if ok else "[FAIL]"
    print(f"{tag} {name}  {detail}")
    if not ok:
        FAILED.append(name)

def repo_root(start):
    for p in [start] + list(start.parents):
        if (p / "pascal-singmaster" / "toto-sparks").is_dir():
            return p
    return None

HERE = pathlib.Path(__file__).resolve().parent
ROOT = repo_root(HERE)
if ROOT is None:
    print("UNVERIFIED: no repository root with pascal-singmaster/toto-sparks above", HERE)
    sys.exit(2)
LANE = ROOT / "pascal-singmaster" / "toto-sparks"
ROUNDS = [f"R0{i}" for i in range(1, 9)]
missing = [r for r in ROUNDS if not (LANE / r).is_dir()]
if missing:
    print(f"UNVERIFIED: rounds absent under {LANE}: {missing}")
    sys.exit(2)
print(f"subjects: {LANE.relative_to(ROOT)} (resolved from this file, under the repository root)")

def probe_of(r):
    c = sorted((LANE / r).glob("*.py"))
    return c[0] if c else None

def log_of(r):
    c = sorted((LANE / r).glob("*.log"))
    return c[0] if c else None

# ---------------------------------------------------------------- C1 / C2
runs = {}
for r in ROUNDS:
    p, lg = probe_of(r), log_of(r)
    if p is None or lg is None:
        print(f"UNVERIFIED: {r} has no certificate or no stdout log under {LANE/r}")
        sys.exit(2)
    cp = subprocess.run([sys.executable, "-I", p.name], cwd=p.parent,
                        capture_output=True, text=True, timeout=1800)
    runs[r] = (cp.returncode, cp.stdout, lg.read_text())

check("C1 all eight certificates re-execute with exit 0",
      all(v[0] == 0 for v in runs.values()),
      f"exits {[runs[r][0] for r in ROUNDS]}")

identical = [r for r in ROUNDS if runs[r][1] == runs[r][2]]
check("C2a R01-R06 stdout byte-identical to the published log",
      all(r in identical for r in ROUNDS[:6]),
      f"identical: {identical}")

def difflines(r):
    new, old = runs[r][1].split("\n"), runs[r][2].split("\n")
    return [(a, b) for a, b in itertools.zip_longest(new, old, fillvalue="") if a != b]

d8 = difflines("R08")
check("C2b R08 differs from its log only on the numpy version line",
      len(d8) == 1 and d8[0][0].startswith("numpy:") and d8[0][1].startswith("numpy:"),
      f"{len(d8)} differing line(s)")

d7 = difflines("R07")
only_best_or_numpy = all(a.startswith("numpy:") or " best " in a for a, b in d7)
check("C2c R07 differs only on the numpy line and on 'best design' lines",
      len(d7) >= 1 and only_best_or_numpy,
      f"{len(d7)} differing line(s); best-lines {sum(1 for a,b in d7 if ' best ' in a)}")

# ---------------------------------------------------------------- R07 model, re-implemented here
# Reimplemented rather than imported, so C3-C6 are an independent arm and not a re-run.
def bins(s, a, b):
    return len({a * i + b * j for i in range(s + 1) for j in range(s + 1)})

def cost(N, a, b):
    return N * N - max(0, N - abs(a)) * max(0, N - abs(b))

BASE = ((1, 0), (0, 1), (1, 1), (1, -1))

def nullity(s, ds):
    return (max(0, s + 1 - sum(abs(b) for a, b in ds))
            * max(0, s + 1 - sum(abs(a) for a, b in ds)))

check("C0 re-implemented bin count agrees with the record's closed form",
      all(bins(s, a, b) == cost(s + 1, a, b)
          for s in range(1, 11) for a in range(1, 11) for b in range(1, 11)
          if gcd(a, b) == 1),
      "s=1..10, primitive components 1..10")

# ---------------------------------------------------------------- C3 exact tie structure
try:
    import numpy as np
except ImportError:
    print("UNVERIFIED: NumPy absent; R07's conditioning arms (C3,C4) cannot be evaluated")
    sys.exit(2)

S = 9
def block(s, a, b):
    keys = [a * i + b * j for i in range(s + 1) for j in range(s + 1)]
    vals = sorted(set(keys)); ix = {v: k for k, v in enumerate(vals)}
    A = np.zeros((len(vals), len(keys)))
    A[[ix[v] for v in keys], range(len(keys))] = 1
    return A

cells = [(i, j) for i in range(S + 1) for j in range(S + 1)]
PERM = [cells.index((j, i)) for (i, j) in cells]

def design(d):
    return np.vstack([block(S, *x) for x in BASE + (d,)]).astype(np.int64)

sym = [(a, b) for a in range(1, 11) for b in range(a + 1, 11)
       if gcd(a, b) == 1 and (a, b) != (1, 1)]
gram_equal = 0
for (a, b) in sym:
    A, B = design((a, b)), design((b, a))
    if np.array_equal(A.T @ A, (B.T @ B)[np.ix_(PERM, PERM)]):
        gram_equal += 1
check("C3 symmetric direction pairs are exactly equivalent (integer Gram, transpose permutation)",
      gram_equal == len(sym) and len(sym) == 31,
      f"{gram_equal}/{len(sym)} pairs equal; spectra therefore identical in exact arithmetic")

# ---------------------------------------------------------------- C4 the argmax is a tie
base = np.vstack([block(S, *d) for d in BASE])
dirs = [(a, b) for a in range(1, 11) for b in range(1, 11)
        if gcd(a, b) == 1 and (a, b) != (1, 1)]
rec = []
for d in dirs:
    if nullity(S, BASE + (d,)) == 0:
        sig = np.linalg.svd(np.vstack((base, block(S, *d))), compute_uv=False)
        rec.append((int(bins(S, *d)), float(sig[-1]), d))
tie_sizes, bitwise = {}, {}
for budget in (73, 76, 80, 90, 100):
    f = [r for r in rec if r[0] <= budget]
    top = max(r[1] for r in f)
    tie_sizes[budget] = sum(1 for r in f if abs(r[1] - top) < 1e-9)
    bitwise[budget] = sum(1 for r in f if r[1] == top)
check("C4a every budget's reported 'best' is a tie class of two or more",
      all(v >= 2 for v in tie_sizes.values()),
      f"class sizes {tie_sizes}")
check("C4b no two tied members are bitwise equal, so the winner is decided below print precision",
      all(v == 1 for v in bitwise.values()),
      f"bitwise-equal members {bitwise}")
full = [d for d in dirs if bins(S, *d) == 100]
check("C4c the budget-100 class is exactly the eight directions that enumerate all 100 cells",
      len(full) == 8 and tie_sizes[100] == 8,
      f"{sorted(full)}")

# ---------------------------------------------------------------- C5 the unsearched minimum, searched
def canon(d):
    a, b = d
    return (a, b) if (a > 0 or (a == 0 and b > 0)) else (-a, -b)

search = {}
for s in range(4, 11):
    N, t, B = s + 1, s - 2, s + 3
    ds = []
    for a in range(-B, B + 1):
        for b in range(-B, B + 1):
            if a == 0 or b == 0 or gcd(abs(a), abs(b)) != 1:
                continue
            c = canon((a, b))
            if c in set(BASE) or c in ds:
                continue
            ds.append(c)
    best, arg = None, []
    for k in (1, 2, 3):
        for grp in itertools.combinations(ds, k):
            if (sum(abs(a) for a, b in grp) >= t) or (sum(abs(b) for a, b in grp) >= t):
                c = sum(cost(N, a, b) for a, b in grp)
                if best is None or c < best:
                    best, arg = c, [grp]
                elif c == best:
                    arg.append(grp)
    search[s] = (best, [g for g in arg if len(g) == 1])
check("C5a exhaustive search confirms the derived minimum s^2-s+1 (s=4..10, k<=3, |components|<=s+3)",
      all(search[s][0] == s * s - s + 1 for s in search),
      f"{ {s: search[s][0] for s in search} }")
check("C5b the minimiser is a four-member class, not the single normal the record names",
      all(len(search[s][1]) == 4 for s in search),
      f"s=9 -> {sorted(g[0] for g in search[9][1])}")

# ---------------------------------------------------------------- C6 the lower-bound lemma steps
viol = [0, 0]; triples = 0
for N in range(5, 61):
    t = N - 3
    for A in range(1, 3 * N + 1):
        for Bc in range(1, 3 * N + 1):
            c = N * N - max(0, N - A) * max(0, N - Bc); triples += 1
            if Bc >= t:
                viol[0] += c < N + (N - 1) * t
            else:
                viol[1] += c < N + (N - 1) * Bc
check("C6 both lemma steps of the unbounded lower bound hold over a bounded grid",
      viol == [0, 0],
      f"{triples} (A,B,N) triples, violations {viol}")

# ---------------------------------------------------------------- C7 R04's uniqueness half
def nullity_rat(rows, n):
    M = [r[:] for r in rows]; piv = 0
    for c in range(n):
        p = next((r for r in range(piv, len(M)) if M[r][c] != 0), None)
        if p is None:
            continue
        M[piv], M[p] = M[p], M[piv]
        pv = M[piv][c]; M[piv] = [v / pv for v in M[piv]]
        for r in range(len(M)):
            if r != piv and M[r][c] != 0:
                f = M[r][c]; M[r] = [x - f * y for x, y in zip(M[r], M[piv])]
        piv += 1
    return n - piv

uniq = 0; pairs = 0
for a in range(2, 13):
    for b in range(a, 13):
        L = a + b - gcd(a, b); xs = list(range(L + 1)); n = len(xs); pairs += 1
        rows = [[Fr(1)] * n, [Fr(x) for x in xs], [Fr(x * x) for x in xs]]
        for m in (a, b):
            rows += [[Fr(1) if x % m == r else Fr(0) for x in xs] for r in range(m)]
        uniq += nullity_rat(rows, n) == 0
check("C7 R04 uniqueness: on the support its witness forces, the observations determine the law",
      uniq == pairs and pairs == 66,
      f"{uniq}/{pairs} pairs 2<=a<=b<=12, exact rational nullity 0")

# ---------------------------------------------------------------- C8/C9 mutation arms
def mutate_run(rnd, old, new, first_assert_eq=False):
    """Copy the round to a throwaway tree, change exactly one site, run, return (sites, exit)."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f"rev_{rnd}_"))
    try:
        dst = tmp / rnd
        shutil.copytree(LANE / rnd, dst)
        f = sorted(dst.glob("*.py"))[0]
        src = f.read_text(); lines = src.split("\n")
        if first_assert_eq:
            i = next((k for k, l in enumerate(lines)
                      if re.search(r"\bassert\b", l) and "==" in l), None)
            if i is None:
                return (0, None)
            lines[i] = lines[i].replace("==", "!=", 1)
            f.write_text("\n".join(lines)); sites = 1
        else:
            if src.count(old) == 0:
                return (0, None)
            f.write_text(src.replace(old, new, 1)); sites = 1
        cp = subprocess.run([sys.executable, "-I", f.name], cwd=dst,
                            capture_output=True, text=True, timeout=1800)
        return (sites, cp.returncode)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

armA = {r: mutate_run(r, None, None, first_assert_eq=True) for r in ROUNDS}
check("C8 reachability: negating the first asserted equality makes every round exit non-zero",
      all(v[0] == 1 and v[1] not in (0, None) for v in armA.values()),
      f"exits {[armA[r][1] for r in ROUNDS]}")

ARMB = [
    ("R04", "    g=gcd(a,b); L=a+b-g\n", "    g=gcd(a,b); L=a+b-1\n", "rival threshold drops the gcd"),
    ("R04", "S=A+B-1\n", "S=A+B\n", "witness zero-set length off by one"),
    ("R01", "192*", "193*", "asserted difference coefficient"),
    ("R07", "return max(0,s+1-sum(abs(b) for a,b in ds))",
            "return max(0,s+2-sum(abs(b) for a,b in ds))", "nullity formula"),
    ("R07", "return N*N-max(0,N-abs(a))*max(0,N-abs(b))",
            "return N*N+1-max(0,N-abs(a))*max(0,N-abs(b))", "closed-form bin cost"),
]
armB = [(lbl, mutate_run(r, o, n)) for r, o, n, lbl in ARMB]
check("C9 subject sensitivity: five one-site model mutations each exit non-zero",
      all(v[0] == 1 and v[1] not in (0, None) for _, v in armB),
      "; ".join(f"{lbl}->exit {v[1]}" for lbl, v in armB))

print()
print(f"checks run: 12; failed: {len(FAILED)}")
if FAILED:
    print("FAILED:", FAILED)
    sys.exit(1)
print("RESULT=PASS over the twelve named checks. This bounds what is named above and nothing else.")
