#!/usr/bin/env python3
"""Break attempt on #425 — the ARGO cognitive runtime pilot.

Assigned role in the request: try to break the system and find FALSE PASSES.
Four attempts are made below, each one run rather than argued. The subject is
in an open draft request and is not on main, so this script takes the directory
holding runtime.py and refuses with UNVERIFIED when it is absent.

    python3 -I claude_break_425_effect_proof_20261216.py <dir holding runtime.py>
"""
import os, sys, tempfile
from pathlib import Path

def main(argv) -> int:
    d = os.path.normpath(argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), '..', 'tools',
        'cognitive_runtime_pilot'))
    if not os.path.isfile(os.path.join(d, 'runtime.py')):
        print('UNVERIFIED: runtime.py not found in %s; #425 is a draft and is '
              'not on main, so point this at a tree that holds it' % d)
        return 2
    sys.path.insert(0, d)
    from runtime import Runtime
    found = []

    def fresh():
        t = tempfile.TemporaryDirectory()
        return t, Runtime(Path(t.name) / 'r.sqlite')

    # ---------------------------------------------------------------- 1
    # The runtime treats the PREPARED phase as PROOF that no external effect
    # happened: "The durable protocol forbids external dispatch until
    # DISPATCHING is committed. PREPARED therefore proves the dispatch call was
    # never entered." The runtime cannot enforce that, because the dispatch
    # happens in the caller. A caller that dispatches first and dies loses the
    # effect's only record, and the runtime then declares it never happened.
    print('1) a caller that dispatches before marking DISPATCHING, then dies')
    t, r = fresh()
    r.enqueue('pay', 'builder', 'build', {'n': 7})
    tid = r.claim('builder', 1)[0]
    r.prepare_effect(tid, 'eff-1', {'to': 'someone', 'amount': 100})
    world = ['EFFECT APPLIED']          # it really happened, outside
    r.close()
    t2 = t
    r = Runtime(Path(t2.name) / 'r.sqlite')
    r.claim('builder', 200)             # lease expires -> RECONCILE
    verdict = r.reconcile_effect('eff-1', None)
    if r.claim('builder', 300):
        world.append('EFFECT APPLIED')  # the retry applies it again
    dup = world.count('EFFECT APPLIED') > 1
    print('   reconcile said %s, task went to %s, effect applied %d time(s)'
          % (r.inspect_effect('eff-1')['observation']['outcome'], verdict,
             world.count('EFFECT APPLIED')))
    print('   %s' % ('DUPLICATE EXTERNAL EFFECT' if dup else 'no duplication'))
    if dup:
        found.append('pre-dispatch marker permits a duplicate external effect')
    r.close()

    # ---------------------------------------------------------------- 2
    # The record the runtime writes for itself is shaped exactly like an
    # adapter's authoritative observation.
    print('\n2) what that record claims about its own authority')
    t, r = fresh()
    r.enqueue('b', 'builder', 'build', {'n': 7})
    r.claim('builder', 1)
    r.prepare_effect('b', 'eff', {})
    r.claim('builder', 200)
    r.reconcile_effect('eff', None)
    obs = r.inspect_effect('eff')['observation']
    print('   outcome=%r proof_type=%r authoritative=%r'
          % (obs['outcome'], obs['proof_type'], obs['authoritative']))
    selfissued = obs['authoritative'] is True
    print('   %s' % ('MARKED AUTHORITATIVE though nothing was observed'
                     if selfissued else 'not marked authoritative'))
    if selfissued:
        found.append('a self-issued record is marked authoritative')
    r.close()

    # ---------------------------------------------------------------- 3
    # The distinct proof_type is recorded but changes no decision.
    print('\n3) does the distinct proof_type change the outcome?')
    t, r = fresh()
    r.enqueue('c', 'builder', 'build', {'n': 7})
    r.claim('builder', 1)
    r.prepare_effect('c', 'e2', {})
    r.claim('builder', 200)
    self_state = r.reconcile_effect('e2', None)
    r.close()
    t, r = fresh()
    r.enqueue('c', 'builder', 'build', {'n': 7})
    r.claim('builder', 1)
    sha = r.prepare_effect('c', 'e3', {})
    r.mark_effect_dispatching('c')
    r.claim('builder', 200)
    adapter_state = r.reconcile_effect('e3', {
        'effect_id': 'e3', 'request_sha256': sha, 'outcome': 'NOT_APPLIED_FINAL',
        'proof_type': 'FINAL_NON_ACCEPTANCE', 'evidence_id': 'adapter-ref-99',
        'authoritative': True})
    same = self_state == adapter_state
    print('   self-issued marker -> %s | real adapter proof -> %s'
          % (self_state, adapter_state))
    print('   %s' % ('IDENTICAL: the proof_type is recorded but decides nothing'
                     if same else 'the two are told apart'))
    if same:
        found.append('proof_type is recorded but does not affect the decision')
    r.close()

    # ---------------------------------------------------------------- 4
    # A plain task with no effect intent: once its lease expires it is in
    # RECONCILE and nothing in the API moves it out. Reported independently by
    # HERMUZ; confirmed here by trying every exit.
    print('\n4) a plain task whose lease expires: every way out, tried')
    t, r = fresh()
    r.enqueue('a', 'builder', 'build', {'n': 7})
    r.claim('builder', 1)
    r.claim('builder', 200)
    outs = {'claim again': r.claim('builder', 300) is not None}
    try:
        r.reconcile_effect('a', None)
        outs['reconcile_effect'] = True
    except Exception:
        outs['reconcile_effect'] = False
    try:
        r.enqueue('a', 'builder', 'build', {'n': 7})
        outs['re-enqueue'] = r.status('a') != 'RECONCILE'
    except Exception:
        outs['re-enqueue'] = False
    stuck = r.status('a') == 'RECONCILE' and not any(outs.values())
    for k, v in outs.items():
        print('   %-16s %s' % (k, 'recovered' if v else 'no'))
    print('   %s' % ('STUCK: no path out of RECONCILE' if stuck else 'recoverable'))
    if stuck:
        found.append('a plain task is stuck in RECONCILE with no exit')
    r.close()

    print('\nRESULT=%s' % ('FINDINGS: ' + '; '.join(found) if found else 'NO_FINDINGS'))
    print('MEASURED by running the runtime from #425 head')
    print('  b905cdaa4ce2de328d2169be573dfd46da8714ed. Finding 1 violates the')
    print('  protocol the comment states, deliberately: the point is that the')
    print('  runtime cannot enforce it and records the assumption as evidence.')
    print('SCOPE: four attempts on one file. NOT a full review of #425, nothing')
    print('  about concurrency under real parallelism, and no claim that these')
    print('  are the only false passes in it.')
    return 1 if found else 0

if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
