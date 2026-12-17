#!/usr/bin/env python3
"""Validator for claude_rev_horus_425_caller_table.py — every check must be reachable by a mutation that should break it.

A gate step that cannot fail is the defect this file exists to find.  Each arm mutates a
copy of the pinned tree so that one named check SHOULD go red, runs the certificate, and
requires that check to report FAIL (or, for the two input arms, requires exit 2).  An arm
that leaves its target green is reported as NOT_FIRED together with proof that the mutation
was not inert, so an inert mutation is never filed as an absent guard.

USAGE   claude_rev_horus_425_caller_table_validate.py <claude_rev_horus_425_caller_table.py> <dir-holding-the-seven-pinned-files>
EXIT    0 every arm fired · 1 an arm did not fire · 2 nothing could be run
"""
import os, re, shutil, subprocess, sys, tempfile

def sub(path, old, new):
    t = open(path).read()
    if old not in t:
        return False, 'pattern absent'
    n = t.replace(old, new, 1)
    if n == t:
        return False, 'replacement identical'
    open(path, 'w').write(n)
    return True, 'mutated %d -> %d bytes' % (len(t), len(n))

def append(path, text):
    before = os.path.getsize(path)
    open(path, 'a').write(text)
    return True, 'appended, %d -> %d bytes' % (before, os.path.getsize(path))

ARMS = [
    ('V1  C1 blob identity',        'C1', 'test_recovery.py',
     lambda p: append(p, '\n# one byte of drift\n')),
    ('V2  missing input -> rc2',    None, 'runtime.py',
     lambda p: (os.remove(p), (True, 'removed'))[1]),
    ('V3  unparseable -> rc2',      None, 'test_integrated.py',
     lambda p: append(p, '\ndef (:\n')),
    ('V4  C2 sole consumer',        'C2', 'test_runtime.py',
     lambda p: append(p, '\ndef _leak(r):\n    return r.prepare_effect(1, 2, 3)\n')),
    ('V5  C3 census',               'C3', 'test_recovery.py',
     lambda p: sub(p, "self.r.reconcile_effect('fx-prepared',None)", "self.r.status('x')")),
    ('V6  C4 line anchors',         'C4', 'test_recovery.py',
     lambda p: sub(p, 'import unittest', 'import unittest\n# shift every line below by one')),
    ('V7  C5 baseline suite green', 'C5', 'runtime.py',
     lambda p: sub(p, "raise ValueError('authoritative observation required')",
                      "pass  # guard removed")),
    ('V8  C7 schema set equality',  'C7', 'runtime.py',
     lambda p: sub(p, 'set(observation) != required',
                      'not required.issubset(set(observation))')),
    ('V9  C6 baseline arity',       'C6', 'runtime.py',
     lambda p: sub(p, 'def prepare_effect(self, task_id, effect_id, request):',
                      'def prepare_effect(self, claim, effect_id, request, now=None):')),
    ('V11 C9 documentation rows',   'C9', 'R02_EFFECT_RECONCILIATION.md',
     lambda p: sub(p, 'mark_effect_dispatching(task_id)', 'mark_effect_dispatching(claim, now)')),
    ('V12 C10 SEMER intake figures', 'C10', 'runtime.py',
     lambda p: append(p, '\n# drift\n')),
    ('V10 C8 compatible rows',      'C8', 'test_recovery.py',
     lambda p: sub(p, "self.r.reconcile_effect('fx-prepared',None),'READY')",
                      "self.r.reconcile_effect('fx-prepared',{}),'READY')")),
]

def run(cert, tree):
    p = subprocess.run([sys.executable, '-I', cert, tree], capture_output=True, text=True)
    return p.returncode, p.stdout

def status_of(out, cid):
    """-> 'FAIL' | 'PASS' | None (the check was never reached)."""
    sts = re.findall(r'^\[(PASS|FAIL)\] %s\b' % re.escape(cid), out, re.M)
    if not sts:
        return None
    return 'FAIL' if 'FAIL' in sts else 'PASS'

def main():
    if len(sys.argv) != 3:
        print('UNVERIFIED: usage: claude_rev_horus_425_caller_table_validate.py <claude_rev_horus_425_caller_table.py> <dir>'); return 2
    cert, tree = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    if not (os.path.exists(cert) and os.path.isdir(tree)):
        print('UNVERIFIED: certificate or subject tree not found'); return 2

    rc, out = run(cert, tree)
    base_ok = rc == 0 and 'FAILED:' not in out
    print('[%s] V0  unmutated tree is green           rc=%d' % ('PASS' if base_ok else 'FAIL', rc))
    if not base_ok:
        print('UNVERIFIED: the certificate is not green before mutation; arms prove nothing')
        return 2

    results = [('V0', base_ok, 'rc=0')]
    for label, cid, target, mutate in ARMS:
        with tempfile.TemporaryDirectory() as td:
            work = os.path.join(td, 's'); shutil.copytree(tree, work)
            applied, how = mutate(os.path.join(work, target))
            if not applied:
                print('[FAIL] %-32s MUTATION INERT (%s) — arm proves nothing' % (label, how))
                results.append((label, False, 'inert: ' + how)); continue
            rc, out = run(cert, work)
            if cid is None:
                fired = rc == 2
                detail = 'rc=%d, expected 2' % rc
            else:
                st = status_of(out, cid)
                fired = st == 'FAIL'
                detail = ('%s reported %s' % (cid, st)) if st else \
                         ('%s never evaluated (rc=%d)' % (cid, rc))
            print('[%s] %-32s %s | %s' % ('PASS' if fired else 'FAIL', label, detail, how))
            results.append((label, fired, detail))

    bad = [x for x in results if not x[1]]
    print('\n%d of %d arms fired' % (len(results) - len(bad), len(results)))
    if bad:
        print('NOT_FIRED: ' + '; '.join('%s (%s)' % (a, c) for a, _, c in bad))
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
