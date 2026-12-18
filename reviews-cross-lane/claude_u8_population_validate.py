#!/usr/bin/env python3
"""Validator for claude_u8_population_20261217.py — the census must refuse, not report.

The census reads a count out of unfailable_assertions.py's output.  The detector
also exits 2, with its own UNVERIFIED block, when a file will not parse; it still
prints a SCANNED line when it does.  So the census can only publish a figure if it
rejects status 2 first.  It did not, until Codex review on #503 said so and the
reproduction below confirmed it.

Arms, on a disposable fixture tree (the real checkout is never written to):
  A  fixture with only parseable files   -> census exits 0 or 1, prints a count
  B  one unparseable file planted         -> detector exits 2 saying so, and the
                                             census must exit 2 and REPRINT that
                                             diagnostic, publishing no count
  C  the guard removed from a copy of the
     census (revert asserted effective)   -> the same tree now yields a published
                                             count: the guard is load-bearing

Usage: python3 -I claude_u8_population_validate.py <census script> <ARGO-Research checkout>
"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path

if len(sys.argv) < 3:
    print('UNVERIFIED: give the census script and an ARGO-Research checkout'); sys.exit(2)
CENSUS, REPO = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
if not CENSUS.is_file():
    print('UNVERIFIED: census absent: %s' % CENSUS); sys.exit(2)
TOOL = REPO / 'tools' / 'unfailable_assertions.py'
WF = REPO / '.github' / 'workflows' / 'tests.yml'
for p in (TOOL, WF):
    if not p.is_file():
        print('UNVERIFIED: absent in the checkout: %s' % p); sys.exit(2)

GUARD = """    if r.returncode == 2:"""
census_text = CENSUS.read_text(encoding='utf-8')
if census_text.count(GUARD) != 1:
    print('UNVERIFIED: the status-2 guard is not present exactly once in the census'); sys.exit(2)

FAILS = []
def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok: FAILS.append(label)

def fixture(with_unparseable):
    """A minimal tree the census accepts: the detector, the workflow, and a little
    code for it to scan. Returns the root."""
    root = Path(tempfile.mkdtemp(prefix='u8-fixture-'))
    (root / 'tools').mkdir()
    (root / 'tests').mkdir()
    (root / '.github' / 'workflows').mkdir(parents=True)
    shutil.copy(TOOL, root / 'tools' / 'unfailable_assertions.py')
    shutil.copy(WF, root / '.github' / 'workflows' / 'tests.yml')
    (root / 'tools' / 'alpha.py').write_text('def f(x):\n    return x\n')
    (root / 'tests' / 'test_alpha.py').write_text('def test_f():\n    assert True\n')
    (root / 'lane').mkdir()
    (root / 'lane' / 'probe.py').write_text('def g(y):\n    return y + 1\n')
    if with_unparseable:
        (root / 'lane' / 'broken.py').write_text('def broken(:\n')
    return root

def run(script, root):
    r = subprocess.run([sys.executable, '-I', str(script), str(root)],
                       capture_output=True, text=True, timeout=900)
    return r.returncode, r.stdout + r.stderr

a_root = fixture(False)
a_rc, a_out = run(CENSUS, a_root)
say(a_rc in (0, 1) and 'files scanned over the whole tree' in a_out,
    'A: a parseable fixture yields a published count', 'exit %d' % a_rc)

b_root = fixture(True)
det = subprocess.run([sys.executable, '-I', str(b_root / 'tools' / 'unfailable_assertions.py'), '.'],
                     capture_output=True, text=True, cwd=str(b_root), timeout=900)
say(det.returncode == 2 and 'could not be parsed' in det.stdout + det.stderr,
    'B0: the detector itself refuses the tree with an unparseable file',
    'exit %d' % det.returncode)
b_rc, b_out = run(CENSUS, b_root)
say(b_rc == 2, 'B: the census refuses it too, exit 2', 'exit %d' % b_rc)
say('could not be parsed' in b_out,
    "B: and reprints the detector's own diagnostic rather than swallowing it")
say('files scanned over the whole tree' not in b_out,
    'B: and publishes no count')

d = Path(tempfile.mkdtemp(prefix='u8-noguard-'))
noguard = d / CENSUS.name
# The rejection is two statements -- status 2, then any status that is neither
# CLEAN nor FLAGGED. Removing one leaves the other, which is why arm C first read
# as a failure: both must go for the arm to test what it claims.
B1 = """    if r.returncode == 2:"""
B2 = """    if r.returncode not in (0, 1):"""
lines = census_text.split('\n')
def cut(src, header):
    """Remove the if-block whose first line is `header`, by indentation."""
    out, i, removed = [], 0, False
    while i < len(src):
        if src[i] == header and not removed:
            i += 1
            while i < len(src) and (src[i].startswith('        ') or not src[i].strip()):
                i += 1
            removed = True
            continue
        out.append(src[i]); i += 1
    return out, removed
lines, r1 = cut(lines, B1)
lines, r2 = cut(lines, B2)
if not (r1 and r2):
    print('UNVERIFIED: the revert is inert: %s block(s) removed, 2 expected'
          % sum((r1, r2))); sys.exit(2)
stripped = '\n'.join(lines)
if 'r.returncode == 2' in stripped or 'r.returncode not in (0, 1)' in stripped:
    print('UNVERIFIED: the revert removed only part of the status rejection, so arm C '
          'would not isolate it'); sys.exit(2)
noguard.write_text(stripped)
c_rc, c_out = run(noguard, b_root)
say(c_rc != 2 and 'files scanned over the whole tree' in c_out,
    'C: with the guard removed the same tree yields a published count — it is load-bearing',
    'exit %d' % c_rc)

for r_ in (a_root, b_root, d):
    shutil.rmtree(r_, ignore_errors=True)
print('\nFAILS %d' % len(FAILS))
sys.exit(1 if FAILS else 0)
