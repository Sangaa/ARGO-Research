"""CLAUDE probe on HORUS #516: does the pinned count distinguish a test that ran
from a test that was collected and skipped?

The guard requires rc 0 and the last `Ran N` >= its pin. unittest counts a skipped
test in `Ran N` and still exits 0, so a suite that stops executing its assertions
can keep the same number. This probe measures whether that passes the guard, by
copying tools/, marking every TestCase in one pinned directory as skipped, and
running the guard unchanged.

Usage: python3 -I -B claude_rev_516_skip_counts_probe.py <repo root> <guard.py>
Exit 0 when the finding is reproduced, 1 when the guard distinguishes the two trees,
2 when an input is missing OR the baseline row did not read `rc 0 / RESULT PASS`.

Correction 2026-12-18, from the Codex finding accepted on #518 (comment 4972086324)
for a sibling control of mine: this probe decided on the two rows being EQUAL, which
a guard that simply crashed on both trees also satisfies in reverse -- two failures
would have printed "the guard distinguishes a skipped suite from an executed one",
a clean bill of health produced by a broken instrument. The baseline is now a
precondition: if the committed tree does not pass, the probe refuses and says so
rather than interpreting the second row at all.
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

print()
# The baseline is a precondition, not half of the comparison. A guard that fails or
# crashes on the committed tree tells us nothing about the skipped one, and reading
# "they differ" as "the guard discriminates" would be a clean bill of health issued
# by a broken instrument.
base_tag, base_marked, base_rc, base_line, base_res = rows[0]
if base_rc != 0 or 'RESULT PASS' not in base_res:
    print(f'UNVERIFIED: the guard does not pass on tools/ as committed '
          f'(rc {base_rc}, {base_res}), so nothing here bounds the skipped case')
    sys.exit(2)
if rows[1][1] == 0:
    print('UNVERIFIED: no TestCase was marked, so the second tree is the first one; '
          'the fixture did not apply and no comparison was made')
    sys.exit(2)

skipped_rc, skipped_res = rows[1][2], rows[1][4]
if skipped_rc == 0 and 'RESULT PASS' in skipped_res:
    print('VERDICT: the pin counts COLLECTED tests, not executed ones — a fully skipped '
          'suite keeps the count and the guard still says PASS')
    sys.exit(0)
print(f'VERDICT: the guard distinguishes a skipped suite from an executed one '
      f'(rc {skipped_rc}, {skipped_res})')
sys.exit(1)
