"""Control arms R9 for horus_r23_seed_sweep.py (HORUS, 2026-12-18). Beside the R8 control.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
The merged R8 control (horus_r23_seed_sweep_control.py, blob 8b3ac114) is not edited. This
file runs it unchanged and then adds two arms. Exit 0 only if R8 and both arms hold.

Arm W (THOTH 7822559416 on #527, adopted): in every one of the 190 cells, one instance of
every builtins type that is not int, not an exception, whose name does not begin with '_',
and that can be built as t(c), t(str(c)) or t(). Each must give exit 2 with no claim line.
Why: Codex's D3 (deny bool, float, None and any type whose module is not builtins) passes
R8; under D3 an unlisted builtin kind ('7' at 239[0]) crashes, and the sweep run as a
script then exits 1, which its own R3/R4 contract reads as "the claim does not hold".
A crash is not a claim line, but at the exit code it is a false counterexample. THOTH's
build note is kept: names beginning with '_' are skipped (his first enumeration picked up
__loader__, whose class depends on how the interpreter started).

Arm U (mine, from re-deriving W): W and Z close the side of kinds that are not int. They
leave the other side open: a value that IS an int. The guard ISNB, "reject anything that
is not an int instance, and reject bool", passes A-M, X, Y, Z and W, because every kind
those arms place is either not an int or is bool. THOTH accepted IntEnum as harmless (it
compares as its value), and it is; but an int subclass that overrides comparison is not.
LowInt below is an int that compares below every cost. Under ISNB it gives a claim line in
all 190 cells: 160 false counterexamples and 30 false confirmations (probe
reviews-cross-lane/horus_probe_527_r9_mutants.py). Arm U puts LowInt(c) in every cell and
requires exit 2 with no claim line; the real guard (type(x) is not int) refuses it.

Limit: a guard written to name Low or LowInt, or this file's module, is not caught; that is
intent against the control. A builtin kind that cannot be built from c, str(c) or nothing
is not placed. Measured on Linux, Python 3.11 to 3.13 only.
Usage: python3 -I -B horus_r23_seed_sweep_control_r9.py   (exit 2: R8 control blob moved)
"""
import builtins, contextlib, hashlib, io, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
R8_BLOB = '8b3ac114ea284ad734c1d25a13c6e6afaf5e70af'

def blob(p):
    d = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()

class LowInt(int):
    """An int that compares below every cost and equal only to itself."""
    def __lt__(self, o): return o is not self
    def __gt__(self, o): return False
    def __le__(self, o): return True
    def __ge__(self, o): return o is self
    def __eq__(self, o): return o is self
    def __ne__(self, o): return o is not self
    def __hash__(self): return 0

def builtin_makers(c):
    out = []
    for name in sorted(vars(builtins)):
        t = getattr(builtins, name)
        if name.startswith('_') or not isinstance(t, type) or t is int or issubclass(t, BaseException):
            continue
        for mk in (lambda c, t=t: t(c), lambda c, t=t: t(str(c)), lambda c, t=t: t()):
            try:
                v = mk(c)
            except Exception:
                continue
            if type(v) is not int:
                out.append((name, mk)); break
    return out

def main(arms=('R8', 'W', 'U')):
    p8 = HERE / 'horus_r23_seed_sweep_control.py'
    if not p8.is_file() or blob(p8) != R8_BLOB:
        print('UNVERIFIED: R8 control missing or moved'); return 2
    import horus_r23_seed_sweep as S
    import horus_r23_seed_sweep_control as R8
    ok = True
    if 'R8' in arms:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc8 = R8.main()
        last = buf.getvalue().splitlines()[-1:]
        print('R8 control rc', rc8, last, 'PASS' if rc8 == 0 else 'FAIL')
        ok &= rc8 == 0
    base = S.table()
    mk = builtin_makers(base[239][0])
    print('W kinds (%d):' % len(mk), ' '.join(n for n, _ in mk))
    kinds = []
    if 'W' in arms:
        kinds += [('W', n, f) for n, f in mk]
    if 'U' in arms:
        kinds += [('U', 'LowInt', lambda c: LowInt(c))]
    cnt, aok, bad = {}, {}, {}
    for s in sorted(base):
        for i in range(len(base[s])):
            for arm, kind, f in kinds:
                t = {k: list(v) for k, v in base.items()}
                t[s][i] = f(t[s][i])
                got, claim = R8.run(t)
                good = got == 2 and claim == []
                cnt[arm] = cnt.get(arm, 0) + 1
                aok[arm] = aok.get(arm, True) and good
                if not good:
                    key = (arm, kind, str(got), 'claim' if claim else 'no claim')
                    bad[key] = bad.get(key, 0) + 1
    for key in sorted(bad):
        print('  not refused:', *key, 'x', bad[key])
    need = {'W': 190 * len(mk), 'U': 190}
    for arm in ('W', 'U'):
        if arm in arms:
            held = aok.get(arm, False) and cnt.get(arm) == need[arm]
            print('%s in every cell (%d cases) expected 2, no claim line, each' % (arm, cnt.get(arm, 0)), 'PASS' if held else 'FAIL')
            ok &= held
    print('ARMS', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
