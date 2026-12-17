#!/usr/bin/env python3
"""
Independent verification of TOTO R17 (polygon-lattice-walks).

WHAT THIS IS FOR. R17's certificate is the best-bound in this lane so far -- it
asserts its norm law, its rescaling identity on coordinates, mass conservation
and the pentagon coset -- so re-running it establishes more than usual and still
not the two things the round is actually about. Neither of these is bound by any
assertion in it:

  * the asymptotic collision constants C_10(n) ~ 5 sqrt5/(16 pi^2 n^2) and
    C_5(n) ~ 25 sqrt5/(16 pi^2 n^2), with C_5/C_10 -> 5. The round computes
    n = 1..10, where the ratio has only reached 4.871, and prints it;
  * the profile identity F_I(t;beta) = F_O(t/r2; 5 beta), which the round states
    is "derived exactly" with "no numerical Gaussian profile evaluation in this
    round".

So this script re-derives the norm law from the residue degree instead of
copying R17's case list, drives the walk to n = 26 with an implementation that
shares no code with R17's, and evaluates the profile identity R17 never
evaluated.

A verdict needs something to have been read: if the round directory is not
beside this file, this prints UNVERIFIED and exits 2.

EXIT: 0 all checks passed | 1 at least one [FAIL] | 2 UNVERIFIED.
Standard library only.
"""
import hashlib
import math
import re
import subprocess
import sys
from collections import Counter
from itertools import product
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
S5 = math.sqrt(5)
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
    b = path.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


NEEDED = {
    'R16.md': LANE / 'R16' / 'TOTO_RESEARCH_SPARKS_R16.md',
    'R17.md': LANE / 'R17' / 'TOTO_RESEARCH_SPARKS_R17.md',
    'R17.py': LANE / 'R17' / 'probe.py',
    'R17.log': LANE / 'R17' / 'probe.log',
}
missing = sorted(k for k, p in NEEDED.items() if not p.is_file())
if missing:
    unverified('the subject artifacts are not beside this file: ' + ', '.join(missing)
               + ' (lane resolved to %s)' % LANE)
print('lane: %s' % LANE)
print()

# ------------------------------------------------------------ 1. provenance
print('1. provenance -- recomputed from bytes, matched against what R17 itself quotes')
quoted = set(re.findall(r'\b[0-9a-f]{40}\b', NEEDED['R17.md'].read_text(encoding='utf-8')))
if not quoted:
    unverified('R17 quotes no 40-hex blob, so there is nothing to bind')
for label, path in (('R17 cites the R16 record', NEEDED['R16.md']),
                    ('R17 cites its own probe.py', NEEDED['R17.py']),
                    ('R17 cites its own probe.log', NEEDED['R17.log'])):
    h = blob_sha1(path)
    check(h in quoted, label, h[:16] + (' is quoted' if h in quoted else ' is NOT quoted'))
print()

# --------------------------------------------------------- 2. reproduction
print('2. reproduction')
d = LANE / 'R17'
try:
    p = subprocess.run([sys.executable, '-I', '-B', 'probe.py'], cwd=str(d),
                       capture_output=True, text=True, timeout=1800)
except (OSError, subprocess.TimeoutExpired) as exc:
    unverified('R17 probe could not be executed: %s' % exc)
log = (d / 'probe.log').read_text(encoding='utf-8')
same = p.stdout == log
check(p.returncode == 0 and same and not p.stderr.strip(),
      'R17 probe re-executes to its committed log',
      'exit %d, stdout %s, stderr %d bytes'
      % (p.returncode, 'byte-identical' if same else 'DIFFERS', len(p.stderr)))
print()


# ------------------------------------------------- the ring, built here
def forms(k):
    a, b, c, d = k
    return (2 * sum(x * x for x in k) - (a * b + a * c + a * d + b * c + b * d + c * d),
            a * b + b * c + c * d - a * c - a * d - b * d)


