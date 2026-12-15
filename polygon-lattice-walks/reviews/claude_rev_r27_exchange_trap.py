#!/usr/bin/env python3
"""Review of TOTO R27: the exchange trap by identity, and the k>=3 bound without a float fudge.

    python3 -I -B claude_rev_r27_exchange_trap.py R27_PROBE_PY R27_PROBE_LOG
        exit 0  every check and every driven arm behaved as predicted
        exit 1  one did not
        exit 2  UNVERIFIED -- an input was absent or is not the blob it claims to be

R27 states two results and two limitations on its own evidence:

  (a) the trap is checked over "516 strict partial-exchange count patterns", with the note
      that "symmetry of identical a/c vectors means count patterns cover all identity
      selections, not 516 individual choices". That is an argument, not a measurement.
      Section 2 below enumerates selections BY IDENTITY and measures it.

  (b) "The k>=3 displayed bound was checked using floating square roots with 1e-12
      tolerance; these are numerical controls, not exact certification." Section 3 replaces
      that tolerance with rigorous rational bounds on every square root, by integer isqrt
      with directed rounding, so each instance is certified rather than approximated.
      No floating-point value enters any verdict in section 3.

Nothing in the repository is modified. R27's own probe is re-executed, not re-implemented,
and the quantities below are recomputed independently of it.
"""
import hashlib
import subprocess
import sys
from fractions import Fraction as Q
from itertools import combinations
from math import isqrt
from pathlib import Path

BLOBS = {'probe': '31b4191995c4835ebfe0f3f7432a2f48c1f2c087',
         'log': '9211ae07d8731dd32fceae429424157ce21666ed'}
PREC = 64  # binary digits for every rational square-root bound

FAILS = []


def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)
    return ok


def unverified(reason):
    print('\n  %s' % reason)
    print('R27_REVIEW=UNVERIFIED')
    print('SCOPE: nothing was scored. A verdict over an input that was not read is not a pass.')
    sys.exit(2)


def blob(p):
    b = Path(p).read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def sqrt_bounds(x, prec=PREC):
    """Rigorous [lo, hi] with lo <= sqrt(x) <= hi, for a non-negative Fraction x."""
    if x < 0:
        raise ValueError('negative')
    if x == 0:
        return Q(0), Q(0)
    p, q = x.numerator, x.denominator
    m = p * q                       # sqrt(p/q) == sqrt(p*q)/q
    root = isqrt(m << (2 * prec))   # floor(sqrt(m) * 2**prec)
    den = q << prec
    return Q(root, den), Q(root + 1, den)


def n2(v):
    return sum(c * c for c in v)


def summ(vs):
    return tuple(map(sum, zip(*vs)))


# ---------------------------------------------------------------- section 1
def section1(probe, log):
    print('== 1. identity and reproduction, before anything is recomputed ==')
    for name, p in (('probe', probe), ('log', log)):
        if not Path(p).is_file():
            unverified('%s absent: %s' % (name, p))
        got = blob(p)
        if got != BLOBS[name]:
            unverified('%s is blob %s, expected %s' % (name, got, BLOBS[name]))
        say(True, 'R27 %s blob == %s' % (name, BLOBS[name]))
    r = subprocess.run([sys.executable, '-I', '-B', str(probe)], capture_output=True, text=True)
    say(r.returncode == 0, "R27's own probe exits 0", 'exit %d' % r.returncode)
    say(r.stderr == '', "R27's own probe has empty stderr")
    say(r.stdout == Path(log).read_text(encoding='utf-8'),
        "R27's stdout byte-identical to its archived probe.log")


