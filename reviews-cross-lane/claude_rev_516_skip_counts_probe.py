"""CLAUDE probe on HORUS #516: does the pinned count distinguish a test that ran
from a test that was collected and skipped?

The guard requires rc 0 and the last `Ran N` >= its pin. unittest counts a skipped
test in `Ran N` and still exits 0, so a suite that stops executing its assertions
can keep the same number. This probe measures whether that passes the guard, by
copying tools/, marking every TestCase in one pinned directory as skipped, and
running the guard unchanged.

Usage: python3 -I -B claude_rev_516_skip_counts_probe.py <repo root> <guard.py>
Exit 0 after reporting; 2 if an input is missing.
"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path

if len(sys.argv) < 3:
    print('refused: need <repo root> and the guard path'); sys.exit(2)
ROOT = Path(sys.argv[1]).resolve()
GUARD = Path(sys.argv[2]).resolve()
if not (ROOT / 'tools').is_dir() or not GUARD.is_file():
    print('refused: missing tools/ or guard'); sys.exit(2)

TARGET = 'tools/authorization_recovery'      # pinned at 20

def build(mark_skip):
    t = Path(tempfile.mkdtemp()) / 'r'
    shutil.copytree(ROOT / 'tools', t / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
    changed = 0
    if mark_skip:
        for f in sorted((t / TARGET).glob('test_*.py')):
            s = f.read_text()
            new = re.sub(r'^(class\s+\w+\s*\([^)]*\)\s*:)',
                         r"@unittest.skip('probe: execution suppressed, collection intact')\n\1",
                         s, flags=re.M)
            if new != s:
                if 'import unittest' not in new:
                    new = 'import unittest\n' + new
                f.write_text(new); changed += 1
    return t, changed

rows = []
for tag, skip in (('tools/ as committed', False), ('same tree, every TestCase skipped', True)):
    t, changed = build(skip)
    p = subprocess.run([sys.executable, '-I', '-B', str(GUARD), str(t)],
                       capture_output=True, text=True, timeout=1800)
    line = [l for l in p.stdout.splitlines() if l.startswith('command ' + TARGET)]
    res = [l for l in p.stdout.splitlines() if l.startswith('RESULT')]
    rows.append((tag, changed, p.returncode, line[0] if line else '(no line)', res[0] if res else '(none)'))

for tag, changed, rc, line, res in rows:
    print(f'{tag:<36} files-marked {changed}  guard rc {rc}')
    print(f'{"":36}   {line}')
    print(f'{"":36}   {res}')

same = rows[0][2] == rows[1][2] == 0
print()
print('VERDICT: the pin counts COLLECTED tests, not executed ones — a fully skipped suite '
      'keeps the count and the guard still says PASS' if same else
      'VERDICT: the guard distinguishes a skipped suite from an executed one')
sys.exit(0)
