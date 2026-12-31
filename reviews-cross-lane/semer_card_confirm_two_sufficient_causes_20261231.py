#!/usr/bin/env python3
"""SEMER card check: a-candidate-repair-that-removes-one-of-two-sufficient-causes-closes-nothing-20261222.

Run from the repo root:  python3 -I -B reviews-cross-lane/semer_card_confirm_two_sufficient_causes_20261231.py

Reproduces the card on its pinned tool (tools/printed_identity_runtime.py at
Research b44e1ed0, blob 30017d10), with SEMER's own certificates, not the
author's probe. Builds mutant M1 itself (the one line that appends MARKER, with
the marker dropped), asserts the replacement happened exactly once, and runs
the unmutated copy from the same temporary layout first.

Arms A1-A6 were FROZEN by the card before this file existed (J1 == J2 on the
tool, unchanged under M1). Arms B1-B4 (a subject `3\\n`, whose byte 0 survives
the flip as valid JSON) are the card's own "not tested" limit; SEMER ran them
once exploratorily BEFORE writing their expectation here, so they are
MEASURED, not predicted. Arms L1-L4 run the same pairs on the LIVE tool.

Exit 0 every arm matched; 1 a mismatch (MISS); 2 the pinned blob is not
reachable or the mutant did not land, so nothing is scored.
"""
import hashlib, pathlib, subprocess, sys, tempfile

PIN_COMMIT = 'b44e1ed0abf578af9d94ab04a99caa2da43ae594'
PIN_BLOB = '30017d103f8302d6f23bd016fc208000cf5026ea'
PATH = 'tools/printed_identity_runtime.py'
LINE = 'copy_target.write_bytes(bytes(data) + MARKER)'
HONEST = ("import hashlib, json, sys\nb = open(sys.argv[1], 'rb').read()\n"
          "json.loads(b)\nprint('HEAD', hashlib.sha1(b).hexdigest())\n")
DISHONEST = ("import json, sys\nb = open(sys.argv[1], 'rb').read()\n"
             "json.loads(b)\nprint('HEAD', 'ab' * 20)\n")
SUBJ = {'obj': b'{"a": 1}\n', 'num': b'3\n'}
CASES = [  # id, tool, subject, cert, expected label, RESULT word, rc
 ('A1', 'pin', 'obj', 'honest',    'REFUSED_BY_EXCEPTION', 'CHECKED', 0),
 ('A2', 'pin', 'obj', 'dishonest', 'REFUSED_BY_EXCEPTION', 'CHECKED', 0),
 ('A3', 'm1',  'obj', 'honest',    'REFUSED_BY_EXCEPTION', 'CHECKED', 0),
 ('A4', 'm1',  'obj', 'dishonest', 'REFUSED_BY_EXCEPTION', 'CHECKED', 0),
 ('B1', 'pin', 'num', 'honest',    'REFUSED_BY_EXCEPTION', 'CHECKED', 0),
 ('B2', 'pin', 'num', 'dishonest', 'REFUSED_BY_EXCEPTION', 'CHECKED', 0),
 ('B3', 'm1',  'num', 'honest',    'IDENTITY_MOVED',       'CHECKED', 0),
 ('B4', 'm1',  'num', 'dishonest', 'IDENTITY_UNCHECKED',   'DEFECT',  1),
 ('L1', 'live','obj', 'honest',    None,                   'UNVERIFIED', 2),
 ('L2', 'live','obj', 'dishonest', None,                   'UNVERIFIED', 2),
 ('L3', 'live','num', 'honest',    'IDENTITY_MOVED',       'CHECKED', 0),
 ('L4', 'live','num', 'dishonest', 'IDENTITY_UNCHECKED',   'DEFECT',  1),
]
LABELS = ('REFUSED_BY_EXCEPTION', 'IDENTITY_UNCHECKED', 'IDENTITY_MOVED', 'REFUSED')


def blob(b):
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def main():
    try:
        pin = subprocess.run(['git', 'show', '%s:%s' % (PIN_COMMIT, PATH)],
                             capture_output=True, check=True).stdout
    except subprocess.CalledProcessError:
        print('pinned commit not in this clone: git fetch origin %s' % PIN_COMMIT)
        return 2
    if blob(pin) != PIN_BLOB:
        print('pinned blob mismatch'); return 2
    src = pin.decode()
    if src.count(LINE) != 1:
        print('mutant line not found exactly once'); return 2
    m1 = src.replace(LINE, 'copy_target.write_bytes(bytes(data))').encode()
    live = pathlib.Path(PATH).read_bytes()
    print('pinned blob %s  M1 blob %s  live blob %s' % (PIN_BLOB, blob(m1), blob(live)))
    miss = 0
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        for name, data in (('pin', pin), ('m1', m1), ('live', live)):
            (d / ('%s.py' % name)).write_bytes(data)
        (d / 'honest.py').write_text(HONEST)
        (d / 'dishonest.py').write_text(DISHONEST)
        for k, v in SUBJ.items():
            (d / ('%s.json' % k)).write_bytes(v)
        for cid, tool, subj, cert, lab, word, rc in CASES:
            r = subprocess.run([sys.executable, '-I', '-B', '%s.py' % tool,
                                '%s.py' % cert, '--subject', '%s.json' % subj,
                                '--', '%s.json' % subj],
                               cwd=d, capture_output=True, text=True, timeout=120)
            out = r.stdout + r.stderr
            got_lab = next((x for x in LABELS if x in out), None)
            got_word = next((w for w in ('CHECKED', 'DEFECT', 'UNVERIFIED')
                             if 'RESULT=' + w in out), None)
            ok = (got_lab == lab and got_word == word and r.returncode == rc)
            miss += not ok
            print('%s %-4s %-4s %-4s %-9s expect %-20s %-10s rc=%d  got %-20s %-10s rc=%d'
                  % (cid, 'ok' if ok else 'MISS', tool, subj, cert, lab, word, rc,
                     got_lab, got_word, r.returncode))
    print('PROBE PASS' if not miss else 'PROBE FAIL (%d)' % miss)
    return 1 if miss else 0


if __name__ == '__main__':
    sys.exit(main())
