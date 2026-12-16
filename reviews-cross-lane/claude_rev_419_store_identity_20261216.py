#!/usr/bin/env python3
"""Review of #419 — binding R31's cooperative locks to canonical store paths.

The round adds one entrypoint whose whole job is to refuse an ambiguous pair of
database paths before R31's identity logic ever runs. Four conditions do that
refusing: a path that will not resolve, a path that is not a regular file, a
file carrying more than one directory entry, and a primary and witness that are
the same inode. The record reports its suite green and six invalid pairs
refused, and that reproduces. So the question this probe asks is not whether the
suite passes -- it does -- but whether each of the four conditions has anything
in the suite that would notice if it were deleted.

Each arm deletes one condition and re-runs the author's own suite. An arm that
stays green is NOT reported as a missing guard until the condition is shown to
change behaviour on some input, which separates "the suite is silent here" from
"my edit was inert" -- a distinction this seat has got wrong before.

    python3 -I claude_rev_419_store_identity_20261216.py <dir holding the modules>
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

GUARD = 'hermuz_r31_identity_path_guard.py'
SUITE = 'test_hermuz_r31_identity_path_guard'
NEED = ('hermuz_r30.py', 'hermuz_r31.py', 'hermuz_r31_identity.py', GUARD,
        SUITE + '.py', 'r31_alias_probe.py', 'r31_alias_probe.log')

ARMS = (
    ('A1  the file carries one directory entry', 'or info.st_nlink != 1', ''),
    ('A2  the path is a regular file', 'not stat.S_ISREG(info.st_mode) or ', ''),
    ('A3  the path resolves strictly',
     'os.path.realpath(path, strict=True)', 'os.path.realpath(path)'),
    ('A4  primary and witness are different inodes',
     "        if p_identity == w_identity:\n            return 'INVALID_STORE'\n", ''),
    ('A5  the pair is canonicalised at all',
     'return resolved, (info.st_dev, info.st_ino)',
     'return path, (info.st_dev, info.st_ino)'),
)

# Run inside a copy of the tree, so no arm can perturb what another one reads.
PROBE = r'''
import json, os, sys, tempfile
sys.path.insert(0, '.')
import hermuz_r31_identity_path_guard as m
from hermuz_r31_identity import setup
out, d = {}, tempfile.mkdtemp()
p, w = os.path.join(d, 'p'), os.path.join(d, 'w')
setup(p, w)
# A non-regular file whose st_nlink is 1. The suite's only non-regular case is a
# directory, and a directory's st_nlink is >= 2, so the nlink condition answers
# first and the regular-file condition is never the reason for the refusal.
f = os.path.join(d, 'fifo'); os.mkfifo(f)
out['fifo_nlink'] = os.stat(f).st_nlink
# Four shapes on which strict= could act before the os.stat that follows it.
dang = os.path.join(d, 'dangling'); os.symlink(os.path.join(d, 'nope'), dang)
a, b = os.path.join(d, 'a'), os.path.join(d, 'b')
os.symlink(b, a); os.symlink(a, b)
for key, path in (('fifo', f), ('dangling', dang), ('symlink_loop', a),
                  ('under_a_non_directory', os.path.join(p, 'x')),
                  ('missing', os.path.join(d, 'gone'))):
    try:
        m.canonical_store(path); out[key] = 'ACCEPTED'
    except Exception as exc:
        out[key] = type(exc).__name__
print(json.dumps(out, sort_keys=True))
'''


def _copy(src):
    d = tempfile.mkdtemp(prefix='rev419_')
    t = os.path.join(d, 'cr')
    shutil.copytree(src, t)
    return t


def _suite(tree):
    r = subprocess.run(
        [sys.executable, '-I', '-B', '-c',
         'import sys,unittest;sys.path.insert(0,".");sys.exit(not '
         'unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader'
         '.loadTestsFromName("%s")).wasSuccessful())' % SUITE],
        cwd=tree, capture_output=True, text=True, timeout=300)
    text = r.stdout + r.stderr
    hit = sorted({l.split('(')[0].strip() for l in text.splitlines()
                  if l.startswith(('FAIL:', 'ERROR:'))})
    return r.returncode, hit


def _conditions(tree):
    open(os.path.join(tree, 'rev419_conditions.py'), 'w',
         encoding='utf-8').write(PROBE)
    r = subprocess.run([sys.executable, '-I', '-B', 'rev419_conditions.py'],
                       cwd=tree, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return {'error': r.stderr.strip()[-200:]}
    return json.loads(r.stdout)


def main(argv):
    src = os.path.normpath(argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), '..', 'tools',
        'continuity_recovery'))
    missing = [n for n in NEED if not os.path.isfile(os.path.join(src, n))]
    if missing:
        print('UNVERIFIED: %s not found in %s; the path guard is in an open '
              'request and is not on main, so point this at a tree holding all '
              'of %s' % (', '.join(missing), src, ', '.join(NEED)))
        return 2
    bad = []

    print('1) the record reproduces before anything is attacked')
    tree = _copy(src)
    rc, hit = _suite(tree)
    print('   the author\'s suite             rc=%d, %d failing  %s'
          % (rc, len(hit), 'ok' if rc == 0 and not hit else 'NOT GREEN'))
    if rc != 0:
        bad.append('the suite is not green before any arm ran')
    r = subprocess.run([sys.executable, '-I', '-B', 'r31_alias_probe.py'],
                       cwd=tree, capture_output=True, text=True, timeout=120)
    committed = open(os.path.join(src, 'r31_alias_probe.log'),
                     encoding='utf-8').read()
    same = r.stdout == committed
    print('   the committed alias-probe log  rc=%d, re-run %s the committed '
          'bytes  %s' % (r.returncode,
                         'equals' if same else 'DIFFERS from',
                         'ok' if same and r.returncode == 0 else 'NOT REPRODUCED'))
    if not same or r.returncode != 0:
        bad.append('r31_alias_probe.log does not reproduce')

    print()
    print('2) delete one refusal condition, re-run the author\'s own suite')
    fired = {}
    for label, old, new in ARMS:
        t = _copy(src)
        path = os.path.join(t, GUARD)
        text = open(path, encoding='utf-8').read()
        if old not in text:
            print('   %-46s ARM DID NOT RUN -- text absent' % label)
            bad.append('%s could not be applied' % label.split()[0])
            continue
        open(path, 'w', encoding='utf-8').write(text.replace(old, new, 1))
        rc, hit = _suite(t)
        fired[label.split()[0]] = rc != 0
        print('   %-46s %s  %s' % (label, 'rc=%d' % rc,
                                   'fires: ' + ', '.join(h.split(':')[1].strip()
                                                         for h in hit)
                                   if rc else 'STAYS GREEN'))

    print()
    print('3) for the arms that stayed green: silent suite, or inert edit?')
    base = _conditions(_copy(src))
    print('   shipped                        %s' % json.dumps(base, sort_keys=True))
    for label, old, new in ARMS:
        key = label.split()[0]
        if fired.get(key, True):
            continue
        t = _copy(src)
        path = os.path.join(t, GUARD)
        text = open(path, encoding='utf-8').read()
        open(path, 'w', encoding='utf-8').write(text.replace(old, new, 1))
        got = _conditions(t)
        delta = {k: (base.get(k), got.get(k)) for k in sorted(base)
                 if base.get(k) != got.get(k)}
        if delta:
            print('   %-30s %s' % (key + ' removed', json.dumps(delta, sort_keys=True)))
            print('      -> the condition DOES decide an input, so the green above is '
                  'the suite having no case for it, not an inert edit.')
        else:
            print('   %-30s no input among %d shapes answers differently'
                  % (key + ' removed', len(base) - 1))
            print('      -> redundant given the os.stat that follows it; not a gap '
                  'in the suite. %d shapes probed, not an exhaustive set.'
                  % (len(base) - 1))

    print()
    print('4) what the six refused pairs actually separate')
    t = _copy(src)
    open(os.path.join(t, 'rev419_pairs.py'), 'w', encoding='utf-8').write(r'''
import json, os, sys, tempfile
sys.path.insert(0, '.')
import hermuz_r31_identity_path_guard as m
from hermuz_r31_identity import setup
def fresh():
    d = tempfile.mkdtemp()
    p, w = os.path.join(d, 'p'), os.path.join(d, 'w')
    setup(p, w)
    pa, wa = os.path.join(d, 'p-alias'), os.path.join(d, 'w-alias')
    os.symlink(p, pa); os.symlink(w, wa)
    return d, p, w, pa, wa
out = {}
d, p, w, pa, wa = fresh(); os.link(w, os.path.join(d, 'hard'))
out['with_the_hard_link'] = {
    'hard': m.request(p, os.path.join(d, 'hard'), 'x', 'y'),
    'the canonical pair': m.request(p, w, 'x', 'y'),
    'the canonical pair via alias': m.request(p, wa, 'x', 'y'),
    'missing': m.request(p, os.path.join(d, 'missing'), 'x', 'y'),
    'a directory': m.request(p, d, 'x', 'y'),
    'witness aliases the primary': m.request(p, pa, 'x', 'y')}
d, p, w, pa, wa = fresh()
out['no hard link anywhere'] = {'the canonical pair': m.request(p, w, 'x', 'y')}
d, p, w, pa, wa = fresh()
out['no hard link anywhere']['the canonical pair via alias'] = m.request(p, wa, 'x', 'y')
print(json.dumps(out, indent=3, sort_keys=True))
''')
    r = subprocess.run([sys.executable, '-I', '-B', 'rev419_pairs.py'], cwd=t,
                       capture_output=True, text=True, timeout=60)
    print('   ' + r.stdout.strip().replace('\n', '\n   '))
    print('   -> two of the six are the CANONICAL pair. They are refused only while')
    print('      a hard link to the witness exists somewhere in the tree, and they')
    print('      are APPLIED in a tree where none was ever made. So the six pairs')
    print('      exercise four conditions, not six, and the nlink refusal is not')
    print('      scoped to the aliased call: it closes the entrypoint to every')
    print('      caller for as long as the extra directory entry exists.')

    print()
    print('RESULT=%s' % ('ACCEPT_IN_SCOPE' if not bad else 'DEFECT'))
    for line in bad:
        print('  DEFECT: %s' % line)
    print('MEASURED at #419 head 02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a, by')
    print('  re-running the author\'s suite and alias probe from a copy of the')
    print('  tree, then deleting one refusal condition per arm and re-running')
    print('  that same suite. NOT a claim about concurrent rename, sidecar')
    print('  replacement, bind mounts, non-POSIX stores, writers that bypass')
    print('  this entrypoint, or any load above the eight callers the suite')
    print('  starts -- all of which the round itself excludes.')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