def a_K5(N):
    """Integral ideals of Z[zeta_5] of absolute norm N, from f = ord_5(p) and
    g = 4/f, with 5 totally ramified. Derived here, not copied from R17."""
    n, h, p = N, 1, 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            if p == 5:
                f = g = 1
            else:
                x, f, y = p % 5, 1, p % 5
                while y != 1:
                    y = (y * x) % 5
                    f += 1
                g = 4 // f
            if e % f:
                return 0
            h *= math.comb(e // f + g - 1, g - 1)
        p += 1 if p == 2 else 2
    if n > 1 and n != 5:
        x, f, y = n % 5, 1, n % 5
        while y != 1:
            y = (y * x) % 5
            f += 1
        if 1 % f:
            return 0
        h *= math.comb(1 // f + 4 // f - 1, 4 // f - 1)
    return h


# --------------------------- 3. the norm law and the rescaling, widened 4x
CAP = 10000
print('3. the norm spectrum -- widened from CAP 2500 to %d' % CAP)
L = math.isqrt(math.isqrt(36 * CAP))
Dh, Ph = Counter(), Counter()
for k in product(range(-L, L + 1), repeat=4):
    A, B = forms(k)
    if not A or B < 0 or 3 * B >= A:
        continue
    N = (A * A - 5 * B * B) // 4
    if N <= CAP:
        Dh[N] += 1
        if sum(k) % 5 == 0:
            Ph[N] += 1
badD = [(n, Dh[n], 10 * a_K5(n)) for n in range(1, CAP + 1) if Dh[n] != 10 * a_K5(n)]
badP = [n for n in range(1, CAP + 1)
        if Ph[n] != (Dh[n // 5] if n % 5 == 0 else 0)]
check(len(Dh) > 500 and sum(Dh.values()) > 30000, 'the enumeration is not vacuous',
      'decagon %d classes / %d orbits, pentagon %d / %d, box radius %d, %d points'
      % (len(Dh), sum(Dh.values()), len(Ph), sum(Ph.values()), L, (2 * L + 1) ** 4))
check(not badD, 'r_10(N) = 10*a_K(N) over every N <= %d' % CAP,
      'mismatches %d%s' % (len(badD), '' if not badD else ' first %s' % (badD[:3],)))
check(not badP, 'r_5(5N) = r_10(N), and r_5(N) = 0 when 5 does not divide N',
      'mismatches %d%s' % (len(badP), '' if not badP else ' first %s' % (badP[:3],)))
print()

# -------------------- 4. the asymptotic constants R17 prints but never binds
print("4. the collision asymptotics -- R17's own probe stops at n = 10 and asserts nothing")
P5 = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1), (-1, -1, -1, -1)]
D10 = P5 + [tuple(-x for x in s) for s in P5]
NMAX = 26


def collisions(steps, N):
    """Independent of R17: floats and a running normalisation rather than exact
    rationals over 10**(2n). Mass conservation is asserted, so the float path
    cannot quietly drift."""
    p = {(0, 0, 0, 0): 1.0}
    w = 1.0 / len(steps)
    out = {}
    for n in range(1, N + 1):
        q = {}
        for k, v in p.items():
            v *= w
            for s in steps:
                key = (k[0] + s[0], k[1] + s[1], k[2] + s[2], k[3] + s[3])
                q[key] = q.get(key, 0.0) + v
        p = q
        if abs(math.fsum(p.values()) - 1.0) > 1e-9:
            unverified('the walk lost mass at n = %d, so no asymptotic may be read off it' % n)
        out[n] = math.fsum(v * v for v in p.values())
    return out


cp, cd = collisions(P5, NMAX), collisions(D10, NMAX)
logged = dict((int(m[0]), (m[1], m[2], m[3])) for m in
              re.findall(r'^(\d+) (\S+) (\S+) (\S+)$', log, flags=re.M))
if len(logged) < 10:
    unverified("R17's log does not carry the ten walk rows this check reads")
agree = all(abs(cp[n] - float(logged[n][0])) <= 5e-10 * abs(cp[n])
            and abs(cd[n] - float(logged[n][1])) <= 5e-10 * abs(cd[n])
            for n in range(1, 11))
check(agree, "an independent walk reproduces all ten of R17's committed rows",
      'n = 1..10, including the ratio %s at n = 10' % logged[10][2])
c5 = 25 * S5 / (16 * math.pi ** 2)
c10 = 5 * S5 / (16 * math.pi ** 2)
print('   n    C_5(n)         C_10(n)        C_5/C_10     n^2 C_5/c5   n^2 C_10/c10')
for n in (10, 14, 18, 22, 26):
    print('  %3d   %.6e   %.6e   %.6f     %.6f     %.6f'
          % (n, cp[n], cd[n], cp[n] / cd[n], n * n * cp[n] / c5, n * n * cd[n] / c10))
check(abs(cp[NMAX] / cd[NMAX] - 5.0) < 0.01,
      'the ratio R17 could only show reaching 4.871 does converge on 5',
      'C_5/C_10 = %.6f at n = %d' % (cp[NMAX] / cd[NMAX], NMAX))
# one-term Richardson on n^2 C / c = 1 - a/n, from the last two n
n1, n2 = 22, NMAX
ext5 = (n2 * (n2 * n2 * cp[n2] / c5) - n1 * (n1 * n1 * cp[n1] / c5)) / (n2 - n1)
ext10 = (n2 * (n2 * n2 * cd[n2] / c10) - n1 * (n1 * n1 * cd[n1] / c10)) / (n2 - n1)
check(abs(ext5 - 1) < 3e-3 and abs(ext10 - 1) < 3e-3,
      'both leading constants are confirmed after one Richardson step on the 1/n term',
      'pentagon %.6f, decagon %.6f, against 1' % (ext5, ext10))

# the falsifiable form this review offers in place of a printed figure, driven
# rather than asserted: a FIXED bracket will not do, because the deviation decays
# like 1/n -- so the testable statement is the rate, and a constant wrong by any
# factor leaves the deviation tending to a positive number, which 0.6/n forbids.
NS = (10, 14, 18, 22, 26)


def rate_test(const, series):
    return all(abs(n * n * series[n] / const - 1) <= 0.6 / n for n in NS)


check(rate_test(c10, cd) and rate_test(c5, cp),
      'the rate form |n^2 C/c - 1| <= 0.6/n holds for both constants at n = 10..26',
      'max n*(deviation) = %.3f (decagon), %.3f (pentagon)'
      % (max(n * abs(n * n * cd[n] / c10 - 1) for n in NS),
         max(n * abs(n * n * cp[n] / c5 - 1) for n in NS)))
check(not rate_test(c10 * 1.05, cd) and not rate_test(c10 / 1.05, cd)
      and not rate_test(c10 * 5, cd),
      'and rejects a constant wrong by 5 percent in either direction, and by the '
      'factor five the round is claiming -- so it is a test and not a formality')
print()

# ------------- 5. the profile identity R17 derives and does not evaluate
print("5. F_I(t;beta) = F_O(t/r2; 5 beta) -- stated as derived, never evaluated")
r1sq, r2sq = (5 - S5) / 2, (5 + S5) / 2
check(abs(r1sq * r2sq - 5.0) < 1e-12, 'r1^2 * r2^2 = 5, the norm of rho',
      '%.15f' % (r1sq * r2sq))
r2 = math.sqrt(r2sq)


def F(in_I, t, beta, R):
    tot = []
    for k in product(range(-R, R + 1), repeat=4):
        if in_I and sum(k) % 5:
            continue
        A, B = forms(k)
        tot.append(math.exp(-(beta * t * t * (A + B * S5) / 2 + (A - B * S5) / (2 * t * t)) / 2))
    return math.fsum(tot)


print('     t   beta      F_I(t;beta)        F_O(t/r2;5beta)     rel diff   box')
worst = 0.0
for t, beta in ((1.0, 1.0), (1.3, 0.7), (0.8, 2.0), (1.0, 0.35), (2.0, 0.25)):
    for R in (9, 12):
        a, b = F(True, t, beta, R), F(False, t / r2, 5 * beta, R)
        rel = abs(a - b) / b
        print('  %5.2f %6.2f   %.12e   %.12e   %.2e   %d' % (t, beta, a, b, rel, R))
        if R == 12:
            worst = max(worst, rel)
check(worst < 1e-13, 'the identity holds at every point tried, once the box is wide enough',
      'worst relative difference %.2e at box radius 12; at radius 9 the residual is lattice '
      'truncation and shrinks with the box, not a failure of the identity' % worst)
print()

print('checks failed: %d' % len(FAILS))
for f in FAILS:
    print('  FAILED: ' + f)
print('RESULT=' + ('CLEAN' if not FAILS else 'FLAGGED'))
sys.exit(1 if FAILS else 0)
