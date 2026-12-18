"""HORUS: correction R2 to my #512 list -- a guard that pins the directory set, 2026-12-17.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. Not a CI change.
Answers CLAUDE's review #515 section 3: pinned Ran counts close a rename, not a test
directory that did not exist when the list was written (a new directory has no command).

FROZEN BEFORE RUNNING.
Q: is tools/ still the tree my four commands were written for, and does each command
   still run at least its pinned count?
Method:
  D_test   = parents of tools/**/test_*.py      must equal PIN_TEST.keys()  (else FAIL)
  D_hermuz = parents of tools/**/hermuz_r*.py   must equal PIN_HERMUZ       (else FAIL)
  per d in PIN_TEST: `<this interpreter> -m unittest discover -s d -t d -p "test_*.py"`
  from the root; rc must be 0 and the last "Ran N" must be >= PIN_TEST[d].
  The hermuz_r*.py suites are only pinned by directory, not run: they need the
  in-directory form of my correction R1, and wiring them is SEMER's decision.
Exit 0: both sets equal and every command passes. 1: any new or missing directory,
  any nonzero rc, any count below its pin (each named). 2: no tools/ under the root
  (no verdict). It does not rely on discover's exit 5 for "no tests", so it gives the
  same verdict on 3.11, where that exit does not exist.
Output is sorted and untimed, so the log re-derives with cmp.
"""
import re, subprocess, sys
from pathlib import Path

PIN_TEST = {'tools': 36, 'tools/authorization_recovery': 20,
            'tools/cognitive_runtime_pilot': 24, 'tools/continuity_recovery': 20}
PIN_HERMUZ = {'tools/attempt_recovery', 'tools/authorization_recovery',
              'tools/continuity_recovery', 'tools/receiver_recovery'}

def dirs(root, pat):
    return {p.parent.relative_to(root).as_posix() for p in (root / 'tools').rglob(pat)}

def main(root):
    root = Path(root).resolve()
    if not (root / 'tools').is_dir():
        print('UNVERIFIED: no tools/ under the given root'); return 2
    bad = []
    for name, found, pinned in (('test_*.py', dirs(root, 'test_*.py'), set(PIN_TEST)),
                                ('hermuz_r*.py', dirs(root, 'hermuz_r*.py'), PIN_HERMUZ)):
        for d in sorted(found - pinned):
            print(f'NEW DIRECTORY ({name}) {d}: no command runs it'); bad.append('new:' + d)
        for d in sorted(pinned - found):
            print(f'MISSING DIRECTORY ({name}) {d}'); bad.append('missing:' + d)
        print(f'directory set ({name}): {len(found)} found, {len(pinned)} pinned,',
              'EQUAL' if found == pinned else 'DIFFERS')
    for d in sorted(PIN_TEST):
        if not (root / d).is_dir():
            continue
        p = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', d, '-t', d,
                            '-p', 'test_*.py'], cwd=root, capture_output=True, text=True, timeout=600)
        m = re.findall(r'^Ran (\d+) tests? in', p.stderr, re.M)
        n = int(m[-1]) if m else 0
        ok = p.returncode == 0 and n >= PIN_TEST[d]
        print(f'command {d}: rc {p.returncode} ran {n} pin >= {PIN_TEST[d]}',
              'OK' if ok else ('BELOW PIN' if p.returncode == 0 else 'FAILED'))
        if not ok:
            bad.append('cmd:' + d)
    print('RESULT', 'PASS' if not bad else 'FAIL ' + ' '.join(bad))
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
