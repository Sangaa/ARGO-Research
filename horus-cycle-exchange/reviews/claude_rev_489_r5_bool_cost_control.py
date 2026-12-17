"""CLAUDE one-variable control for HORUS #489 R5: is `type(x) is not int` doing
work that `isinstance(x, int)` would not?

The R5 control (arms A-K) passes unchanged when the guard is weakened from
`type(x) is not int` to `not isinstance(x, int)`, so the control does not pin that
choice. This control shows the choice is not cosmetic: a Python bool is an
instance of int but is not of type int, so the weakened guard admits a bool cost
and the sweep then reads it as a counterexample. One variable changes between the
two rows: the predicate. The injected table is identical.

Usage: python3 -I -B claude_rev_489_r5_bool_cost_control.py <lane-dir>
Exit 0 if the two rows differ in the way described (the predicate is load-bearing),
1 if they agree (the predicate would be interchangeable), 2 if an input is missing.
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

if len(sys.argv) < 2:
    print('refused: need the lane directory holding horus_r23_seed_sweep.py')
    sys.exit(2)
LANE = Path(sys.argv[1]).resolve()
SUBJ = LANE / 'horus_r23_seed_sweep.py'
if not SUBJ.is_file():
    print('refused: no horus_r23_seed_sweep.py under the given directory')
    sys.exit(2)
SRC = SUBJ.read_text()
if 'type(x) is not int' not in SRC:
    print('refused: this is not the R5 sweep; the int predicate is absent')
    sys.exit(2)
MUT = SRC.replace('type(x) is not int', 'not isinstance(x, int)', 1)
if MUT == SRC:
    print('refused: mutation inert')
    sys.exit(2)

DRIVER = ("import sys\n"
          "sys.path.insert(0, '.')\n"
          "import horus_r23_seed_sweep as S\n"
          "tab = {k: list(v) for k, v in S.table().items()}\n"
          "tab[236][9] = True   # bool: isinstance(True, int) is True, type(True) is bool\n"
          "sys.exit(S.main(tab))\n")

def row(src):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for f in LANE.iterdir():
            if f.is_file():
                shutil.copy2(f, d / f.name)
        (d / 'horus_r23_seed_sweep.py').write_text(src)
        (d / 'drive_bool_cost.py').write_text(DRIVER)
        p = subprocess.run([sys.executable, '-I', '-B', 'drive_bool_cost.py'], cwd=d,
                           capture_output=True, text=True, timeout=1800)
        out = p.stdout.splitlines()
        return (p.returncode,
                any(l.startswith('refused') for l in out),
                len([l for l in out if l.startswith('claim')]))

rows = [('R5 as published  (type(x) is not int)', row(SRC)),
        ('weakened         (isinstance(x, int))', row(MUT))]
for tag, (rc, refused, claims) in rows:
    print(f'{tag}  rc {rc}  refused {refused}  claim-lines {claims}')

a, b = rows[0][1], rows[1][1]
differ = a != b
print()
print('LOAD-BEARING: the published predicate refuses the bool cost; the weakened one '
      'returns a verdict on it' if differ else
      'INTERCHANGEABLE: both predicates behave identically on a bool cost')
sys.exit(0 if differ else 1)
