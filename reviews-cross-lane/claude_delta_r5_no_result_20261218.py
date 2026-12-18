#!/usr/bin/env python3
"""Reproduce the R5 delta: no arm reaches the NO RESULT branch.

Runs the R5 validator as merged, then again with the branch disabled, and
reports whether the suite noticed. Restores the file either way.

    python3 -I reviews-cross-lane/claude_delta_r5_no_result_20261218.py
"""
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
GUARD = HERE / 'horus_tools_discovery_guard_r5.py'
VALID = HERE / 'horus_tools_discovery_guard_r5_validate.py'
ANCHOR = '        elif res is None:'
DISABLED = '        elif (res is None) and False:'


def run_validator():
    shutil.rmtree(HERE / '__pycache__', ignore_errors=True)
    r = subprocess.run([sys.executable, '-I', '-B', str(VALID)],
                       capture_output=True, text=True, timeout=1700)
    arms = [l for l in r.stdout.splitlines() if l.startswith('ARMS')]
    return r.returncode, (arms[-1] if arms else '(no ARMS line)')


def main() -> int:
    for p in (GUARD, VALID):
        if not p.is_file():
            print('UNVERIFIED: %s is not present' % p.name)
            return 2
    src = GUARD.read_text(encoding='utf-8')
    if ANCHOR not in src:
        print('UNVERIFIED: the R5 branch has moved; anchor %r not found' % ANCHOR)
        return 2

    rc0, arms0 = run_validator()
    print('  R5 as merged               rc=%d  %s' % (rc0, arms0))
    if rc0 != 0:
        print('UNVERIFIED: the suite is red before any change; a delta cannot be '
              'measured against it')
        return 2

    try:
        GUARD.write_text(src.replace(ANCHOR, DISABLED, 1), encoding='utf-8')
        rc1, arms1 = run_validator()
    finally:
        GUARD.write_text(src, encoding='utf-8')
        shutil.rmtree(HERE / '__pycache__', ignore_errors=True)
    print('  NO RESULT branch disabled  rc=%d  %s' % (rc1, arms1))

    # And that the branch is not dead: without it, rc == 0 with no result
    # reaches a subscript on None.
    res, rc = None, 0
    try:
        if rc == 'TIMEOUT':
            crash = None
        elif rc != 0 or res['failures'] or res['errors']:
            crash = None
        else:
            crash = None
    except TypeError as exc:
        crash = type(exc).__name__

    unreached = rc1 == 0
    print('  without the branch, rc=0 and no result raises: %s' % (crash or 'nothing'))
    print('\nRESULT=%s' % ('UNREACHED_BUT_LOAD_BEARING' if unreached and crash
                           else 'COVERED' if not unreached else 'INCONCLUSIVE'))
    print('MEASURED by running the R5 validator as merged and with the branch')
    print('  disabled, restoring it either way. SCOPE: this one branch. An')
    print('  unreached guard is not a defect -- this one is correct and')
    print('  necessary; what it lacks is an arm.')
    return 1 if unreached else 0


if __name__ == '__main__':
    raise SystemExit(main())
