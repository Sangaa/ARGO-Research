"""WITHDRAWN CONCLUSION (2026-12-17, after review on ARGO-Research #503).

This script runs, and its arms pass, but the figure it was written to support -- an
orphan population from a hand-widened unrun_checkers.py -- is WITHDRAWN. A depth-only
widening does not give a coherent checker: candidates are reduced to basenames and a
candidate's own file is excluded only as tools/<basename>, so a NESTED candidate that
names itself in code is counted as its own external invoker and never reported as an
orphan. Reproduced on a fixture holding only tools/nested/test_nested.py with the
single statement SELF = "test_nested.py": RESULT=CLEAN, referenced by itself.

Two accepted, unrepaired defects in the cross-check are recorded with it: ast column
offsets count UTF-8 BYTES while the span removal sliced characters, and the census
searches whole workflow files where the checker searches only `run:` scalars.

Kept per AGENTS.md E as the record of a route that did not establish its claim. DO
NOT cite its output for an orphan population. What survives is the direct, simple
measurement: 14 modules under tools/ matching test_*.py are named by no workflow step.
"""

#!/usr/bin/env python3
"""Parity arms: the cross-check's predicates against unrun_checkers.py's own.

claude_unrun_widening_probe_20261217.py asserts that the doubly-widened checker's
orphan set EQUALS an independently coded census. That assertion is only meaningful
if the two share the checker's reference semantics, and four review findings on #503
showed they did not: prose-only mentions counted, a filename glued to another word
counted, prose sharing a line with code deleted the code, and a module wired
straight into CI counted as unreferenced.

So the agreement is tested rather than hoped for. Each arm builds a MINIMAL git
fixture -- the checker, one workflow, and empty stand-ins for the modules, which is
all the checker reads -- plants one distinguishing case, and requires the checker
and the census to return the SAME orphan set. A fixture is used because the
distinguishing cases must be planted, and planting them in the real checkout would
mutate the subject.

  base       nothing planted                         -> both see the same orphans
  prose      a docstring that merely NAMES a module   -> still an orphan for both
  inline     a docstring sharing a line with a real
             reference                                -> NOT an orphan for both
  glue       the name inside a longer word            -> still an orphan for both
  ci         a workflow `run:` naming it, no .py       -> NOT an orphan for both

Usage: python3 -I claude_unrun_parity_arms_20261217.py <ARGO-Research checkout> [<probe>]
Exit 0 only if every arm agrees. Exit 2 UNVERIFIED if a fixture cannot be built.
"""
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

if len(sys.argv) < 2:
    print('UNVERIFIED: give the path of an ARGO-Research checkout'); sys.exit(2)
REPO = Path(sys.argv[1]).resolve()
# The probe path may be overridden so a REVERTED copy can be run through these arms:
# an arm that cannot go red when its predicate is removed is not an arm.
PROBE = (Path(sys.argv[2]).resolve() if len(sys.argv) > 2
         else Path(__file__).resolve().parent / 'claude_unrun_widening_probe_20261217.py')
CHECKER = REPO / 'tools' / 'unrun_checkers.py'
for p in (CHECKER, PROBE):
    if not p.is_file():
        print('UNVERIFIED: absent: %s' % p); sys.exit(2)

TARGET = 'test_target_module.py'
FAILS = []
def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)

WORKFLOW = """name: tests
on:
  push:
    branches: [main]
jobs:
  t:
    runs-on: ubuntu-latest
    steps:
      - name: a step naming the fixture's one conventional candidate
        run: python3 tools/alpha_validate.py
%s"""
CI_STEP = """      - name: wired directly
        run: python3 tools/%s
""" % TARGET

PLANTS = {
    'base':   (None, None, True),
    'prose':  ('lane/doc.py', '"""Recorded orphan: %s"""\n' % TARGET, True),
    'inline': ('lane/inline.py', '"""runner"""; target = "%s"\n' % TARGET, False),
    'glue':   ('lane/glue.py', 'x = "prefix%s"\ny = "%sx"\n' % (TARGET, TARGET), True),
    'ci':     (None, None, False),
}

