#!/usr/bin/env python3
"""Arms for one claim about tools/unfailable_assertions.py's U8 rule (2026-12-17).

CLAIM UNDER TEST: U8 flags `ck(True, "")` in the shape

    try:
        subject(bad_input)
        ck(False, "subject accepted bad input")   # <- the failure path
    except ValueError:
        ck(True, "")                              # <- flagged

but in that shape the property IS tested two ways, and a regression in the
subject prints a FAIL row.  So the row's constant-true argument does not make
the TEST unfailable, which is what U8's name claims of it.  The tool's own
docstring argues the opposite for the guard-then-record shape -- `if not x:
unverified(...)` then `say(True, ...)` -- where there is a condition to pass to
the verdict.  In the try/except shape there is no condition to pass: the
condition is control flow.

SCOPE: this is a claim about the DETECTOR'S RULE, on a fixture written here.
It is NOT a claim about horus-cycle-exchange/reviews/claude_rev_horus_recovery
_r07_r08.py, whose two flagged rows have this shape but whose subject modules
are not exercised here.

ARMS
  A  the fixture, subject raising          -> fixture exit 0; detector MUST flag the row
  B  the subject stops raising             -> fixture MUST exit nonzero and print FAIL
  C  the row rewritten to carry a condition -> detector MUST NOT flag; fixture still exit 0
  D  a genuinely unfailable row            -> detector MUST flag (the detector is not mute)
"""
import subprocess, sys, tempfile, shutil
from pathlib import Path

if len(sys.argv) < 2:
    print('UNVERIFIED: give the path of tools/unfailable_assertions.py'); sys.exit(2)
TOOL = Path(sys.argv[1]).resolve()
if not TOOL.is_file():
    print('UNVERIFIED: detector absent: %s' % TOOL); sys.exit(2)

RAISING   = "    if n < 0: raise ValueError('negative')"
PERMISSIVE= "    pass"

FIXTURE = '''"""Fixture: a two-way exception test in the shape U8 flags."""
import sys
FAILS = []

def ck(ok, label):
    print(('  PASS  ' if ok else '  FAIL  ') + label)
    if not ok: FAILS.append(label)

def subject(n):
%s
    return n

def main():
    try:
        subject(-1)
        ck(False, 'subject accepted a negative input')
    except ValueError:
        ck(True, '')
    print('FAILS %%d' %% len(FAILS))
    return 1 if FAILS else 0

sys.exit(main())
'''

WITH_CONDITION = '''    raised = False
    try:
        subject(-1)
    except ValueError:
        raised = True
    ck(raised, 'subject rejects a negative input')'''

TRY_BLOCK = '''    try:
        subject(-1)
        ck(False, 'subject accepted a negative input')
    except ValueError:
        ck(True, '')'''

FAILS = []
def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok: FAILS.append(label)

def write_run(src, label):
    d = Path(tempfile.mkdtemp()); p = d / 'fixture_probe.py'
    p.write_text(src, encoding='utf-8')
    run = subprocess.run([sys.executable, '-I', str(p)], capture_output=True, text=True, timeout=60)
    det = subprocess.run([sys.executable, '-I', str(TOOL), str(p)], capture_output=True, text=True, timeout=60)
    shutil.rmtree(d, ignore_errors=True)
    flagged = 'U8' in det.stdout
    print('  %-3s fixture_exit=%d detector_exit=%d flagged=%s'
          % (label, run.returncode, det.returncode, flagged))
    return run.returncode, run.stdout, flagged

a_rc, a_out, a_flag = write_run(FIXTURE % RAISING, 'A')
b_rc, b_out, b_flag = write_run(FIXTURE % PERMISSIVE, 'B')
c_src = (FIXTURE % RAISING).replace(TRY_BLOCK, WITH_CONDITION)
if TRY_BLOCK not in (FIXTURE % RAISING):
    print('UNVERIFIED: the try block was not found in the fixture'); sys.exit(2)
c_rc, c_out, c_flag = write_run(c_src, 'C')
d_src = (FIXTURE % RAISING).replace(TRY_BLOCK, "    ck(True, 'subject rejects a negative input')")
d_rc, d_out, d_flag = write_run(d_src, 'D')

print('\n== verdicts ==')
say(a_rc == 0 and a_flag, 'A: the two-way test passes and U8 flags its success row')
say(b_rc != 0 and '  FAIL  subject accepted a negative input' in b_out,
    'B: and a regression in the subject DOES print a FAIL — the test is not unfailable',
    'exit %d' % b_rc)
say(c_rc == 0 and not c_flag,
    'C: rewritten to carry the condition, the same test is not flagged')
say(d_rc == 0 and d_flag,
    'D: a row with no failure path anywhere is flagged too — the detector is not mute here')
say(a_flag and d_flag and not c_flag,
    'A vs C vs D: U8 separates "condition passed to the verdict" from "constant-true row", '
    'but not "no failure path" from "failure path in the sibling call"')

print('\nFAILS %d' % len(FAILS))
print('CONCLUSION: for the try/except shape U8 reports a row that cannot fail, which is true, '
      'under a name that reads as a test that cannot fail, which arm B refutes.')
sys.exit(1 if FAILS else 0)
