#!/usr/bin/env python3
"""
Independent verification of TOTO R14 and R15 (polygon-lattice-walks).

WHAT THIS IS FOR. Re-running TOTO's own probes reproduces a PASS and establishes
nothing beyond determinism. So nothing below calls TOTO's code. The mean M that
both rounds publish is recomputed here by three routes that do not share an
algorithm with each other or with R14/R15, the arithmetic multiplicity law R15
states is re-derived from the residue degree rather than copied from its case
list, and R14's certified alias bound is re-derived with the strip half-width
left as a free parameter so that its conservatism can be measured instead of
assumed.

A verdict needs something to have been read. If the two round directories are
not beside this file, or a cited artifact is missing, this script prints
UNVERIFIED and exits 2 rather than reporting a pass over nothing.

EXIT: 0 all checks passed | 1 at least one [FAIL] | 2 UNVERIFIED.

Standard library only. scipy, when importable, is used for ONE extra
cross-check of this script's own Bessel code and is never required.
"""
import hashlib
import math
import re
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
LAM = 1 + math.sqrt(2)
T = math.log(LAM)
S2 = math.sqrt(2)
FAILS = []


def check(ok, label, detail=''):
    print(('[ ok ] ' if ok else '[FAIL] ') + label + (('  -- ' + detail) if detail else ''))
    if not ok:
        FAILS.append(label)
    return ok


def unverified(why):
    print('UNVERIFIED: ' + why)
    print('RESULT=UNVERIFIED')
    sys.exit(2)


def blob_sha1(path):
    """git's blob hash, computed here so the check needs no git."""
    data = path.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


# ---------------------------------------------------------------- subjects
NEEDED = {
    'R13.md': LANE / 'R13' / 'TOTO_RESEARCH_SPARKS_R13.md',
    'R14.md': LANE / 'R14' / 'TOTO_RESEARCH_SPARKS_R14.md',
    'R14.py': LANE / 'R14' / 'probe.py',
    'R14.log': LANE / 'R14' / 'probe.log',
    'R15.md': LANE / 'R15' / 'TOTO_RESEARCH_SPARKS_R15.md',
    'R15.py': LANE / 'R15' / 'probe.py',
    'R15.log': LANE / 'R15' / 'probe.log',
}
missing = sorted(k for k, p in NEEDED.items() if not p.is_file())
if missing:
    unverified('the subject artifacts are not beside this file: ' + ', '.join(missing)
               + ' (lane resolved to %s)' % LANE)
print('lane: %s' % LANE)
print('subjects: %d, all present' % len(NEEDED))
print()

# --------------------------------------------------- 1. provenance at source
print('1. provenance -- every hash below is recomputed, not quoted')
r14_text = NEEDED['R14.md'].read_text(encoding='utf-8')
r15_text = NEEDED['R15.md'].read_text(encoding='utf-8')
hex40 = re.compile(r'\b[0-9a-f]{40}\b')
quoted14 = set(hex40.findall(r14_text))
quoted15 = set(hex40.findall(r15_text))
if not quoted14 or not quoted15:
    unverified('a round record quotes no 40-hex blob at all, so there is nothing to bind')
for label, path, quoted in (
        ('R14 cites the R13 record', NEEDED['R13.md'], quoted14),
        ('R14 cites its own probe.py', NEEDED['R14.py'], quoted14),
        ('R14 cites its own probe.log', NEEDED['R14.log'], quoted14),
        ('R15 cites the R14 record', NEEDED['R14.md'], quoted15),
        ('R15 cites its own probe.py', NEEDED['R15.py'], quoted15),
        ('R15 cites its own probe.log', NEEDED['R15.log'], quoted15)):
    h = blob_sha1(path)
    check(h in quoted, label, h[:16] + ' found among the hashes the record quotes'
          if h in quoted else h[:16] + ' is NOT quoted by the record')
print()

