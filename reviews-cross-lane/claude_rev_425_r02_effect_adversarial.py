#!/usr/bin/env python3
"""The four attack classes PR #425's own README routes to CLAUDE, measured.

SUBJECT. tools/cognitive_runtime_pilot/ as merged to ARGO-Research main by #425
(merge c296004484d2fbfa356333a36f26228ca476581f, 2026-12-17T03:32:23Z). The
README's "Proposed follow-up" block reads, verbatim:

    CLAUDE: challenge stale time, forged payload/receipt, shared oracle and
    fail-open cases.

R02_EFFECT_RECONCILIATION.md asks the same question from the other side: whether
`FINAL_NON_ACCEPTANCE` is genuinely final and whether the dispatch-boundary
contract holds.

WHAT THIS IS. Five arms, each with a control that fires on the honest input, so
a REFUSED row is evidence of a guard and not of a broken arm. Two arms carry a
mutation of the subject in its own fixture tree: the mutation is the repair, and
the row must flip when it is applied. An arm whose mutation does not flip the
row is an inert arm and is reported as such, never as a gap.

NOT A PROOF OF ABSENCE. It bounds five named routes against one tree. It does
not enumerate the API, does not model a real provider, and says nothing about
routes it does not name.

    python3 -I claude_rev_425_r02_effect_adversarial.py <path-to-cognitive_runtime_pilot>

Exit 0 only if every row matches the expectation recorded here AND the subject
digest matches the pin below. Exit 1 on any mismatch. Exit 2 if nothing was read.
"""
import hashlib, importlib.util, json, os, shutil, sys, tempfile

# The subject this certificate was measured against. Checked, not printed:
# a printed identity nothing compares is decorative (tools/printed_identity_claims.py).
PIN = {
    'runtime.py': '7c6ee9fea1189966a65f2ece040cc976d8b5cdae8d3536704af4df81fe2deb78',
}

ROWS = []
def row(name, got, expected, note=''):
    ROWS.append((name, got, expected, note))

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def fixture(src, edits=()):
    """A private copy of the subject tree; each arm gets its own.

    Returns None when an edit's anchor is absent. An absent anchor means the
    subject no longer holds the line the arm was written against -- usually
    because the defect was repaired -- and that is a row to report, not a
    reason to abort the run. Aborting here is the defect this certificate's
    own validator caught on 2026-12-17: the run exited before printing the
    row that shows the repair.
    """
    dst = os.path.join(tempfile.mkdtemp(), 'subject')
    shutil.copytree(src, dst)
    if edits:
        p = os.path.join(dst, 'runtime.py')
        text = open(p, encoding='utf-8').read()
        for old, new in edits:
            if old not in text:
                return None
            text = text.replace(old, new, 1)
        open(p, 'w', encoding='utf-8').write(text)
    return dst

def runtime_of(tree, tag):
    return load(os.path.join(tree, 'runtime.py'), 'rt_' + tag)

def fresh(R):
    return R.Runtime(os.path.join(tempfile.mkdtemp(), 't.db'))

def dispatched(R, tid, eid, seat='builder'):
    """Take a task to RECONCILE with a committed dispatch marker, public API only."""
    r = fresh(R)
    r.enqueue(tid, seat, 'effect', {'n': 1})
    c = r.claim(seat, 0, ttl=30)
    dg = r.prepare_effect(c, eid, {'r': tid}, 1)
    _, _, att = r.mark_effect_dispatching(c, eid, {'r': tid}, 1)
    assert r.claim('seat-with-no-tasks', 1000) is None, 'expiry pass claimed something'
    return r, dg, att

def receipt(eid, dg, att, rid, outcome='APPLIED'):
    proof = {'APPLIED': 'EFFECT_RECEIPT', 'NOT_APPLIED_FINAL': 'FINAL_NON_ACCEPTANCE',
             'UNKNOWN': 'INDETERMINATE_QUERY'}[outcome]
    return {'effect_id': eid, 'request_sha256': dg, 'attempt': att, 'outcome': outcome,
            'proof_type': proof, 'evidence_id': rid, 'authoritative': True}

def attempt(fn, *a, **k):
    try:
        return 'ACCEPTED:' + str(fn(*a, **k))
    except ValueError as e:
        return 'REFUSED:' + str(e)
    except TypeError as e:
        return 'TYPEERROR:' + str(e)


