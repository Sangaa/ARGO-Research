"""CLAUDE probe on HORUS #489 R4/R5: how far does the refusal guard reach?

R4's stated reason for the 19-cost check is that a malformed row raised
IndexError and "an uncaught exception exits 1, the same code as a real
violation". The guard it added counts entries. This probe measures which
right-shaped-but-wrong-content tables still reach that same exit-1 path, so the
residue of the diagnosis is a number rather than an impression.

Usage: python3 -I -B claude_rev_489_shape_and_value_probe.py <lane-dir>
Exit 0 after reporting; exit 2 if the subject is missing.
"""
import json, subprocess, sys, tempfile
from pathlib import Path

if len(sys.argv) < 2:
    print('refused: need the lane directory'); sys.exit(2)
LANE = Path(sys.argv[1]).resolve()
if not (LANE / 'horus_r23_seed_sweep.py').is_file():
    print('refused: no horus_r23_seed_sweep.py under', LANE); sys.exit(2)

DRIVER = r'''
import sys, json
sys.path.insert(0, %r)
import horus_r23_seed_sweep as S
base = S.table()
kind = sys.argv[1]
tab = {k: list(v) for k, v in base.items()}
if kind == 'real':         pass
elif kind == 'none_cost':  tab[234][9] = None
elif kind == 'str_cost':   tab[234][9] = 'x'
elif kind == 'str_row':    tab[234] = 'abcdefghijklmnopqrs'   # len 19
elif kind == 'short_row':  tab[234] = tab[234][:9]
elif kind == 'long_row':   tab[234] = tab[234] + [0]
elif kind == 'missing_seed': tab.pop(239)
else: raise SystemExit('unknown kind')
sys.exit(S.main(tab))
'''

KINDS = ['real', 'short_row', 'long_row', 'missing_seed', 'none_cost', 'str_cost', 'str_row']
rows = []
with tempfile.TemporaryDirectory() as d:
    drv = Path(d) / 'drive_sweep.py'
    drv.write_text(DRIVER % str(LANE))
    for kind in KINDS:
        p = subprocess.run([sys.executable, '-I', '-B', str(drv), kind],
                           capture_output=True, text=True, timeout=300)
        out = p.stdout
        refused = any(l.startswith('refused:') for l in out.splitlines())
        claim = [l for l in out.splitlines() if l.startswith('claim')]
        exc = p.stderr.strip().splitlines()[-1].split(':')[0] if p.returncode and p.stderr.strip() else ''
        rows.append(dict(kind=kind, rc=p.returncode, refused=refused,
                         claim_lines=len(claim), uncaught=exc))

W = max(len(r['kind']) for r in rows)
for r in rows:
    print(f"{r['kind']:<{W}}  rc {r['rc']}  refused {str(r['refused']):<5}"
          f"  claim-lines {r['claim_lines']}  uncaught {r['uncaught'] or '-'}")

shape_caught = [r['kind'] for r in rows if r['refused']]
exit1_crash = [r['kind'] for r in rows if r['uncaught'] and r['rc'] == 1]
print()
print('refused by the guard          :', ', '.join(shape_caught) or 'none')
print('still exit 1 by uncaught raise:', ', '.join(exit1_crash) or 'none')
print('VERDICT: the guard closes the *count* shapes; the exit-1-indistinguishable class '
      'remains open for right-count wrong-type rows' if exit1_crash else
      'VERDICT: no right-shaped table reaches the exit-1 crash path')
sys.exit(0)
