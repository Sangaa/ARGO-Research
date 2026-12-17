#!/usr/bin/env python3
"""Dated population of tools/unfailable_assertions.py's own flags, and where CI looks.

The tool's docstring states a measurement: "Measured 2026-12-15 over 424 files:
4 such call sites, all in review certificates, none in the CI scope."  A count is
only true of the tree it was taken from, so this re-measures at the tree given on
the command line and reports the delta rather than repeating the figure.

Usage: python3 -I claude_u8_population_20261217.py <ARGO-Research checkout>
Exit 0 only if every row below holds.  Exit 2 UNVERIFIED, publishing no count, if
the detector refuses any scan -- nothing scanned, a file that will not parse, or a
named root that contributed nothing.  Its diagnostic is reprinted rather than
swallowed, because a count is only true of a corpus that was read whole.
`claude_u8_population_validate.py` plants an unparseable file in a disposable
fixture and requires exactly that.
"""
import re, subprocess, sys
from pathlib import Path

if len(sys.argv) < 2:
    print('UNVERIFIED: give the path of an ARGO-Research checkout'); sys.exit(2)
REPO = Path(sys.argv[1]).resolve()
TOOL = REPO / 'tools' / 'unfailable_assertions.py'
WF   = REPO / '.github' / 'workflows' / 'tests.yml'
for p in (TOOL, WF):
    if not p.is_file():
        print('UNVERIFIED: absent: %s' % p); sys.exit(2)

FAILS = []
def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok: FAILS.append(label)

def detect(*targets):
    r = subprocess.run([sys.executable, '-I', str(TOOL), *[str(t) for t in targets]],
                       capture_output=True, text=True, cwd=str(REPO), timeout=900)
    scanned = re.search(r'SCANNED (\d+) file', r.stdout)
    flags = [l for l in r.stdout.split('\n') if re.match(r'^U\d\s', l)]
    if not scanned:
        print('UNVERIFIED: the detector printed no SCANNED line'); sys.exit(2)
    # The detector exits 2 and prints its own UNVERIFIED block when a file will not
    # parse, when a named root contributed nothing, or when nothing was scanned. It
    # still prints a SCANNED line in those cases, so reading the count and dropping
    # the status publishes a figure over a corpus nobody read whole -- the exact
    # defect this record is about. Found in this file by Codex review on #503,
    # reproduced before being believed: with one unparseable file planted under
    # reviews-cross-lane/ the detector exited 2 saying so, and this script printed
    # 'files scanned 632 / flags 8 / FAILS 0' and exited 0.
    if r.returncode == 2:
        print('UNVERIFIED: the detector refused this scan, so no count from it may be '
              'published. Its own words:')
        for line in (r.stdout.strip().split('\n') + r.stderr.strip().split('\n')):
            if line.strip():
                print('    %s' % line.rstrip())
        sys.exit(2)
    if r.returncode not in (0, 1):
        print('UNVERIFIED: the detector exited %d, which is neither CLEAN nor FLAGGED'
              % r.returncode); sys.exit(2)
    return int(scanned.group(1)), flags, r.returncode

print('== 1. the whole tree, against the docstring\'s 2026-12-15 figure ==')
n_all, flags, rc_all = detect('.')
if n_all == 0:
    print('UNVERIFIED: nothing was scanned'); sys.exit(2)
say(n_all > 0, 'files scanned over the whole tree', str(n_all))
print('  flags: %d' % len(flags))
for f in flags:
    print('    %s' % f.strip())

print('\n== 2. where CI looks ==')
wf = WF.read_text(encoding='utf-8')
ci_line = [l.strip() for l in wf.split('\n') if 'unfailable_assertions.py' in l and 'run:' in l]
say(len(ci_line) == 1, 'tests.yml invokes the detector exactly once', ci_line[0] if ci_line else '')
say(ci_line and ci_line[0].endswith('unfailable_assertions.py tests tools'),
    'and it scopes it to tests and tools', ci_line[0].split('run:')[-1].strip() if ci_line else '')
n_ci, flags_ci, rc_ci = detect('tests', 'tools')
say(len(flags_ci) == 0 and rc_ci == 0,
    'the CI scope is clean, so CI is green on this detector',
    '%d file(s), %d flag(s)' % (n_ci, len(flags_ci)))
outside = [f for f in flags
           if not re.match(r'^U\d\s+\./(tests|tools)/', f)]
say(len(outside) == len(flags),
    'and every flag in the repository lies outside that scope',
    '%d of %d' % (len(outside), len(flags)))

print('\n== 3. shape of each flag, from its own source ==')
SHAPES = {}
for f in flags:
    m = re.match(r'^(U\d)\s+(\S+):(\d+)\s+(.*)$', f.strip())
    if not m:
        print('UNVERIFIED: unparsed flag line: %r' % f); sys.exit(2)
    cls, rel, ln, _ = m.group(1), m.group(2), int(m.group(3)), m.group(4)
    src = (REPO / rel).read_text(encoding='utf-8').split('\n')
    before = [l.strip() for l in src[max(0, ln - 6):ln - 1]]
    if cls == 'U7':
        shape = 'U7 vacuous membership'
    elif any(l.startswith('except ') for l in before):
        shape = 'try/except arm (failure path is the sibling call in the try)'
    elif any('unverified(' in l for l in before):
        shape = 'guard-then-record (guard exits before the row)'
    elif any(re.match(r'^if .*:$', l) for l in before):
        shape = 'branch-then-record (condition in the enclosing if)'
    else:
        shape = 'no failure path found within five lines'
    SHAPES.setdefault(shape, []).append('%s:%d' % (rel, ln))
for shape, sites in sorted(SHAPES.items()):
    print('  %-56s %d  %s' % (shape, len(sites), ', '.join(sites)))
say(sum(len(v) for v in SHAPES.values()) == len(flags),
    'every flag was classified from its own source', '%d' % len(flags))

print('\nFAILS %d' % len(FAILS))
sys.exit(1 if FAILS else 0)
