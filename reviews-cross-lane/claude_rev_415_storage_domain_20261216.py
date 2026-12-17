#!/usr/bin/env python3
"""Review of #415 — admitting R11's storage domain before a reservation.

The round puts one screen in front of the archived reserve: the trusted
authority and the claim's nonce must each be a non-empty str that encodes to
UTF-8, or the call is refused before anything is consumed. The suite is 12 of 12
green and that reproduces, so the question here is the one a green suite cannot
answer: would anything in it notice if one of the screen's conditions were
deleted?

Four arms delete one condition each and re-run the author's own suite. An arm
that stays green is not reported as a missing guard until the condition is shown
to change an answer on some input -- which separates a silent suite from an
inert edit.

    python3 -I claude_rev_415_storage_domain_20261216.py <dir holding the modules>
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

GUARD = 'hermuz_r11_storage_guard.py'
NEED = ('hermuz_r10.py', 'hermuz_r11.py', GUARD, 'test_hermuz_r11_storage_guard.py')
ARMS = (
    ('B1  the value is exactly a str', 'type(value) is not str or ', ''),
    ('B2  the value is non-empty', ' or not value', ''),
    ('B3  the value encodes to UTF-8',
     "    try:\n        value.encode('utf-8')\n    except UnicodeEncodeError:\n"
     "        return False\n", ''),
    ('B4  the claim is exactly a dict', 'type(claim) is dict and ', ''),
)
GAP = r'''
import json, os, sys, tempfile
sys.path.insert(0, '.')
from pathlib import Path
from hermuz_r10 import FIELDS, sign
import hermuz_r11_storage_guard as new
d = tempfile.mkdtemp(); q = Path(d) / 'ledger.db'; new.initialize(q)
key = b'fixture-only'; e = dict(zip(FIELDS, ['A', 'B', 'rev', 'review', 'digest']))
out = {}
for label, claim in (
        ('a dict, valid nonce', dict(e, issued=10, expires=20, nonce='ok')),
        ('a str claim', 'not-a-dict'),
        ('a list claim', ['not', 'a', 'dict']),
        ('a None claim', None),
        ('a dict SUBCLASS, surrogate nonce',
         type('D', (dict,), {})(dict(e, issued=10, expires=20, nonce=chr(0xd800))))):
    tag = sign(claim, key) if type(claim) is dict else 'x'
    try:
        out[label] = new.reserve(q, 'issuer', claim, tag, e, key, 15, ())
    except Exception as exc:
        out[label] = 'RAISED %s' % type(exc).__name__
print(json.dumps(out, indent=3, sort_keys=True))
'''


def _copy(src):
    d = tempfile.mkdtemp(prefix='rev415_')
    t = os.path.join(d, 'ar')
    shutil.copytree(src, t)
    return t


def _suite(tree):
    r = subprocess.run(
        [sys.executable, '-I', '-B', '-c',
         'import sys,unittest;sys.path.insert(0,".");sys.exit(not '
         'unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader'
         '.loadTestsFromNames(["hermuz_r11","test_hermuz_r11_storage_guard"]))'
         '.wasSuccessful())'],
        cwd=tree, capture_output=True, text=True, timeout=300)
    text = r.stdout + r.stderr
    rows = [l for l in text.splitlines() if l.startswith(('FAIL:', 'ERROR:'))]
    ran = [l for l in text.splitlines() if l.startswith('Ran ')]
    return r.returncode, sorted({l.split('(')[0].strip() for l in rows}), (ran[0] if ran else '')


def _gap(tree, mutate=None):
    if mutate:
        p = os.path.join(tree, GUARD)
        s = open(p, encoding='utf-8').read()
        open(p, 'w', encoding='utf-8').write(s.replace(mutate, '', 1))
    open(os.path.join(tree, 'rev415_gap.py'), 'w', encoding='utf-8').write(GAP)
    r = subprocess.run([sys.executable, '-I', '-B', 'rev415_gap.py'], cwd=tree,
                       capture_output=True, text=True, timeout=120)
    return r.stdout.strip() or ('ERROR: ' + r.stderr.strip()[-200:])


def main(argv):
    src = os.path.normpath(argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), '..', 'tools',
        'authorization_recovery'))
    missing = [n for n in NEED if not os.path.isfile(os.path.join(src, n))]
    if missing:
        print('UNVERIFIED: %s not found in %s; the storage guard is in an open '
              'request and is not on main, so point this at a tree holding all '
              'of %s' % (', '.join(missing), src, ', '.join(NEED)))
        return 2
    bad = []

    print('1) the record reproduces before anything is attacked')
    rc, hit, ran = _suite(_copy(src))
    print('   the author\'s 12 groups         rc=%d, %s, %d failing  %s'
          % (rc, ran.split(' in ')[0] if ran else '?', len(hit),
             'ok' if rc == 0 and not hit else 'NOT GREEN'))
    if rc != 0:
        bad.append('the suite is not green before any arm ran')

    print()
    print('2) delete one condition of the screen, re-run the author\'s own suite')
    green = []
    for label, old, new in ARMS:
        t = _copy(src)
        p = os.path.join(t, GUARD)
        s = open(p, encoding='utf-8').read()
        if old not in s:
            print('   %-38s ARM DID NOT RUN -- text absent' % label)
            bad.append('%s could not be applied' % label.split()[0])
            continue
        open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
        rc, hit, _ = _suite(t)
        kinds = sorted({h.split(':')[0] for h in hit})
        if rc == 0:
            green.append((label, old))
            print('   %-38s rc=0  STAYS GREEN' % label)
        else:
            print('   %-38s rc=%d  fires as %s: %s'
                  % (label, rc, '/'.join(kinds),
                     ', '.join(h.split(':')[1].strip() for h in hit)))

    print()
    print('   Note which arms fire as ERROR rather than FAIL. There the suite')
    print('   notices because the call RAISES, not because it answered wrongly.')
    print('   That is the screen\'s actual job -- turning a crash into a refusal --')
    print('   and the arm measures it by the crash coming back.')

    print()
    print('3) for the arms that stayed green: silent suite, or inert edit?')
    base = _gap(_copy(src))
    print('   shipped:')
    print('   ' + base.replace('\n', '\n   '))
    for label, old in green:
        got = _gap(_copy(src), mutate=old)
        print('   %s removed:' % label.split()[0])
        print('   ' + got.replace('\n', '\n   '))
        if got != base:
            print('      -> the condition DOES decide these inputs, so the green')
            print('         above is the suite having no case for them.')
        else:
            print('      -> no probed input answers differently; redundant here.')

    print()
    print('RESULT=%s' % ('ACCEPT_IN_SCOPE' if not bad else 'DEFECT'))
    for line in bad:
        print('  DEFECT: %s' % line)
    print('MEASURED at #415 head 22797b6b332a088523785c5b20eecbc53dc34b1e, by')
    print('  re-running the author\'s twelve groups from a copy of the tree, then')
    print('  deleting one condition of the screen per arm and re-running that')
    print('  same suite, then probing claim shapes the suite does not build.')
    print('  NOT a claim about the malformed-tag limitation the round excludes')
    print('  (#405), about external effects, about migration or live')
    print('  authorization, or about loads above the eight callers the suite')
    print('  starts.')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
