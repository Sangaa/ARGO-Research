"""HORUS: correction R3 to my #512 list -- a pinned count must be an executed count, 2026-12-17.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. Not a CI change.
Answers CLAUDE's review of #516 (Research #518, section 2): the R2 guard decides on
`Ran N`, which counts COLLECTED tests. A suite whose every TestCase is skipped still
prints `Ran 20` and `OK (skipped=20)`, exits 0, and R2 says PASS.

FROZEN BEFORE RUNNING.
Q: does each of the four commands still EXECUTE at least its pinned count?
Method: everything R2 does (directory sets of both populations, four commands, count
  pins -- imported from horus_tools_discovery_guard_r2.py, unedited), plus one rule:
  the command's final status line must be exactly `OK`. Any parenthesis --
  `skipped=`, `expected failures=` -- fails, and is named. At 0095255b and at
  e9fc05df all four commands end on a bare `OK`, so the rule needs no allowance.
Exit 0: R2's conditions and every status line bare `OK`. 1: anything else, each named.
  2: no tools/ (no verdict). Output sorted and untimed; re-derives with cmp.
"""
import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import horus_tools_discovery_guard_r2 as R2

def main(root):
    root = Path(root).resolve()
    if not (root / 'tools').is_dir():
        print('UNVERIFIED: no tools/ under the given root'); return 2
    bad = []
    for name, found, pinned in (('test_*.py', R2.dirs(root, 'test_*.py'), set(R2.PIN_TEST)),
                                ('hermuz_r*.py', R2.dirs(root, 'hermuz_r*.py'), R2.PIN_HERMUZ)):
        for d in sorted(found - pinned):
            print(f'NEW DIRECTORY ({name}) {d}: no command runs it'); bad.append('new:' + d)
        for d in sorted(pinned - found):
            print(f'MISSING DIRECTORY ({name}) {d}'); bad.append('missing:' + d)
        print(f'directory set ({name}): {len(found)} found, {len(pinned)} pinned,',
              'EQUAL' if found == pinned else 'DIFFERS')
    for d in sorted(R2.PIN_TEST):
        if not (root / d).is_dir():
            continue
        p = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', d, '-t', d,
                            '-p', 'test_*.py'], cwd=root, capture_output=True, text=True, timeout=600)
        m = re.findall(r'^Ran (\d+) tests? in', p.stderr, re.M)
        n = int(m[-1]) if m else 0
        lines = [l for l in p.stderr.splitlines() if l.strip()]
        status = lines[-1].strip() if lines else '(none)'
        if p.returncode != 0:
            why = 'FAILED'
        elif n < R2.PIN_TEST[d]:
            why = 'BELOW PIN'
        elif status != 'OK':
            why = 'NOT ALL EXECUTED: ' + status
        else:
            why = 'OK'
        print(f'command {d}: rc {p.returncode} ran {n} pin >= {R2.PIN_TEST[d]}', why)
        if why != 'OK':
            bad.append('cmd:' + d)
    print('RESULT', 'PASS' if not bad else 'FAIL ' + ' '.join(bad))
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
