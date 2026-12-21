#!/usr/bin/env python3
"""Does claim_family_agreement.py itself discriminate?

The arm that matters most is A1: a record on which two members really cannot
both be right must read DISAGREE with exit 1. A linker that can only ever say
COMPATIBLE has linked nothing.

Each must-fail arm disables one guard and requires this file to go red, with a
mutant that cannot run counted as a FAIL of the arm rather than a pass of it
(HORUS, #640).
"""
from __future__ import annotations

import importlib.util
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = HERE / 'claim_family_agreement.py'

DISAGREE = ('SEAT_ID=HORUS\nSESSION_ID=TBD\nobserved_by: bank-api\n'
            'declared: MEASURED\nevidence_id: ref-77\nclaim: the gate is green\n')
COMPAT = ('SEAT_ID=HORUS\nSESSION_ID=sess-9f2a\nobserved_by: bank-api\n'
          'declared: MEASURED\nevidence_id: ref-77\nclaim: the gate is green\n')
SELFREP = ('SEAT_ID=MAAT\nSESSION_ID=MAAT\nobserved_by: MAAT\n'
           'declared: MEASURED\nclaim: the gate is green\n')


def run(text, author=None, name='rec.md'):
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / name
        p.write_text(text, encoding='utf-8')
        args = [sys.executable, '-I', str(TOOL), str(p)]
        if author:
            args.append(author)
        r = subprocess.run(args, capture_output=True, text=True, timeout=180)
    return r.returncode, r.stdout + r.stderr


def cls_tag(label):
    """A filesystem-safe tag from an arm label, for the mutant's name."""
    return ''.join(c for c in label.split()[0] if c.isalnum()).lower() or 'x'


def arms(rows):
    print('ARMS')
    checks = [
        ('A1 a real disagreement reads DISAGREE, exit 1',
         lambda: run(DISAGREE, 'HORUS'), 1, 'FAMILY=DISAGREE'),
        ('A2 a sound record stays COMPATIBLE, exit 0',
         lambda: run(COMPAT, 'HORUS'), 0, 'FAMILY=COMPATIBLE'),
        ('A3 MAAT\'s own record: the two classifiers now agree',
         lambda: run(SELFREP, 'MAAT'), 0, 'SELF_REPORTED'),
        ('A4 JSON: the Markdown member is named as unfed, exit 2',
         lambda: run('{"claim":"x"}', None, 'rec.json'), 2,
         'COULD NOT BE FED'),
        ('A5 no record given at all, exit 2',
         lambda: (subprocess.run([sys.executable, '-I', str(TOOL)],
                                 capture_output=True, text=True).returncode,
                  subprocess.run([sys.executable, '-I', str(TOOL)],
                                 capture_output=True, text=True).stdout), 2,
         'UNVERIFIED'),
        ('A6 a record that does not exist, exit 2',
         lambda: (subprocess.run([sys.executable, '-I', str(TOOL), '/nope/x.md'],
                                 capture_output=True, text=True).returncode,
                  subprocess.run([sys.executable, '-I', str(TOOL), '/nope/x.md'],
                                 capture_output=True, text=True).stdout), 2,
         'no such record'),
        ('A7 unparsable JSON is refused, not read as empty',
         lambda: run('{not json', None, 'rec.json'), 2, 'not readable as JSON'),
    ]
    for label, call, want_rc, want_text in checks:
        rc, out = call()
        ok = rc == want_rc and want_text in out
        rows.append(ok)
        print('  %-54s exit %-3s %s' % (label, rc, 'PASS' if ok else 'FAIL'))
        if not ok:
            print('       wanted exit %s containing %r' % (want_rc, want_text))


def must_fail(rows):
    print()
    print('MUST-FAIL ARMS (each disables a guard; a green here is the defect)')
    src = TOOL.read_text(encoding='utf-8')
    cases = [
        ('M1 the incompatible-pair table -> A1 must stop firing',
         'INCOMPATIBLE = (', 'INCOMPATIBLE = ()\nUNUSED = (',
         DISAGREE, 'HORUS', 'rec.md', 1),
        ('M2 the two-member floor -> A4 must stop refusing',
         'if len(verdicts) < 2:', 'if False:',
         '{"claim":"x"}', None, 'rec.json', 2),
    ]
    for label, needle, repl, text, author, name, want_rc in cases:
        if src.count(needle) != 1:
            print('  %-54s SKIP (anchor x%d)' % (label, src.count(needle)))
            rows.append(False)
            continue
        # The mutant goes BESIDE the family, not in a temporary directory.
        # The first version put it in a temp dir, where no family member
        # exists: the mutant died on the import with exit 1, which happened to
        # equal the exit this arm was watching for, and the arm reported the
        # guard load-bearing. A CRASH IS NOT A GUARD BEING NOTICED. It also
        # exposed a real defect in the tool, now fixed: a missing member used
        # to escape as a traceback instead of refusing.
        mut = HERE / ('_cfa_mut_%s.py' % cls_tag(label))
        rec_dir = tempfile.mkdtemp()
        try:
            mut.write_text(src.replace(needle, repl), encoding='utf-8')
            rec = pathlib.Path(rec_dir) / name
            rec.write_text(text, encoding='utf-8')
            args = [sys.executable, '-I', str(mut), str(rec)]
            if author:
                args.append(author)
            r = subprocess.run(args, capture_output=True, text=True, timeout=180)
        finally:
            mut.unlink(missing_ok=True)
            shutil.rmtree(rec_dir, ignore_errors=True)
        out = r.stdout + r.stderr
        if 'Traceback' in out:
            print('  %-54s FAIL  [mutant crashed, nothing learned]' % label)
            rows.append(False)
            continue
        if 'FAMILY=' not in out:
            print('  %-54s FAIL  [mutant rendered no verdict]' % label)
            rows.append(False)
            continue
        broke = r.returncode != want_rc
        rows.append(broke)
        print('  %-54s %s  (mutant exit %s, intact %s)'
              % (label, 'PASS  [load-bearing]' if broke
                 else 'FAIL  [disabling it changed nothing]',
                 r.returncode, want_rc))


def main() -> int:
    if not TOOL.is_file():
        print('UNVERIFIED: %s is not here, so nothing was measured.' % TOOL.name)
        return 2
    rows: list = []
    arms(rows)
    must_fail(rows)
    ok = sum(1 for r in rows if r)
    print()
    print('ARMS PASS %d/%d' % (ok, len(rows)))
    return 0 if ok == len(rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