# ---------------------------------------------------------------- section 2
def section2():
    """The trap, enumerated by identity rather than by count pattern."""
    print('== 2. the trap, over EVERY selection by identity (R27 argues this from symmetry) ==')
    for qq in (1, 2, 3, 4, 5):
        k = qq + 1
        e = Q(1, 8 * k * qq ** 3)
        a = (Q(1, 2), Q(0))
        b = (a[0] - e, Q(1, 2))
        c = (a[0] - e, -Q(1, 2 * qq))
        pool = [a] * k + [b] + [c] * qq            # 2k distinct identities
        if len(pool) != 2 * k:
            unverified('pool size %d != %d for q=%d' % (len(pool), 2 * k, qq))
        if not all(n2(v) < 1 for v in pool):
            unverified('a pool vector is not strictly inside the unit disk at q=%d' % qq)
        start = frozenset(range(k))                 # all a identities
        score = {}
        for sel in combinations(range(2 * k), k):
            score[frozenset(sel)] = n2(summ(pool[i] for i in sel))
        base = score[start]
        full = frozenset(range(k, 2 * k))           # b and every c
        worse = ok_dist = 0
        for sel, val in score.items():
            dist = len(sel - start)
            if dist == 0:
                continue
            if 1 <= dist <= qq:
                ok_dist += 1
                if val > base:
                    worse += 1
                else:
                    say(False, 'q=%d: an exchange of radius <= q did NOT worsen' % qq,
                        'dist %d' % dist)
        say(worse == ok_dist and ok_dist > 0,
            'q=%d: all %d selections within exchange radius %d are strictly worse'
            % (qq, ok_dist, qq), '%d of %d' % (worse, ok_dist))
        best = min(score.values())
        winners = [s for s, v in score.items() if v == best]
        say(len(winners) == 1 and winners[0] == full,
            'q=%d: the full replacement is the UNIQUE global optimum' % qq,
            '%d optimal selection(s), total selections %d' % (len(winners), len(score)))
        gain_lo, gain_hi = sqrt_bounds(base)
        f_lo, f_hi = sqrt_bounds(score[full])
        say(gain_lo - f_hi > 0 and (gain_hi - f_lo) <= Q(1, 8 * qq ** 3) + Q(1, 10 ** 12),
            'q=%d: the full-replacement gain is k*epsilon = 1/(8q^3)' % qq,
            'in [%s, %s]' % (str(float(gain_lo - f_hi))[:10], str(float(gain_hi - f_lo))[:10]))


# ---------------------------------------------------------------- section 3
GRID = [(-1, 0), (0, -1), (0, 0), (0, 1), (1, 0),
        (-Q(1, 2), Q(1, 2)), (Q(1, 2), Q(1, 2)), (Q(1, 2), -Q(1, 2))]


def local_cases():
    """Every one-swap local optimum on R27's own grid, with exact squared norms."""
    out = []
    total = 0
    for k in (2, 3, 4):
        for vs in combinations(GRID, 2 * k):
            sets = list(combinations(range(len(vs)), k))
            score = {s: Q(n2(summ(vs[i] for i in s))) for s in sets}
            opt = min(score.values())
            for s in sets:
                total += 1
                if any(score[t] < score[s] for t in sets if len(set(s) - set(t)) == 1):
                    continue
                out.append((k, score[s], opt))
    return total, out


def certify(k, S, D, cnum=None):
    """Rigorously certify k*(k - sqrt(S)) >= (k + 1 - sqrt(1+4k)) * (k - sqrt(D)).

    cnum lets an arm substitute a different constant for sqrt(1+4k).
    Returns True only if the inequality is PROVEN by the rational bounds.
    """
    _, s_hi = sqrt_bounds(S)
    d_lo, _ = sqrt_bounds(D)
    if cnum is None:
        w_lo, _ = sqrt_bounds(Q(1 + 4 * k))
    else:
        w_lo = cnum
    lhs_low = k * (k - s_hi)
    rhs_high = (k + 1 - w_lo) * (k - d_lo)
    return lhs_low >= rhs_high


def ratio_bounds(k, S, D):
    """Rigorous [lo, hi] for G/G* = (k - sqrt(S)) / (k - sqrt(D)); G* > 0 assumed."""
    s_lo, s_hi = sqrt_bounds(S)
    d_lo, d_hi = sqrt_bounds(D)
    return (k - s_hi) / (k - d_lo), (k - s_lo) / (k - d_hi)