# ------------------------------------------------------- 2. reproduction
print('2. reproduction -- the cheap half, kept because a non-reproducing log voids the rest')
for rnd in ('R14', 'R15'):
    d = LANE / rnd
    try:
        p = subprocess.run([sys.executable, '-I', '-B', 'probe.py'], cwd=str(d),
                           capture_output=True, text=True, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as exc:
        unverified('%s probe could not be executed: %s' % (rnd, exc))
    same = p.stdout == (d / 'probe.log').read_text(encoding='utf-8')
    check(p.returncode == 0 and same and not p.stderr.strip(),
          '%s probe re-executes to its committed log' % rnd,
          'exit %d, stdout %s, stderr %d bytes'
          % (p.returncode, 'byte-identical' if same else 'DIFFERS', len(p.stderr)))
print()

# ----------------------------------------- the lattice, built independently
def forms(L):
    """(A,B) multiplicities over even-parity Z^4 in [-L,L]^4; |z|^2 = A + B*sqrt2."""
    h = Counter()
    for k in product(range(-L, L + 1), repeat=4):
        if sum(k) % 2:
            continue
        a, b, c, d = k
        h[(a * a + b * b + c * c + d * d, a * (b - d) + c * (b + d))] += 1
    return h


def f_at(h, s):
    """f(s) with NO symmetry folding -- R14 folds before truncating; this does not."""
    t = math.exp(2 * s)
    return math.fsum(c * math.exp(-((A + B * S2) * t + (A - B * S2) / t) / 2)
                     for (A, B), c in h.items())


def k0_series(x):
    """K_0 by the ascending series. Used only as a cross-check at small x, where
    the e^{2x} cancellation against I_0 has not yet eaten the double."""
    g = 0.5772156649015328606065120900824
    z = x * x / 4.0
    i0, term, hk, acc = 1.0, 1.0, 0.0, 0.0
    for k in range(1, 300):
        term *= z / (k * k)
        i0 += term
        hk += 1.0 / k
        acc += term * hk
        if term * hk < 1e-25 and k > 5:
            break
    return -(math.log(x / 2.0) + g) * i0 + acc


def k0(x, h=0.05):
    """K_0(x) = (1/2) * integral over the whole line of exp(-x cosh t) dt, by the
    plain trapezoid rule. The integrand is analytic and decays doubly
    exponentially, so the rule is spectrally accurate -- which is the same
    Trefethen-Weideman mechanism R14 invokes for its own alias bound, here used
    on the Bessel integral instead. A different algorithm from R14's Simpson
    rule on a truncated [0,8], and a different one again from scipy's."""
    tot, j = math.exp(-x), 1
    while True:
        a = x * math.cosh(j * h)
        if a > 700:
            break
        tot += 2 * math.exp(-a)
        j += 1
    return tot * h / 2


# ------------------------------------------------------ 3. the mean M, 3 routes
print('3. the mean M -- three routes, no shared algorithm, against the figure the logs print')
log14 = NEEDED['R14.log'].read_text(encoding='utf-8')
log15 = NEEDED['R15.log'].read_text(encoding='utf-8')
m14 = re.search(r'256-node mean \(proxy\):\s*([0-9.]+)', log14)
m15 = re.findall(r'Bessel norm cap:\s*10000 mean proxy:\s*([0-9.]+)', log15)
if not m14 or not m15:
    unverified('the committed logs do not print the mean in the form this check reads')
published = float(m14.group(1))
check(m14.group(1) == m15[0], 'R14 and R15 publish the same decimal for M',
      '%s and %s' % (m14.group(1), m15[0]))

h12 = forms(12)
route1 = math.fsum(f_at(h12, T * i / 512) for i in range(512)) / 512
print('   route 1  trapezoid phase average, box 12 (%d vectors), 512 nodes : %.15f'
      % (sum(h12.values()), route1))


def orbit_norms(L):
    h = Counter()
    for k in product(range(-L, L + 1), repeat=4):
        if sum(k) % 2:
            continue
        a, b, c, d = k
        A = a * a + b * b + c * c + d * d
        if not A:
            continue
        B = a * (b - d) + c * (b + d)
        if B < 0 or 3 * B >= 2 * A:          # 1 <= |z|/|z'| < lambda^2
            continue
        h[A * A - 2 * B * B] += 1
    return h


orb = orbit_norms(12)
route2 = 1 + math.fsum(c * k0(math.sqrt(N)) for N, c in orb.items()) / T
print('   route 2  unit-orbit Bessel sum, box 12 (%d reps, %d classes)      : %.15f'
      % (sum(orb.values()), len(orb), route2))


def a_K(N):
    """Integral ideals of Z[zeta_8] of absolute norm N, derived from the residue
    degree f = ord_8(p) and g = 4/f -- not from a copied case list. 0 for odd N,
    which is the condition for the generator to lie in the even lattice."""
    if N % 2:
        return 0
    n, a = N, 1
    while n % 2 == 0:
        n //= 2                      # 2 is totally ramified: exactly one ideal
    p = 3
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            x, f, y = p % 8, 1, p % 8
            while y != 1:
                y = (y * x) % 8
                f += 1
            if e % f:
                return 0
            a *= math.comb(e // f + 4 // f - 1, 4 // f - 1)
        p += 2
    if n > 1:
        x, f, y = n % 8, 1, n % 8
        while y != 1:
            y = (y * x) % 8
            f += 1
        if 1 % f:
            return 0
        a *= math.comb(1 // f + 4 // f - 1, 4 // f - 1)
    return a


route3 = 1 + 8 * math.fsum(a_K(N) * k0(math.sqrt(N))
                           for N in range(2, 40001, 2) if a_K(N)) / T
print('   route 3  norm spectrum 8*a_K(N)*K_0(sqrt N) to N=40000             : %.15f'
      % route3)
spread = max(route1, route2, route3) - min(route1, route2, route3)
check(spread < 1e-12, 'the three routes agree', 'spread %.2e' % spread)
check(abs(route1 - published) < 5e-13 and abs(route2 - published) < 5e-13
      and abs(route3 - published) < 5e-13,
      'all three reproduce the %d displayed digits TOTO published'
      % len(m14.group(1).split('.')[1]),
      'published %.12f' % published)
ser = max(abs(k0(x) - k0_series(x)) / k0_series(x) for x in (0.5, 1.0, math.sqrt(2), 2.0))
check(ser < 1e-13, "this script's two own K_0 algorithms agree where both are sound",
      'max relative difference %.2e over x <= 2' % ser)
try:
    from scipy.special import k0 as _spk0            # optional, never required
    d = max(abs(k0(x) - float(_spk0(x))) / float(_spk0(x))
            for x in (math.sqrt(2), 2.0, 5.0, math.sqrt(34), 11.9, 12.1, 40.0, 141.0))
    check(d < 1e-12, 'this script\'s own K_0 agrees with scipy where scipy exists',
          'max relative difference %.2e' % d)
except ImportError:
    print('[ -- ] scipy absent; the K_0 cross-check is NOT AVAILABLE, not passed')
print()

# ---------------------------------------- 4. R15's multiplicity law, widened
print("4. R15's law r(N) = 8*a_K(N) -- widened from TOTO's cap 2000 to 20000")
CAP = 20000
L = math.isqrt(math.isqrt(9 * CAP))          # A < 3 sqrt(N) => k_i^2 < 3 sqrt(CAP)
h = Counter()
edge_min = None
for a, b, c, d in product(range(-L, L + 1), repeat=4):
    if (a + b + c + d) % 2:
        continue
    A = a * a + b * b + c * c + d * d
    if not A:
        continue
    B = a * (b - d) + c * (b + d)
    if 3 * B == 2 * A:                        # the excluded |z|/|z'| = lambda^2 edge
        N = A * A - 2 * B * B
        if edge_min is None or N < edge_min[0]:
            edge_min = (N, (a, b, c, d), A, B)
    if B < 0 or 3 * B >= 2 * A:
        continue
    N = A * A - 2 * B * B
    if N <= CAP:
        h[N] += 1
bad = [(N, h[N], 8 * a_K(N)) for N in range(1, CAP + 1) if h[N] != 8 * a_K(N)]
check(len(h) > 900 and sum(h.values()) > 40000,
      'the enumeration is not vacuous',
      '%d nonzero classes, %d representatives, box radius %d, %d lattice points enumerated'
      % (len(h), sum(h.values()), L, (2 * L + 1) ** 4))
check(not bad, 'every norm class to %d matches 8*a_K(N)' % CAP,
      'mismatches: %d' % len(bad) + ('' if not bad else ' first %s' % (bad[:3],)))
check(edge_min is not None and edge_min[0] == 4,
      "the excluded 2A = 3B edge is attained in the even lattice, so the strict "
      "inequality is load-bearing",
      'smallest such N = %s at k = %s (A=%d, B=%d)'
      % (edge_min[0], edge_min[1], edge_min[2], edge_min[3]) if edge_min else 'none found')
print()

# -------------------------------------- 5. R14's alias bound: valid, and how loose
print("5. R14's alias bound |f_m - M| <= 1250/(14^m - 1) -- validity, then conservatism")
NODES = 2048
vals = [f_at(h12, T * i / NODES) for i in range(NODES)]
cl = []
for l in range(0, 7):
    re_ = math.fsum(v * math.cos(-2 * math.pi * l * i / NODES) for i, v in enumerate(vals)) / NODES
    im_ = math.fsum(v * math.sin(-2 * math.pi * l * i / NODES) for i, v in enumerate(vals)) / NODES
    cl.append(math.hypot(re_, im_))
worst = max(cl[l] / (625 * 14.0 ** -l) for l in range(7))
check(worst < 1.0, "no measured |c_l| exceeds R14's certified 625*14^-l",
      'worst ratio measured/certified = %.3e at l<=6' % worst)
rate = (cl[5] / cl[1]) ** 0.25
check(rate < 1 / 50.0,
      'the measured decay is faster than one fourteenth per mode, so the bound is '
      'conservative rather than tight',
      'measured 1/%.0f per mode over l=1..5 against the certified 1/14' % (1 / rate))


def C_strip(theta):
    """sup|f| on |Im s| <= theta by R14's own chain, with theta left free."""
    a = math.cos(2 * theta) / LAM
    return math.inf if a <= 0 else (1 + math.sqrt(math.pi / a)) ** 4


def alias(theta, m):
    q = math.exp(-2 * math.pi * theta / T) ** m
    return math.inf if q >= 1 else 2 * C_strip(theta) * q / (1 - q)


import cmath


def f_cplx(h, s):
    t, ti = cmath.exp(2 * s), cmath.exp(-2 * s)
    return sum(c * cmath.exp(-((A + B * S2) * t + (A - B * S2) * ti) / 2)
               for (A, B), c in h.items())


h9 = forms(9)
viol = []
sup_line = []
for frac in (0.5, 0.732, 0.959):
    th = frac * math.pi / 4
    mx = max(abs(f_cplx(h9, complex(T * i / 200, th))) for i in range(200))
    sup_line.append('theta=%.3f*pi/4: sup|f|=%.3f vs C=%.4g' % (frac, mx, C_strip(th)))
    if mx > C_strip(th):
        viol.append((th, mx, C_strip(th)))
check(not viol, 'the strip bound this script re-derives is not violated by measurement',
      '; '.join(sup_line))
print('   m   R14 published      same chain at pi/8   optimised over theta     at theta/(pi/4)')
gains = {}
for m in (1, 2, 4, 8, 12):
    pub = 1250 / (14 ** m - 1)
    best = min(((alias(1e-6 + (math.pi / 4 - 2e-6) * i / 4000, m),
                 1e-6 + (math.pi / 4 - 2e-6) * i / 4000) for i in range(1, 4000)),
               key=lambda t: t[0])
    gains[m] = pub / best[0]
    print('  %3d  %.6e      %.6e         %.6e     %.3f'
          % (m, pub, alias(math.pi / 8, m), best[0], best[1] / (math.pi / 4)))
check(gains[8] > 1e6 and gains[12] > 1e9,
      'leaving theta free sharpens the same proof chain by orders at m = 8 and 12',
      'gain x%.3g at m=8, x%.3g at m=12' % (gains[8], gains[12]))
check(min(alias(1e-6 + (math.pi / 4 - 2e-6) * i / 4000, 8) for i in range(1, 4000)) < 1e-14,
      'the sharpened bound certifies that the m=8 phase bias is below double '
      'precision, which is why a correct run must display zero spread')
print()

# ------------------------- 6. what R14's certificate does not bind, measured here
print("6. R14's orbit-Bessel mean -- the round's second expression for M -- under mutation")
import shutil
import tempfile

ANCHORS = [
    ('B2 orbit edge admitted (>0 becomes >=0)',
     'if a and b>=0 and sign(16*a-24*b,12*a-18*b)>0:',
     'if a and b>=0 and sign(16*a-24*b,12*a-18*b)>=0:'),
    ('B3 pre-truncation phase folding removed', 'x=x%1;x=min(x,1-x)', 'x=x%1'),
    ('B4 Bessel argument displaced by one', 'fsum(c*k0(sqrt(a)) for a,c in hh.items())',
     'fsum(c*k0(sqrt(a)+1) for a,c in hh.items())'),
]
src = NEEDED['R14.py'].read_text(encoding='utf-8')
unbound = []
for label, old, new in ANCHORS:
    if src.count(old) != 1:
        unverified('arm %r anchors on text occurring %d times in R14/probe.py, not once'
                   % (label, src.count(old)))
    tmp = tempfile.mkdtemp(prefix='claude-rev-r14-')
    try:
        dest = Path(tmp) / 'R14'
        shutil.copytree(NEEDED['R14.py'].parent, dest,
                        ignore=shutil.ignore_patterns('__pycache__'))
        (dest / 'probe.py').write_text(src.replace(old, new), encoding='utf-8')
        q = subprocess.run([sys.executable, '-I', '-B', 'probe.py'], cwd=str(dest),
                           capture_output=True, text=True, timeout=900)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    got = re.findall(r'orbit box 8 representatives (\d+) norm classes \d+ mean proxy ([0-9.]+)',
                     q.stdout)
    spreads = re.findall(r'^(8|12) (\S+) ', q.stdout, flags=re.M)
    detail = ('orbit box 8: %s reps, mean %s' % (got[0][0], got[0][1])) if got else 'no orbit line'
    if spreads:
        detail += '; m=8,12 spreads %s' % ','.join(v for _, v in spreads)
    print('   exit %d  %-42s %s' % (q.returncode, label, detail))
    if q.returncode == 0 and got:
        unbound.append((label, float(got[0][1])))
check(any(abs(v - published) / published > 0.10 for _, v in unbound),
      "R14's probe exits 0 while its orbit-Bessel mean is displaced by more than a tenth",
      ', '.join('%s -> %.12f' % (lbl.split()[0], v) for lbl, v in unbound))
print()

# ------------------------------------------------------------------- verdict
print('checks failed: %d' % len(FAILS))
for f in FAILS:
    print('  FAILED: ' + f)
print('RESULT=' + ('CLEAN' if not FAILS else 'FLAGGED'))
sys.exit(1 if FAILS else 0)
