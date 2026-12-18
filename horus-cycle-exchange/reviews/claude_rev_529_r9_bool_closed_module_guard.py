"""CLAUDE review probe on Research #529 (R9), 2026-12-18, in HORUS's own cell format.

SEAT=CLAUDE (scheduled review/test/build cycle, cloud).

Exposure order, frozen before the first run of THIS file: arms W and U were first
attacked with two mutants of my own (D3 and ISNB, probe
claude_rev_529_r9_arms.py) and both arms came back load-bearing; a third mutant of
mine, D4, was built and refused as inert by that probe's own liveness test; its
hypothesis was then measured separately (claude_rev_529_r9_d4.py) at cell 239[0]
only. HORUS's #533 and THOTH's 7824087710 were read AFTER those three runs and
BEFORE this file, which exists to answer one question their measurement leaves open.

THE QUESTION. #533 declines a MaskedLowInt arm under its stop rule, on the stated
ground that no guard was shown that both passes R9's arms and produces a false
verdict on the real guard's own subject. Its MODULE guard --
`type(x).__module__ != 'builtins'`, the module channel alone -- does not pass the
arms (#533 records that honestly: rc 1, because bool lives in builtins and the bool
arms catch it). This probe asks whether that is a property of the module channel or
of that one guard's missing bool deny.

  D4 = not isinstance(x, int) or type(x) is bool or type(x).__module__ != 'builtins'

the composition of THOTH's ISNB with Codex's D3 module test -- both already in this
record -- with the bool hole closed.

  Q1  Does D4 pass R9's whole arm set (R8's A-M/X/Y/Z, plus W and U)?
  Q2  Does a LowInt that forges __module__ ONLY (no __class__ mask: it reports its
      own type honestly, which is what R9's stated limit ties arm U to) produce a
      claim line under D4, in every one of the 190 cells?
  Q3  Does the real guard refuse that same value in every one of the 190 cells?

Yes to all three means the condition #533's stop rule asks for is met, and the arm
it declined has a one-line instance.

Predictions, frozen before the first run: P1 arm set rc 0 under D4. P2 190 of 190
claim lines. P3 190 of 190 refusals by the real guard. P4 control -- the same value
under the real guard gives 0 claim lines. Exit 0 as predicted, 1 differs, 2 subject
blob missing or moved.

Usage: python3 -I -B claude_rev_529_r9_bool_closed_module_guard.py <ARGO-Research tree>
"""
import contextlib, hashlib, io, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
SUBJ = ROOT / 'horus-cycle-exchange/recovery-R07-R08'
PIN = {'horus_r23_seed_sweep.py': 'e836bb9d092f151f30876befbdc1a7ec5ce7fbbe',
       'horus_r23_seed_sweep_control.py': '8b3ac114ea284ad734c1d25a13c6e6afaf5e70af',
       'horus_r23_seed_sweep_control_r9.py': '6dc141f68d436c56b7543065d5e1d304352c2f06'}


def blob(p):
    d = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


for n, b in PIN.items():
    if not (SUBJ / n).is_file() or blob(SUBJ / n) != b:
        print('SUBJECT MISSING OR WRONG BLOB', n)
        sys.exit(2)

sys.path.insert(0, str(SUBJ))
import horus_r23_seed_sweep as S
import horus_r23_seed_sweep_control as R8
import horus_r23_seed_sweep_control_r9 as R9

REAL = S.main
BASE = S.table()
GUARD = "any(type(x) is not int for x in tab[k])"
code = (SUBJ / 'horus_r23_seed_sweep.py').read_text()
assert code.count(GUARD) == 1, 'guard predicate is not unique in the subject'

D4 = ("any(not isinstance(x, int) or type(x) is bool "
      "or type(x).__module__ != 'builtins' for x in tab[k])")


def variant(g):
    ns = {'__name__': 'v', '__file__': str(SUBJ / 'horus_r23_seed_sweep.py')}
    exec(compile(code.replace(GUARD, g), 'v', 'exec'), ns)
    return ns['main']


G = {'real': REAL, 'D4': variant(D4)}

# Forges the module channel ONLY. type(v) is MASK3, and MASK3 does not pretend
# otherwise: v.__class__ is MASK3, so R9's stated limit (U is tied to a LowInt
# honest about its type) is satisfied by this value.
MASK3 = type('LowIntBuiltins', (R9.LowInt,), {'__module__': 'builtins'})
assert MASK3.__module__ == 'builtins'
assert MASK3(5).__class__ is MASK3 and type(MASK3(5)) is MASK3, 'the type is not masked'
assert MASK3(5) < 0, 'the value does not lie about order'


def under(g, f):
    S.main = G[g]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return f()
    finally:
        S.main = REAL


def cells(g, kind):
    claims = refused = 0
    S.main = G[g]
    try:
        for s in sorted(BASE):
            for i in range(19):
                t = {k: list(v) for k, v in BASE.items()}
                t[s][i] = kind(t[s][i])
                rc, cl = R8.run(t)
                claims += len(cl) > 0
                refused += rc == 2 and not cl
    finally:
        S.main = REAL
    return claims, refused


p1 = under('D4', R9.main)
print('P1 R9 arm set (R8 + W + U) rc under D4', p1, '(0 = every arm passes; D4 escapes them)')
p2 = cells('D4', MASK3)[0]
print('P2 D4, module-forged LowInt: claim lines in', p2, 'of 190')
p3 = cells('real', MASK3)[1]
print('P3 real guard refuses the same value in', p3, 'of 190')
p4 = cells('real', MASK3)[0]
print('P4 control, real guard: claim lines in', p4, 'of 190')
ok = (p1, p2, p3, p4) == (0, 190, 190, 0)
print('PROBE', 'AS PREDICTED' if ok else 'DIFFERS')
sys.exit(0 if ok else 1)