def main(sub):
    read = 0
    for name, want in PIN.items():
        p = os.path.join(sub, name)
        if not os.path.exists(p):
            print('[FAIL] PIN: %s absent from %s' % (name, sub))
            return 2
        got = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        read += 1
        row('PIN ' + name, got, want, 'subject digest asserted before any arm ran')
    if read == 0:
        print('SUBJECT_UNREAD=UNVERIFIED')
        return 2

    base = fixture(sub)
    R = runtime_of(base, 'base')

    # ---- A1  stale time: the clock is supplied by the caller and never checked
    #          for monotonicity, so a past clock revives an expired lease.
    r = fresh(R)
    r.enqueue('t1', 'builder', 'effect', {'n': 3})
    c = r.claim('builder', 0, ttl=30)
    row('A1 prepare_effect(now=5) under lease that expired at 30',
        attempt(r.prepare_effect, c, 'eff-1', {'q': 1}, 5).split(':')[0], 'ACCEPTED')
    row('A1 mark_effect_dispatching(now=5), same lease',
        attempt(r.mark_effect_dispatching, c, 'eff-1', {'q': 1}, 5).split(':')[0], 'ACCEPTED')
    row('A1 phase after dispatch at a past clock',
        r.inspect_effect('eff-1')['phase'], 'DISPATCHING')
    # control: the same call with an honest clock must be refused
    r2 = fresh(R)
    r2.enqueue('t2', 'builder', 'effect', {'n': 3})
    c2 = r2.claim('builder', 0, ttl=30)
    row('A1 CONTROL prepare_effect(now=100), honest clock',
        attempt(r2.prepare_effect, c2, 'eff-2', {'q': 1}, 100), 'REFUSED:stale claim')
    # consequence: can a second holder reach the same task?
    row('A1 second claim after real expiry', repr(r.claim('builder', 100)), 'None',
        'the state machine, not the clock, is what blocks a second holder')
    row('A1 task state after the recovery pass', r.status('t1'), 'RECONCILE')
    r.close(); r2.close()

    # ---- A2  forged / replayed receipt: one provider evidence_id closes two
    #          distinct effects, because the replay guard scans one task's events.
    ra, dga, atta = dispatched(R, 'a', 'eff-a')
    ra.enqueue('b', 'builder', 'effect', {'n': 1})
    row('A2 first effect closed with RECEIPT-SHARED-0001',
        attempt(ra.reconcile_effect, 'eff-a', receipt('eff-a', dga, atta, 'RECEIPT-SHARED-0001')),
        'ACCEPTED:DONE')
    cb = ra.claim('builder', 2000, ttl=30)
    dgb = ra.prepare_effect(cb, 'eff-b', {'r': 'b'}, 2001)
    _, _, attb = ra.mark_effect_dispatching(cb, 'eff-b', {'r': 'b'}, 2001)
    assert ra.claim('seat-with-no-tasks', 4000) is None
    row('A2 second effect closed with the SAME evidence_id',
        attempt(ra.reconcile_effect, 'eff-b', receipt('eff-b', dgb, attb, 'RECEIPT-SHARED-0001')),
        'ACCEPTED:DONE', 'one receipt, two effects, both DONE')
    # control: the guard that does exist fires within one task
    rc, dgc, attc = dispatched(R, 'c', 'eff-c')
    rc.reconcile_effect('eff-c', receipt('eff-c', dgc, attc, 'RID-C', 'UNKNOWN'))
    row('A2 CONTROL same evidence_id reused within ONE task',
        attempt(rc.reconcile_effect, 'eff-c', receipt('eff-c', dgc, attc, 'RID-C', 'APPLIED')),
        'REFUSED:observation evidence identity conflict')
    ra.close(); rc.close()

    # mutation: widen the replay scan from one task to the whole events table.
    # This is the repair. The arm exists to prove the A2 rows measure the scan's
    # scope; if the anchor is gone the subject already carries the repair, which
    # is reported as NOT_APPLICABLE rather than silently passed or aborted on.
    mt = fixture(sub, [("SELECT data FROM events WHERE task=? AND kind LIKE 'EFFECT_RECONCILED_%'\",(task_id,)",
                        "SELECT data FROM events WHERE kind LIKE 'EFFECT_RECONCILED_%'\",()")])
    if mt is None:
        row('A2 MUTATION repository-wide replay scan refuses the shared receipt',
            'NOT_APPLICABLE', 'NOT_APPLICABLE',
            'the per-task scan is absent from this subject, so the repair is already in it; '
            'the A2 rows above are the verdict')
    else:
        M = runtime_of(mt, 'mut_a2')
        rm, dgm, attm = dispatched(M, 'a', 'eff-a')
        rm.enqueue('b', 'builder', 'effect', {'n': 1})
        rm.reconcile_effect('eff-a', receipt('eff-a', dgm, attm, 'RECEIPT-SHARED-0001'))
        cb = rm.claim('builder', 2000, ttl=30)
        dgb = rm.prepare_effect(cb, 'eff-b', {'r': 'b'}, 2001)
        _, _, attb = rm.mark_effect_dispatching(cb, 'eff-b', {'r': 'b'}, 2001)
        assert rm.claim('seat-with-no-tasks', 4000) is None
        row('A2 MUTATION repository-wide replay scan refuses the shared receipt',
            attempt(rm.reconcile_effect, 'eff-b', receipt('eff-b', dgb, attb, 'RECEIPT-SHARED-0001')),
            'REFUSED:observation evidence identity conflict',
            'the arm flips under the repair, so the arm measures the scan and not something else')
        rm.close()

    # ---- A3  shared oracle: which conjuncts of the verify gate can go false
    #          through the shipped worker.
    r = fresh(R)
    r.enqueue('b1', 'builder', 'build', {'n': 5})
    row('A3 build task result', str(r.run('builder', 0)), 'DONE')
    row('A3 child payload', r.db.execute("SELECT payload FROM tasks WHERE id='b1/verify'").fetchone()[0],
        '{"n":5,"value":25}')
    row('A3 verify task result', str(r.run('reviewer', 0)), 'DONE')
    row('A3 direct enqueue of a /verify identity with a wrong value',
        attempt(r.enqueue, 'x/verify', 'reviewer', 'verify', {'n': 5, 'value': 999}),
        'REFUSED:reserved internal task identity')
    r.close()
    bad = 0
    for n in range(0, 12):
        rr = fresh(R)
        rr.enqueue('t', 'builder', 'build', {'n': n})
        rr.run('builder', 0)
        got = rr.db.execute("SELECT payload FROM tasks WHERE id='t/verify'").fetchone()
        if got:
            p = json.loads(got[0])
            if p['value'] != p['n'] ** 2:
                bad += 1
        rr.close()
    row('A3 reachable child payloads with value != n**2, n=0..11', str(bad), '0',
        "the verify gate's value conjunct has no falsifying reachable input")
    # control: a conjunct of the SAME gate that IS live -- substitute the worker
    wt = fixture(sub, [("print(encode({'verified':p['value']==p['n']**2}))",
                        "print(encode({'verified':False}))")])
    if wt is None:
        row('A3 CONTROL verify with a worker that answers verified=False',
            'ARM_INERT', 'FAILED', "the worker's verify branch is not where this arm expects it")
    else:
        W = runtime_of(wt, 'worker_false')
        rw = fresh(W)
        rw.enqueue('b2', 'builder', 'build', {'n': 4})
        rw.run('builder', 0)
        row('A3 CONTROL verify with a worker that answers verified=False',
            str(rw.run('reviewer', 0)), 'FAILED',
            "the flag conjunct is live; so the gate is half decorative, not decorative")
        rw.close()

    # ---- A4  fail-open: complete() lacks the NULL-deadline guard _effect_claim has.
    r = fresh(R)
    r.enqueue('n1', 'builder', 'build', {'n': 2})
    c = r.claim('builder', 0, ttl=30)
    r.db.execute("UPDATE tasks SET deadline=NULL WHERE id=?", ('n1',)); r.db.commit()
    got = attempt(r.complete, c, {'exit': 0, 'stdout': json.dumps({'value': 4}), 'stderr': ''}, 1)
    row('A4 complete() with deadline NULL', got.split(':')[0], 'TYPEERROR',
        'state injected by direct SQL; reachability through the public API NOT ESTABLISHED')
    r.close()
    r = fresh(R)
    r.enqueue('n2', 'builder', 'effect', {'n': 2})
    c = r.claim('builder', 0, ttl=30)
    r.db.execute("UPDATE tasks SET deadline=NULL WHERE id=?", ('n2',)); r.db.commit()
    row('A4 prepare_effect() with deadline NULL, same injected state',
        attempt(r.prepare_effect, c, 'e2', {'q': 1}, 1), 'REFUSED:stale claim',
        'the structured refusal exists on one path and not the other')
    r.close()

    # ---- A5  authority: reconcile_effect takes no claim and no token.
    r, dg, att = dispatched(R, 'z', 'eff-z')
    row('A5 reconcile_effect called with no claim and no token',
        attempt(r.reconcile_effect, 'eff-z', receipt('eff-z', dg, att, 'RID-1')), 'ACCEPTED:DONE')
    row('A5 effect_id recoverable from the events table by any reader',
        str([json.loads(d)['effect_id'] for (d,) in
             r.db.execute("SELECT data FROM events WHERE kind='EFFECT_PREPARED'")]), "['eff-z']")
    r.close()
    r, dg, att = dispatched(R, 'y', 'eff-y')
    row('A5 CONTROL same call with a wrong request digest',
        attempt(r.reconcile_effect, 'eff-y', receipt('eff-y', 'f' * 64, att, 'RID-2')),
        'REFUSED:effect identity/request digest mismatch')
    r.close()

    fails = [t for t in ROWS if t[1] != t[2]]
    width = max(len(t[0]) for t in ROWS)
    for name, got, exp, note in ROWS:
        mark = 'ok  ' if got == exp else 'FAIL'
        print('[%s] %-*s  %s' % (mark, width, name, got))
        if got != exp:
            print('%*s  expected: %s' % (width + 7, '', exp))
        if note:
            print('%*s  -- %s' % (width + 7, '', note))
    print()
    print('ROWS %d  MATCHED %d  FAILED %d' % (len(ROWS), len(ROWS) - len(fails), len(fails)))
    print('SUBJECT_FILES_READ %d' % read)
    if fails:
        print('RESULT=MISMATCH -- the subject moved or an arm is inert; read the rows.')
        return 1
    print('RESULT=AS_RECORDED over five named routes against the pinned subject. '
          'Not an enumeration of the API and not a claim about any other route.')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print('usage: claude_rev_425_r02_effect_adversarial.py <cognitive_runtime_pilot dir>')
        print('SUBJECT_UNREAD=UNVERIFIED')
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
