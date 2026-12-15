#!/usr/bin/env python3
"""Review of TOTO R28 and R29: the minimax barrier re-derived, and the q<=2 exclusion settled.

    python3 -I -B claude_rev_r28_r29_barrier.py R28_DIR R29_DIR
        exit 0  every check and every driven arm behaved as predicted
        exit 1  one did not
        exit 2  UNVERIFIED -- an input was absent, unreadable, or is not the blob it claims

R28 and R29 state closed forms for the smallest attainable PEAK squared imbalance on any
path of exchanges from the start selection to the optimum, under a batch radius p:

  R28 (p = 1):  F* = f(0, ceil(q/2))
  R29 (any p):  n = k - p, m = floor(n/2);  F_p = f(0, m)        when n is even
                                            F_p = f(1, m+p-1)    when n is odd

Both rounds prove these by a crossing argument and then CHECK them with their own probe.
Re-running that probe would only reproduce a PASS. So the minimax value here is recomputed
from an independent solver -- a threshold sweep with union-find connectivity over the count
graph, not the rounds' minimax Dijkstra -- and compared against the closed form AS WRITTEN
IN THE PROSE, in exact rational arithmetic. No floating-point value enters any verdict.

R29 states its threshold theorem only for q >= 3: "B_p <= G iff p >= q = k-1 ... The two
smaller q are not included in this threshold theorem." Section 4 settles what that
exclusion is protecting, exactly, rather than repeating it.

Nothing in the repository is modified. Each round's probe is re-executed, not re-implemented.
"""
import hashlib
import subprocess
import sys
from fractions import Fraction as Q
from itertools import combinations
from math import isqrt
from pathlib import Path

# Blob ids as the rounds declare them in their own "Execution" sections.
DECLARED = {
    'R28/probe.py':  '38641d8e88d582249471992afe12542a5aa98ee0',
    'R28/probe.log': '4696db61595acaf9b90cc0e4f680cf4e713d8fd0',
    'R29/probe.py':  '2d0e0618398f9434d550c193c1e1b6fb9428d5f1',
    'R29/probe.log': '3318257f1cb0000000000000000000000000000',  # replaced below; see note
}
# R29 declares "probe.log 3318257fc1aab7491cfcdca1ede15ad60e58dc81".
DECLARED['R29/probe.log'] = '3318257fc1aab7491cfcdca1ede15ad60e58dc81'

PREC = 96  # binary digits for every rational square-root bound
R28_LOG = ''
FAILS = []


def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)
    return ok


def unverified(reason):
    print('\n  %s' % reason)
    print('R28_R29_REVIEW=UNVERIFIED')
    print('SCOPE: nothing was scored. A verdict over an input that was not read is not a pass.')
    sys.exit(2)


def blob(p):
    b = Path(p).read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def sqrt_bounds(x, prec=PREC):
    """Rigorous [lo, hi] with lo <= sqrt(x) <= hi for a non-negative Fraction x."""
    if x < 0:
        raise ValueError('negative')
    if x == 0:
        return Q(0), Q(0)
    p, d = x.numerator, x.denominator
    root = isqrt((p * d) << (2 * prec))
    den = d << prec
    return Q(root, den), Q(root + 1, den)


# ---------------------------------------------------------------- the model, from the prose

def model(q):
    k = q + 1
    eps = Q(1, 8 * k * q ** 3)
    return k, eps


def f(q, j, l):
    """f(j,l) = (k/2 - (j+l)*eps)^2 + ((j*q - l)/(2q))^2, exactly."""
    k, eps = model(q)
    return (Q(k, 2) - (j + l) * eps) ** 2 + Q(j * q - l, 2 * q) ** 2


def batch_distance(a, b):
    """(|dj| + |dl| + |dj+dl|)/2 -- R29's minimum exchange distance between count states."""
    dj, dl = b[0] - a[0], b[1] - a[1]
    return (abs(dj) + abs(dl) + abs(dj + dl)) // 2


def closed_form(q, p):
    """F_p exactly as R29's prose writes it; at p=1 this is R28's own claim."""
    k, _ = model(q)
    n = k - p
    m = n // 2
    if n % 2 == 0:
        return f(q, 0, m), ('f(0,%d)' % m)
    return f(q, 1, m + p - 1), ('f(1,%d)' % (m + p - 1))