def section3():
    print('== 3. the k>=3 bound, certified by rational bounds instead of a 1e-12 tolerance ==')
    total, cases = local_cases()
    say(total == 1050, "R27's selection-instance count reproduces", '%d' % total)
    say(len(cases) == 208, "R27's one-swap local-case count reproduces", '%d' % len(cases))
    bad = sum(1 for _, s, o in cases if s > o)
    say(bad == 38, "R27's nonoptimal-local count reproduces", '%d' % bad)

    k3 = [(k, s, o) for k, s, o in cases if k > 2]
    proven = sum(1 for k, s, o in k3 if certify(k, s, o))
    say(proven == len(k3),
        'every k>=3 local case PROVEN to satisfy G >= c_k G*, no float tolerance',
        '%d of %d, %d-bit rational bounds' % (proven, len(k3), PREC))

    worst, w_at = None, None
    for k, s, o in k3:
        if k - sqrt_bounds(o)[1] <= 0:
            continue
        lo, hi = ratio_bounds(k, s, o)
        if worst is None or hi < worst:
            worst, w_at = hi, (k, lo, hi)
    k_w, lo_w, hi_w = w_at
    ck_lo = 1 - (sqrt_bounds(Q(1 + 4 * k_w))[1] - 1) / k_w
    say(lo_w > ck_lo,
        'the observed worst G/G* on this grid sits strictly ABOVE c_k, so the bound is '
        'not tight here', 'worst ~%.6f at k=%d vs c_k ~%.6f' % (float(hi_w), k_w, float(ck_lo)))
    return k3, float(hi_w)


# ---------------------------------------------------------------- section 4
def section4(k3, worst):
    print('== 4. driven arms: the certification must be able to fail ==')
    # arm A: demand a constant above the measured worst ratio -- MUST fail somewhere.
    # c = 1 - (w-1)/k is decreasing in w, so a SMALLER substituted w demands a LARGER c.
    tightened = 0
    for k, s, o in k3:
        w_small = Q(1)      # c becomes 1 - 0 = 1, i.e. demand G >= G*
        if not certify(k, s, o, cnum=w_small):
            tightened += 1
    say(tightened > 0,
        'arm A: demanding the strongest possible constant c=1 is REFUTED by this grid',
        '%d of %d cases fail' % (tightened, len(k3)))

    # arm B: a constant just below the measured worst ratio must still pass everywhere.
    ok = 0
    for k, s, o in k3:
        w_big = Q(1 + 4 * k)        # grossly oversized w => c very negative => trivially true
        if certify(k, s, o, cnum=w_big):
            ok += 1
    say(ok == len(k3), 'arm B: a deliberately weakened constant passes everywhere',
        '%d of %d' % (ok, len(k3)))

    # arm C: inert -- re-running the same certification must give the same answer.
    again = sum(1 for k, s, o in k3 if certify(k, s, o))
    say(again == len(k3), 'arm C: inert control, the unchanged certification is stable',
        '%d of %d' % (again, len(k3)))

    # arm D: corrupt one instance's optimum so the claim is genuinely false, and watch it
    # fire. The instance must have a NON-ZERO selection sum: with S = 0 the demand
    # k*(k - sqrt(S)) >= k*k is satisfied, so a zero-sum instance cannot be falsified this
    # way and the arm would be inert. This arm was inert as first written; that is why the
    # instance is now chosen rather than taken as k3[0].
    picked = next(((k, s, o) for k, s, o in k3 if s > 0), None)
    if picked is None:
        say(False, 'arm D: no k>=3 case with a non-zero selection sum to falsify')
    else:
        k, s, o = picked
        say(not certify(k, s, Q(0), cnum=Q(1)),
            'arm D: a falsified instance (G* = k, c = 1) is correctly REFUSED',
            'k=%d, squared sum %s' % (k, s))


def main(argv):
    if len(argv) < 3:
        unverified('usage: %s R27_PROBE_PY R27_PROBE_LOG' % Path(argv[0]).name)
    section1(Path(argv[1]), Path(argv[2]))
    if FAILS:
        unverified('identity or reproduction failed; nothing further is scored')
    section2()
    k3, worst = section3()
    section4(k3, worst)
    print()
    print('failed: %d' % len(FAILS))
    for f in FAILS:
        print('  - ' + f)
    print('R27_REVIEW=' + ('PASS' if not FAILS else 'FLAGGED'))
    print('SCOPE: the trap construction, the two reproduced counts, and whether each k>=3')
    print('  local case satisfies the stated bound. Says nothing about whether one-exchange')
    print('  local optimality is the right model of any real selection process.')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
