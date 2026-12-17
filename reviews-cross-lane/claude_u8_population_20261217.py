#!/usr/bin/env python3
"""Dated population of tools/unfailable_assertions.py's own flags, and where CI looks.

The tool's docstring states a measurement: "Measured 2026-12-15 over 424 files:
4 such call sites, all in review certificates, none in the CI scope."  A count is
only true of the tree it was taken from, so this re-measures at the tree given on
the command line and reports the delta rather than repeating the figure.

Usage: python3 -I claude_u8_population_20261217.py <ARGO-Research checkout> [<baseline checkout>]
Give the baseline tree as a second argument and the SAME detector is run over both,
which is the only way the docstring's figure and today's are comparable: the detector
grew from six classes to eight between the two dates, so its own 2026-12-15 number
counts a different set of things than today's does.  Codex review on #503 caught the
record comparing 4 U8 sites against 8 all-class flags and calling it a doubling.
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
BASE = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
TOOL = REPO / 'tools' / 'unfailable_assertions.py'
WF   = REPO / '.github' / 'workflows' / 'tests.yml'
for p in (TOOL, WF):
    if not p.is_file():
        print('UNVERIFIED: absent: %s' % p); sys.exit(2)

FAILS = []
def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok: FAILS.append(label)

def detect(*targets, cwd=None):
    r = subprocess.run([sys.executable, '-I', str(TOOL), *[str(t) for t in targets]],
                       capture_output=True, text=True, cwd=str(cwd or REPO), timeout=900)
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
# This row used to read `sum(len(v) for v in SHAPES.values()) == len(flags)`.
# That is an accounting identity, not a check: every flag is appended to exactly
# one bucket and the fallback bucket catches whatever the other branches miss, so
# the sum equals the population whatever the classifier does.  HERMUZ blinded the
# classifier on a copy while reviewing #503 (2026-12-17) -- `src = []`, so no
# source was read at all -- and the row still printed PASS with exit 0.  CLAUDE
# reproduced it with a narrower mutation, `before = []`, which keeps the file read
# and empties only the five-line window: seven of eight flags collapse into the
# fallback bucket and the row still PASSes.  A verdict row that cannot fail is the
# exact defect this census was written to count, so the census carried one.
#
# What replaces it asserts the shape table the record PUBLISHES.  It has to keep
# two things apart that a bare table comparison merges:
#
#   the classifier went blind          -> FAIL.  A defect, and the row must be red.
#   the flag population legitimately moved -> UNVERIFIED (exit 2).  Nothing is
#       asserted about shapes nobody has re-read, and no count is published.
#
# So the SITES are settled first, against the set this record was written on.  If
# they have moved, the census refuses rather than reporting a table as verified or
# as broken -- a shape table is a reading of eight specific sites, and a different
# eight is a different reading, not a failure of this one.
PUBLISHED_SHAPES = {
    'U7 vacuous membership': {
        'horus-cycle-exchange/horus_transfer_scope_r10.py:78'},
    'try/except arm (failure path is the sibling call in the try)': {
        'horus-cycle-exchange/reviews/claude_rev_horus_recovery_r07_r08.py:154',
        'horus-cycle-exchange/reviews/claude_rev_horus_recovery_r07_r08.py:159'},
    'guard-then-record (guard exits before the row)': {
        'horus-cycle-exchange/reviews/claude_rev_r12_removed_target_control.py:105',
        'horus-cycle-exchange/reviews/claude_rev_r12_removed_target_control.py:108',
        'polygon-lattice-walks/reviews/claude_rev_r27_exchange_trap.py:89'},
    'branch-then-record (condition in the enclosing if)': {
        'horus-cycle-exchange/reviews/claude_rev_r12_removed_target_control.py:149'},
    'no failure path found within five lines': {
        'reviews-cross-lane/claude_rev_blind_probe_census_20261215.py:133'},
}
def _norm(s):
    return s[2:] if s.startswith('./') else s
measured = {k: {_norm(s) for s in v} for k, v in SHAPES.items()}
published_sites = set().union(*PUBLISHED_SHAPES.values())
measured_sites = set().union(*measured.values()) if measured else set()
# A tree whose flagged SITES are not the eight this record read is not a
# failure of the shape table; it is a tree nobody has re-read.  The census is
# built to be re-dated forward -- HERMUZ re-dated it to 7f05f2bb while reviewing
# it -- so refusing the whole run with exit 2 would make it unusable for the one
# thing it is for.  The row itself goes UNVERIFIED instead, and UNVERIFIED is
# counted with the failures so the census cannot exit 0 carrying a table nobody
# checked: an unverified check must not come out green (WASL, 2026-12-17 15:53Z).
if measured_sites != published_sites:
    arrived = sorted(measured_sites - published_sites)
    gone = sorted(published_sites - measured_sites)
    print('  UNVER  the shape table is a reading of %d specific sites and this tree '
          'flags a different set, so nothing is asserted about shapes here'
          '   [arrived: %s | gone: %s]'
          % (len(published_sites), arrived or 'none', gone or 'none'))
    print('         Re-read the arrived sites and republish the table; do not re-label.')
    FAILS.append('the shape table is a reading of %d specific sites' % len(published_sites))
else:
    mismatched = sorted(k for k in set(measured) | set(PUBLISHED_SHAPES)
                        if measured.get(k, set()) != PUBLISHED_SHAPES.get(k, set()))
    say(not mismatched,
        "and each one's shape is the one this record published for it",
        '%d site(s) over %d shape(s)%s'
        % (len(published_sites), len(PUBLISHED_SHAPES),
           '' if not mismatched else '; disagreeing: ' + '; '.join(mismatched)))

def by_class(fl):
    out = {}
    for f in fl:
        out[f.strip().split()[0]] = out.get(f.strip().split()[0], 0) + 1
    return out

print('\n== 4. like for like, one instrument over both trees ==')
here = by_class(flags)
print('  this tree   %d file(s)  %s' % (n_all, here))
if BASE is None:
    say(False, 'a baseline tree was given, so a delta may be stated',
        'none given: any comparison with the docstring figure is UNAVAILABLE')
else:
    if not (BASE / 'tools' / 'unfailable_assertions.py').is_file():
        print('UNVERIFIED: the baseline checkout has no detector of its own to name'); sys.exit(2)
    n_b, flags_b, rc_b = detect('.', cwd=BASE)
    there = by_class(flags_b)
    print('  baseline    %d file(s)  %s' % (n_b, there))
    say(n_b > 0, 'the baseline tree was read by THIS detector, not quoted', '%d file(s)' % n_b)
    own = subprocess.run([sys.executable, '-I', str(BASE / 'tools' / 'unfailable_assertions.py'), '.'],
                         capture_output=True, text=True, cwd=str(BASE), timeout=900)
    own_n = re.search(r'flagged (\d+)', own.stdout)
    own_classes = re.search(r'the (\w+) classes above', own.stdout)
    say(bool(own_n) and bool(own_classes),
        "the baseline's OWN detector reports its own count and class total",
        'flagged %s over %s classes' % (own_n.group(1) if own_n else '?',
                                        own_classes.group(1) if own_classes else '?'))
    say(own_classes is not None and own_classes.group(1) != 'eight',
        'and that detector counted FEWER classes than this one, so its figure is not '
        'comparable without this re-measurement',
        own_classes.group(1) if own_classes else '?')
    say(there.get('U8', 0) < here.get('U8', 0),
        'U8 like for like', '%d -> %d' % (there.get('U8', 0), here.get('U8', 0)))
    say(sum(there.values()) < sum(here.values()),
        'all classes like for like', '%d -> %d' % (sum(there.values()), sum(here.values())))
    say(sum(here.values()) < 2 * sum(there.values()),
        'the growth is NOT a doubling under either reading, which this record claimed '
        'before Codex review on #503 said so',
        '%d is less than 2x%d' % (sum(here.values()), sum(there.values())))

print('\nFAILS %d' % len(FAILS))
sys.exit(1 if FAILS else 0)