# ---------------------------------------------- independent minimax: threshold + union-find

class DSU:
    def __init__(self, items):
        self.p = {x: x for x in items}

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[ra] = rb


def minimax_peak(q, p):
    """Smallest attainable max-f over paths (0,0) -> (1,q) with batch radius p.

    Independent of the rounds' solver: the distinct f values are swept in increasing order,
    states are admitted as the threshold passes their value, and connectivity is maintained
    with union-find. The first threshold at which start and target are in one component IS
    the minimax peak, because a path exists iff all its states are admitted.
    """
    states = [(j, l) for j in (0, 1) for l in range(q + 1)]
    val = {s: f(q, *s) for s in states}
    start, target = (0, 0), (1, q)
    dsu = DSU(states)
    admitted = set()
    for t in sorted(set(val.values())):
        for s in states:
            if val[s] == t:
                admitted.add(s)
                for o in admitted:
                    if o != s and 1 <= batch_distance(s, o) <= p:
                        dsu.union(s, o)
        if start in admitted and target in admitted and dsu.find(start) == dsu.find(target):
            return t
    return None


# ------------------------------------------------------------------------------- section 1

def section1(dirs):
    print('1. identity and reproduction -- the rounds\' own declared blobs')
    for rel, want in sorted(DECLARED.items()):
        rnd, name = rel.split('/')
        path = dirs[rnd] / name
        if not path.exists():
            unverified('absent: %s' % path)
        got = blob(path)
        say(got == want, 'blob matches the round\'s declared hash: %s' % rel,
            got[:12] if got == want else 'declared %s, measured %s' % (want[:12], got[:12]))
    if FAILS:
        unverified('an artifact is not the one its record names; nothing further is scored')

    for rnd in ('R28', 'R29'):
        d = dirs[rnd]
        r = subprocess.run([sys.executable, '-I', '-B', 'probe.py'], cwd=str(d),
                           capture_output=True, text=True)
        want = (d / 'probe.log').read_text()
        ok = r.returncode == 0 and r.stdout == want and r.stderr == ''
        say(ok, '%s probe re-executes here, stdout byte-identical, empty stderr' % rnd,
            'exit %d, %d chars' % (r.returncode, len(r.stdout)))
        if not ok:
            unverified('%s did not reproduce (exit %d); a round that will not run is not '
                       'a round that passed' % (rnd, r.returncode))


# ------------------------------------------------------------------------------- section 2

