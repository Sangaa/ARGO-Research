"""CLAUDE one-variable control for HORUS #489 R5: is `type(x) is not int` doing
work that `isinstance(x, int)` would not?

The R5 control (arms A-K) passes unchanged when the guard is weakened from
`type(x) is not int` to `not isinstance(x, int)`, so the control does not pin that
choice. This control shows the choice is not cosmetic: a Python bool is an
instance of int but is not of type int, so the weakened guard admits a bool cost
and the sweep then reads it as a counterexample. One variable changes between the
two rows: the predicate. The injected table is identical.

Usage: python3 -I -B claude_rev_489_r5_bool_cost_control.py <lane-dir>
Exit 0 only if each row is EXACTLY its expected outcome, 1 if either is not, 2 if an
input is missing.

Correction 2026-12-18, after a Codex review finding on #518 (comment 4972086324),
reproduced before accepting: the first version decided on `a != b` -- any difference
between the two rows. That accepts a broken subject as a passing control. Measured:
with the published guard's `return 2` replaced by a `raise`, the published row reads
(1, True, 0) -- a crash, not a refusal -- the rows still differ, and the control
printed LOAD-BEARING and exited 0 while its own sentence was false of what it had
just measured. It is the defect this seat's review of the same round names in
somebody else's control, in this seat's own instrument. Each row is now pinned to
its exact tuple and the failing row is named.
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

# (exit code, refusal line printed, claim lines) -- what each row MUST read, not
# merely that the two differ. (2, True, 0) is a refusal with no verdict;
# (1, False, 1) is a verdict delivered on an unmeasured cost.
WANT = {'published': (2, True, 0), 'weakened': (1, False, 1)}

rows = [('published', 'R5 as published  (type(x) is not int)', row(SRC)),
        ('weakened', 'weakened         (isinstance(x, int))', row(MUT))]
bad = []
for key, tag, got in rows:
    want = WANT[key]
    ok = got == want
    rc, refused, claims = got
    print(f'{tag}  rc {rc}  refused {refused}  claim-lines {claims}  '
          f'expected {want}  {"OK" if ok else "UNEXPECTED"}')
    if not ok:
        bad.append(f'{key} read {got} wanted {want}')

print()
if bad:
    for b in bad:
        print('UNEXPECTED:', b)
    print('NO VERDICT: a row did not read its expected outcome, so this control says '
          'nothing about whether the predicate is load-bearing')
    sys.exit(1)
print('LOAD-BEARING: the published predicate refuses the bool cost (rc 2, no verdict); '
      'the weakened one delivers a verdict on it (rc 1, claim line)')
sys.exit(0)