def build(arm):
    root = Path(tempfile.mkdtemp(prefix='parity-%s-' % arm))
    (root / 'tools').mkdir()
    (root / 'tests').mkdir()
    (root / 'lane').mkdir()
    (root / '.github' / 'workflows').mkdir(parents=True)
    shutil.copy(CHECKER, root / 'tools' / 'unrun_checkers.py')
    (root / '.github' / 'workflows' / 'tests.yml').write_text(
        WORKFLOW % (CI_STEP if arm == 'ci' else ''), encoding='utf-8')
    (root / 'tools' / TARGET).write_text('def test_x():\n    assert True\n', encoding='utf-8')
    (root / 'tools' / 'other.py').write_text('def f():\n    return 1\n', encoding='utf-8')
    # One conventionally named, wired candidate, so the probe's UNWIDENED control has a
    # population to be clean over: the checker refuses a tools/ with no candidate at all,
    # which is right of it and would leave these arms measuring nothing.
    (root / 'tools' / 'alpha_validate.py').write_text(
        'import sys\n\n\ndef main():\n    return 0\n\n\nsys.exit(main())\n', encoding='utf-8')
    path, body, _ = PLANTS[arm]
    if path:
        (root / path).write_text(body, encoding='utf-8')
    for cmd in (['init', '-q'], ['add', '-A'],
                ['-c', 'user.email=n@n', '-c', 'user.name=n', 'commit', '-q', '-m', 'fixture']):
        r = subprocess.run(['git', '-C', str(root), *cmd], capture_output=True, text=True)
        if r.returncode != 0:
            print('UNVERIFIED: %s: git %s failed: %s' % (arm, cmd[0], r.stderr.strip()[:160]))
            sys.exit(2)
    return root

def widened(root):
    """The checker with both discovery halves widened, as the record's experiment does."""
    text = (root / 'tools' / 'unrun_checkers.py').read_text(encoding='utf-8')
    subs = [('CHECKER_NAME = re.compile(r"(_validate(_[a-z0-9_]+)?|_arms?)\\.py$")',
             'CHECKER_NAME = re.compile(r"(_validate(_[a-z0-9_]+)?|_arms?)\\.py$'
             '|(^|/)test_[a-z0-9_]+\\.py$")'),
            ('        if os.path.dirname(rel) == "tools" and CHECKER_NAME.search(rel))',
             '        if os.path.dirname(rel).startswith("tools") and CHECKER_NAME.search(rel))')]
    for a, b in subs:
        if text.count(a) != 1:
            print('UNVERIFIED: the checker line to widen is not present exactly once')
            sys.exit(2)
        text = text.replace(a, b)
    p = root / 'tools' / 'unrun_checkers_widened.py'
    p.write_text(text, encoding='utf-8')
    return p

def checker_orphans(root):
    p = widened(root)
    r = subprocess.run([sys.executable, '-I', str(p), '.'], capture_output=True,
                       text=True, cwd=str(root), timeout=300)
    if r.returncode not in (0, 1):
        print('UNVERIFIED: the checker exited %d over the fixture: %s'
              % (r.returncode, (r.stdout + r.stderr).strip()[:200])); sys.exit(2)
    return {os.path.basename(m) for m in
            re.findall(r'^\s+(\S+\.py) is named by no workflow step', r.stdout, re.M)}

def census_orphans(root):
    """The probe's own section-4 predicates, imported from the deposited probe."""
    r = subprocess.run([sys.executable, '-I', str(PROBE), str(root)],
                       capture_output=True, text=True, timeout=300)
    # Anchored to its own line: an unanchored \s+ swallowed the newline when the set
    # was EMPTY and captured the next line instead, which read as two orphans named
    # after a verdict row. Found by this suite's own 'inline' and 'ci' arms.
    m = re.search(r'^  referenced by neither[ \t]+(\d+)[ \t]*(.*)$', r.stdout, re.M)
    if not m:
        print('UNVERIFIED: the probe printed no census line over the fixture: %s'
              % (r.stdout + r.stderr).strip()[-200:]); sys.exit(2)
    names = {x.strip() for x in m.group(2).split(',') if x.strip()}
    if len(names) != int(m.group(1)):
        print('UNVERIFIED: the census line says %s orphan(s) and lists %d; the two must '
              'agree or this suite is reading it wrong' % (m.group(1), len(names)))
        sys.exit(2)
    return names

print('== parity of the two predicate sets, one distinguishing case per arm ==')
for arm, (_, _, expect_orphan) in PLANTS.items():
    root = build(arm)
    try:
        a = checker_orphans(root)
        b = census_orphans(root)
        agree = a == b
        right = (TARGET in a) == expect_orphan
        say(agree and right,
            '%-6s checker and census agree, and the case lands as predicted' % arm,
            'checker=%s census=%s expected_orphan=%s'
            % (sorted(a) or '[]', sorted(b) or '[]', expect_orphan))
    finally:
        shutil.rmtree(root, ignore_errors=True)

print('\nFAILS %d' % len(FAILS))
print('SCOPE: parity of two implementations of ONE definition, on five constructed '
      'cases. It cannot show the definition itself is the right one.')
sys.exit(1 if FAILS else 0)
