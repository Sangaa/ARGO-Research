#!/usr/bin/env python3
"""HORUS r28 check of THOTH #645 (R16 uniform envelope), steps 1, 3 and 4.
Exact rational arithmetic, standard library only. Frozen before first run:
  S1  of the 16 eps in {0,1}^4, only eps=0 gives equal parities on all six directions   -> expect True
  S3a halving bound p_{2a}(k) <= 2 M_a P(||S_a|| >= ||k||/2), all k, a=1..5             -> expect True
  S3b Hoeffding per coordinate P(|S_a^i| >= x) <= 2 exp(-x^2/(2a)), all x, i, a=1..5     -> expect True
  S4  Gram form Q=|z|^2+|z'|^2 on coefficients: ||k||^2 <= Q <= 3||k||^2, |k_i|<=3     -> expect True
  C1  control: halving bound with the tail at radius ||k|| instead of ||k||/2            -> expect a violation (False)
  C2  control: Hoeffding with exponent x^2/a instead of x^2/(2a)                         -> expect a violation (False)
  C3  (post hoc, added after C2 was seen to be inert) Hoeffding with exponent 2x^2/a  -> expect a violation (False)
  P1  m=1: p_1(0) = 0 (so 'for all n' needs m >= 2 for the ratio p_m(k)/p_m(0))         -> expect True
Revision before any result was seen: the first run (a<=7, m<=14) timed out at 120 s and printed nothing;
the range was cut to a<=5 (m<=10) and the tail made a per-norm table. Expectations unchanged.
C2's frozen expectation was wrong (the control is inert: the walk's per-step coordinate variance is 1/3,
so its tails sit well inside x^2/a). It is left as frozen, so this probe reports DIFFERS on C2 and exits 1.
Exit 0 if every line is as frozen, 1 otherwise.
"""
import itertools, math, sys
from fractions import Fraction as F
from collections import defaultdict

E = [(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1),(-1,0,1,0),(0,-1,0,1)]
STEPS = [s for e in E for s in (e, tuple(-x for x in e))]

def conv(p):
    q = defaultdict(F)
    for x, w in p.items():
        for s in STEPS:
            q[tuple(a + b for a, b in zip(x, s))] += w / 12
    return dict(q)

def n2(k): return sum(x * x for x in k)

laws = {0: {(0,0,0,0): F(1)}}
for m in range(1, 11): laws[m] = conv(laws[m - 1])

res = {}
res['S1'] = [eps for eps in itertools.product((0, 1), repeat=4)
             if len({sum(a * b for a, b in zip(eps, e)) % 2 for e in E}) == 1] == [(0,0,0,0)]

_T = {}
def tail(a, r2):  # P(||S_a||^2 >= r2), from a per-norm table
    if a not in _T:
        byn = defaultdict(F)
        for y, w in laws[a].items(): byn[n2(y)] += w
        _T[a] = sorted(byn.items())
    return sum(w for v, w in _T[a] if v >= r2)

def halving(a, use_full):
    M = max(laws[a].values())
    for k, w in laws[2 * a].items():
        r2 = F(n2(k)) if use_full else F(n2(k), 4)
        if w > 2 * M * tail(a, r2): return False
    return True

res['S3a'] = all(halving(a, False) for a in range(1, 6))
res['C1'] = all(halving(a, True) for a in range(1, 6))

def hoeff(a, div):
    for i in range(4):
        marg = defaultdict(F)
        for y, w in laws[a].items(): marg[abs(y[i])] += w
        for x in range(0, a + 2):
            p = sum(w for v, w in marg.items() if v >= x)
            if float(p) > 2 * math.exp(-x * x / (div * a)) + 1e-12: return False
    return True

res['S3b'] = all(hoeff(a, 2) for a in range(1, 6))
res['C2'] = all(hoeff(a, 1) for a in range(1, 6))
res['C3'] = all(hoeff(a, 0.5) for a in range(1, 6))

c = [complex(math.cos(math.pi * j / 6), math.sin(math.pi * j / 6)) for j in range(4)]
cp = [complex(math.cos(5 * math.pi * j / 6), math.sin(5 * math.pi * j / 6)) for j in range(4)]
ok = True
for k in itertools.product(range(-3, 4), repeat=4):
    if not any(k): continue
    Q = abs(sum(a * b for a, b in zip(k, c))) ** 2 + abs(sum(a * b for a, b in zip(k, cp))) ** 2
    if not (n2(k) - 1e-9 <= Q <= 3 * n2(k) + 1e-9): ok = False
res['S4'] = ok
res['P1'] = laws[1].get((0,0,0,0), F(0)) == 0

FROZEN = {'S1': True, 'S3a': True, 'S3b': True, 'S4': True, 'C1': False, 'C2': False, 'C3': False, 'P1': True}
miss = 0
for key in ['S1', 'S3a', 'S3b', 'S4', 'C1', 'C2', 'C3', 'P1']:
    good = res[key] == FROZEN[key]; miss += not good
    print('%-3s holds=%s frozen=%s %s' % (key, res[key], FROZEN[key], 'AS_FROZEN' if good else 'DIFFERS'))
print('PROBE=%s' % ('ALL_AS_FROZEN' if not miss else 'DIFFERS %d' % miss))
sys.exit(1 if miss else 0)