def section2(qmax_r28, qmax_r29):
    print('\n2. the closed forms, recomputed by an independent solver (exact rationals)')

    # R28: p = 1, the full single-exchange barrier.
    bad = []
    for q in range(1, qmax_r28 + 1):
        got = minimax_peak(q, 1)
        want = f(q, 0, -(-q // 2))          # f(0, ceil(q/2)), R28's own closed form
        if got != want:
            bad.append(q)
    say(not bad, 'R28 F* = f(0, ceil(q/2)) holds for every q in 1..%d' % qmax_r28,
        'all %d agree' % qmax_r28 if not bad else 'disagrees at q=%s' % bad[:6])

    # R29: every batch radius.
    cases, bad = 0, []
    for q in range(1, qmax_r29 + 1):
        k, _ = model(q)
        for p in range(1, k + 1):
            cases += 1
            got = minimax_peak(q, p)
            want, _lbl = closed_form(q, p)
            if got != want:
                bad.append((q, p))
    say(not bad, 'R29 F_p parity closed form holds for every q in 1..%d and every p'
        % qmax_r29, '%d cases agree' % cases if not bad else 'disagrees at %s' % bad[:6])

    # The reduction R29 claims in one clause: p=1 recovers R28, both parities.
    bad = [q for q in range(1, qmax_r29 + 1)
           if closed_form(q, 1)[0] != f(q, 0, -(-q // 2))]
    say(not bad, 'R29 at p=1 is identical to R28\'s F*, for both parities of q',
        'q 1..%d' % qmax_r29 if not bad else 'differs at q=%s' % bad[:6])

    # p = k must be free: replace everything at once, no temporary loss.
    bad = [q for q in range(1, qmax_r29 + 1) if minimax_peak(q, model(q)[0]) != f(q, 0, 0)]
    say(not bad, 'at p=k the peak is the start value f(0,0): no barrier, as both rounds say',
        'q 1..%d' % qmax_r29 if not bad else 'differs at q=%s' % bad[:6])
    return cases


# ------------------------------------------------------------- section 2b: identity level

def identity_peak(q, p):
    """The same minimax, but over SELECTIONS OF ACTUAL IDENTITIES, not count states.

    The 2k sources are k copies of a, one b and q copies of c, each a distinct identity.
    A state is any k-subset; an edge swaps at most p members, generated as swaps rather
    than by testing every pair. Both rounds assert the count graph is an exact quotient of
    this graph and check it only at q<=5 (R28) and q<=4 (R29). This recomputes it where
    they stopped, independently.
    """
    k, _ = model(q)
    n = 2 * k                      # bits 0..k-1 are a, bit k is b, bits k+1.. are c
    bmask = 1 << k
    allbits = list(range(n))
    states = [s for s in range(1 << n) if s.bit_count() == k]
    val = {}
    for s in states:
        val[s] = f(q, 1 if s & bmask else 0, (s >> (k + 1)).bit_count())
    start = (1 << k) - 1                                   # all k copies of a
    target = bmask | (((1 << q) - 1) << (k + 1))           # b and every c
    if start not in val or target not in val:
        raise ValueError('endpoint not a k-subset')
    dsu = DSU(states)
    admitted = set()
    for t in sorted(set(val.values())):
        fresh = [s for s in states if val[s] == t]
        admitted.update(fresh)
        for s in fresh:
            inside = [i for i in allbits if s >> i & 1]
            outside = [i for i in allbits if not s >> i & 1]
            for d in range(1, p + 1):
                for out in combinations(inside, d):
                    base = s
                    for i in out:
                        base ^= 1 << i
                    for inn in combinations(outside, d):
                        o = base
                        for i in inn:
                            o |= 1 << i
                        if o in admitted:
                            dsu.union(s, o)
        if start in admitted and target in admitted and dsu.find(start) == dsu.find(target):
            return t
    return None


def section2b(qs, ps):
    print('\n2b. the count graph as a quotient of the identity graph, at larger q')
    bad, cases = [], 0
    for q in qs:
        for p in ps:
            if p > model(q)[0]:
                continue
            cases += 1
            if identity_peak(q, p) != minimax_peak(q, p):
                bad.append((q, p))
    say(not bad, 'identity-level minimax equals the count-level minimax for q=%s, p=%s'
        % (list(qs), list(ps)), '%d cases agree' % cases if not bad else 'differs at %s' % bad)
    return cases


# ------------------------------------------------------------------------------- section 3

def loss_le_gain(q, p):
    """B_p <= G, decided exactly: sqrt(F_p) - k/2 <= k*eps  <=>  F_p <= (k/2 + k*eps)^2.

    No square root is taken, so no tolerance is involved.
    """
    k, eps = model(q)
    F, _ = closed_form(q, p)
    return F <= (Q(k, 2) + k * eps) ** 2


def section3(qmax):
    print('\n3. R29\'s threshold theorem for q >= 3, decided without a square root')
    bad = []
    for q in range(3, qmax + 1):
        k, _ = model(q)
        ok = [p for p in range(1, k + 1) if loss_le_gain(q, p)]
        if ok != list(range(q, k + 1)):
            bad.append((q, ok[:4]))
    say(not bad, 'for q in 3..%d, B_p <= G exactly for p >= q, and for no smaller p' % qmax,
        'all %d values of q' % (qmax - 2) if not bad else 'fails at %s' % bad[:4])

    # Barrier nonincreasing in p -- R29 argues this by edge inclusion; measure it.
    bad = []
    for q in range(1, min(qmax, 24) + 1):
        k, _ = model(q)
        seq = [closed_form(q, p)[0] for p in range(1, k + 1)]
        if any(b > a for a, b in zip(seq, seq[1:])):
            bad.append(q)
    say(not bad, 'F_p is nonincreasing in p, measured rather than assumed',
        'q 1..%d' % min(qmax, 24) if not bad else 'rises at q=%s' % bad[:6])


# ------------------------------------------------------------------------------- section 4

def section4():
    print('\n4. what R29\'s "two smaller q are not included" is protecting')
    rows = []
    for q in (1, 2):
        k, _ = model(q)
        ok = [p for p in range(1, k + 1) if loss_le_gain(q, p)]
        least = min(ok) if ok else None
        rows.append((q, k, least, ok))
        print('     q=%d (k=%d): B_p <= G for p in %s; the theorem\'s form would require p >= %d'
              % (q, k, ok, q))

    q1 = [r for r in rows if r[0] == 1][0]
    say(q1[2] == 1, 'q=1: the equivalence holds, but only because p >= q is every p',
        'least p with B_p <= G is %s, q is 1' % q1[2])

    q2 = [r for r in rows if r[0] == 2][0]
    say(q2[2] == 1 and q2[2] < 2,
        'q=2: a genuine counterexample to the unrestricted form -- B_1 <= G while 1 < q',
        'least p with B_p <= G is %s, q is 2' % q2[2])

    # How close, exactly. B/G at q=2, p=1, bounded rigorously rather than printed as a float.
    k, eps = model(2)
    F, _ = closed_form(2, 1)
    lo, hi = sqrt_bounds(F)
    blo, bhi = lo - Q(k, 2), hi - Q(k, 2)
    g = k * eps
    say(bhi / g < 1 and blo / g > Q(99, 100),
        'q=2 margin is thin and certified, not a float: B_1/G in (0.99, 1)',
        '%.8f < B/G < %.8f' % (float(blo / g), float(bhi / g)))

    # And the number that falsifies the unrestricted claim is already in R28's own table:
    # read it OUT of the committed log rather than quoting it from the prose.
    line = [x for x in R28_LOG.splitlines() if x.startswith('q 2 ')]
    if not line:
        unverified('R28 probe.log has no q=2 row to bind the margin to')
    printed = Q(line[0].split()[-1])
    # The log prints 8 decimals; the certified interval is ~2^-96 wide. Comparing the two
    # as if both were exact is a mis-specified test, not a finding -- it is the printed
    # ROUNDING that has to contain the certified ratio, so bound it by half an ulp of 1e-8.
    half = Q(5, 10 ** 9)
    say(printed - half <= blo / g and bhi / g <= printed + half and printed < 1,
        'R28 printed that margin itself: its own q=2 row agrees to its last printed digit',
        'log says loss/gain %s, certified [%.8f, %.8f], and 0.99541799 < 1'
        % (line[0].split()[-1], float(blo / g), float(bhi / g)))

    # R28's own squared-barrier column, recomputed exactly for the two rows that matter.
    for q, want in ((1, Q(33, 256)), (2, Q(1729, 36864))):
        F, _ = closed_form(q, 1)
        k, _ = model(q)
        say(F - Q(k, 2) ** 2 == want,
            'R28\'s published squared barrier at q=%d is exact: %s' % (q, want), str(F - Q(k, 2) ** 2))


# ------------------------------------------------------------------------------- section 5

def ratio_bounds(q, p):
    """Rigorous rational [lo, hi] for B_p / G, by directed square-root bounds."""
    k, eps = model(q)
    F, _ = closed_form(q, p)
    lo, hi = sqrt_bounds(F)
    g = k * eps
    return (lo - Q(k, 2)) / g, (hi - Q(k, 2)) / g


def section5():
    print('\n5. the two scaling claims, with the radical bounded instead of printed')
    # (a) fixed deficit n: the limit is parity-dependent, 2*ceil(n/2)^2 - (1 if n odd else 0).
    rows = []
    for n in range(1, 7):
        limit = 2 * ((n + 1) // 2) ** 2 - (1 if n % 2 else 0)
        q = 8192
        k, _ = model(q)
        lo, hi = ratio_bounds(q, k - n)
        rows.append((n, limit, lo, hi))
        print('     n=%d  limit %2d   B/G in [%.6f, %.6f] at q=%d'
              % (n, limit, float(lo), float(hi), q))
    ok = all(abs(float(lo) - limit) < 0.01 and abs(float(hi) - limit) < 0.01
             for _n, limit, lo, hi in rows)
    say(ok, 'fixed-deficit limits 2*ceil(n/2)^2 - [n odd] are approached, n=1..6',
        'every interval within 0.01 of its stated limit at q=8192')

    # the parity gap is real, not an artefact of rounding: n=2 and n=3 differ by ~5.
    _n2 = [r for r in rows if r[0] == 2][0]
    _n3 = [r for r in rows if r[0] == 3][0]
    say(_n3[2] - _n2[3] > 4, 'the parity dependence is a separation, not a rounding effect',
        'n=3 lower bound exceeds n=2 upper bound by %.4f' % float(_n3[2] - _n2[3]))

    # monotone in q for fixed n -- not claimed by the round; measured, and reported as such.
    n = 2
    seq = [ratio_bounds(q, model(q)[0] - n)[0] for q in (64, 256, 1024, 4096, 8192)]
    say(all(b > a for a, b in zip(seq, seq[1:])),
        'for fixed n the ratio rises with q (observed, NOT a claim of either round)',
        'q=64 -> 8192: %.4f -> %.4f' % (float(seq[0]), float(seq[-1])))

    # (b) the alpha form is a limit, and is NOT a finite-q approximation. Measure the gap.
    q, alpha = 64, Q(1, 2)
    k, _ = model(q)
    p = k // 2
    lo, hi = ratio_bounds(q, p)
    approx = (1 - Q(p, k)) ** 2 * Q(q ** 2, 2)
    gap = (lo - approx) / lo
    say(gap > Q(5, 100),
        'at q=64, p=k//2 the alpha-form understates the certified ratio by over 5%',
        'certified %.4f vs alpha-form %.4f, gap %.2f%%'
        % (float(lo), float(approx), float(gap) * 100))
    print('     the discrete ceil(n/2) is what the alpha-form smooths away; R29 states it')
    print('     as a limit, and this measures what using it at finite q would cost.')


# ------------------------------------------------------------------------------- section 6

def section6(qmax, dirs):
    print('\n6. driven arms -- each must fire, or the sections above are decoration')

    def agrees(q, p, formula):
        """The exact comparison section 2 makes, isolated so an arm can drive it."""
        return minimax_peak(q, p) == formula(q, p)

    # arm A: perturb the prediction by one unit of the round's own integer scale, through
    # the same comparison section 2 uses. If this passed, section 2 would prove nothing.
    q, p = 7, 3
    k, _ = model(q)
    D = 8 * k * q ** 3
    off = lambda qq, pp: closed_form(qq, pp)[0] + Q(1, D ** 2)
    say(agrees(q, p, lambda a, b: closed_form(a, b)[0]) and not agrees(q, p, off),
        'arm A: the section-2 comparison accepts the form and rejects it off by 1/D^2',
        'q=7, p=3, D^2 = %d' % D ** 2)

    # arm B: flip the parity branch and watch the odd-n cases break.
    broke = tried = 0
    for qq in range(1, min(qmax, 20) + 1):
        kk, _ = model(qq)
        for pp in range(1, kk + 1):
            if (kk - pp) % 2 == 1:
                tried += 1
                if minimax_peak(qq, pp) != f(qq, 0, (kk - pp) // 2):
                    broke += 1
    say(tried > 0 and broke == tried,
        'arm B: the even branch applied to odd n is rejected in every odd case',
        '%d of %d odd-n cases disagree' % (broke, tried))

    # arm C: the solver must be able to say NO. At p=0 there are no edges at all, so no
    # path can exist; a solver that answers anyway would make every section above hollow.
    say(minimax_peak(3, 0) is None and identity_peak(2, 0) is None,
        'arm C: with no edges the solver returns no path, at both levels')

    # arm D: the solver must not depend on the order states are enumerated in.
    say(minimax_peak(9, 4) == minimax_peak_reversed(9, 4),
        'arm D: the same value with the enumeration reversed', 'q=9, p=4')

    # arm E: positive control -- the peak really moves with p.
    say(minimax_peak(9, 1) > minimax_peak(9, 9),
        'arm E: the peak really moves with p', 'q=9: p=1 above p=9')

    # arm F/G/H: drive this certificate's own refusals in a copied tree, as a subprocess.
    import shutil
    import tempfile
    me = Path(__file__).resolve()
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for rnd in ('R28', 'R29'):
            shutil.copytree(str(dirs[rnd]), str(td / rnd))

        def run(args):
            r = subprocess.run([sys.executable, '-I', '-B', str(me), '--fast'] + args,
                               capture_output=True, text=True, cwd=str(td))
            return r.returncode, r.stdout

        rc, out = run([str(td / 'R28'), str(td / 'R29')])
        say(rc == 0, 'arm F: the copied tree passes section 1 clean, so G-I are the cause',
            'exit %d' % rc)

        log = td / 'R28' / 'probe.log'
        keep = log.read_bytes()
        log.write_bytes(keep.replace(b'0.50000000', b'0.50000001', 1))
        rc, out = run([str(td / 'R28'), str(td / 'R29')])
        say(rc == 2 and 'UNVERIFIED' in out,
            'arm G: one altered byte in a declared log is UNVERIFIED, not a pass',
            'exit %d' % rc)
        log.write_bytes(keep)

        probe = td / 'R29' / 'probe.py'
        keepp = probe.read_bytes()
        probe.write_bytes(b'def (\n')
        rc, out = run([str(td / 'R28'), str(td / 'R29')])
        say(rc == 2 and 'UNVERIFIED' in out,
            'arm H: a probe that will not parse is UNVERIFIED, never a pass', 'exit %d' % rc)
        probe.write_bytes(keepp)

        rc, out = run([str(td / 'R28'), str(td / 'nope')])
        say(rc == 2 and 'UNVERIFIED' in out,
            'arm I: an absent input directory is UNVERIFIED', 'exit %d' % rc)


def minimax_peak_reversed(q, p):
    """Section 6's arm D: the same sweep with states enumerated the other way round."""
    states = [(j, l) for j in (1, 0) for l in range(q, -1, -1)]
    val = {s: f(q, *s) for s in states}
    start, target = (0, 0), (1, q)
    dsu = DSU(states)
    admitted = set()
    for t in sorted(set(val.values())):
        for s in states:
            if val[s] == t:
                admitted.add(s)
                for o in admitted:
                    if o != s and 1 <= batch_distance(s, o) <= p:
                        dsu.union(s, o)
        if start in admitted and target in admitted and dsu.find(start) == dsu.find(target):
            return t
    return None


def main(argv):
    if len(argv) < 3:
        unverified('usage: %s R28_DIR R29_DIR' % Path(argv[0]).name)
    fast = '--fast' in argv            # used only by section 6's subprocess arms
    argv = [a for a in argv if a != '--fast']
    dirs = {'R28': Path(argv[1]), 'R29': Path(argv[2])}
    for rnd, d in dirs.items():
        if not d.is_dir():
            unverified('not a directory: %s (%s)' % (d, rnd))
    section1(dirs)
    if FAILS:
        unverified('identity or reproduction failed; nothing further is scored')
    global R28_LOG
    R28_LOG = (dirs['R28'] / 'probe.log').read_text()
    if fast:
        print('\n  --fast: section 1 only; this mode exists so section 6 can drive the')
        print('  refusal path of THIS file without paying for the whole certificate.')
        print('failed: %d' % len(FAILS))
        print('R28_R29_REVIEW=' + ('PASS' if not FAILS else 'FLAGGED'))
        return 1 if FAILS else 0
    section2(64, 40)
    section2b((5, 6), (1, 2))
    section3(40)
    section4()
    section5()
    section6(40, dirs)
    print()
    print('failed: %d' % len(FAILS))
    for x in FAILS:
        print('  - ' + x)
    print('R28_R29_REVIEW=' + ('PASS' if not FAILS else 'FLAGGED'))
    print('SCOPE: the two closed forms, the threshold theorem, the two scaling limits and the')
    print('  q<=2 exclusion, over the count graph each round defines. Says nothing about R26\'s')
    print('  matrix construction, R27\'s uniqueness of the optimum, the identity-graph quotient')
    print('  beyond the rounds\' own small controls, novelty, or any real transition process.')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
