"""Changed-path probes on the local candidate only; no real provider or worker."""
import sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))  # runs under python3 -I
import json, sqlite3, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from runtime import Runtime, encode, digest

REQ={'x':1,'y':2}
EFFECT='fx'
TASK='t'

def snapshot(rt):
    return tuple(tuple(rt.db.execute('SELECT * FROM '+table+' ORDER BY rowid').fetchall())
                 for table in ('tasks','events','effect_intents'))

def observation(attempt,outcome,evidence_id):
    return {'effect_id':EFFECT,'request_sha256':digest(encode(REQ)),
            'attempt':attempt,'outcome':outcome,
            'proof_type':{'APPLIED':'EFFECT_RECEIPT','NOT_APPLIED_FINAL':'FINAL_NON_ACCEPTANCE',
                          'UNKNOWN':'INDETERMINATE_QUERY'}[outcome],
            'evidence_id':evidence_id,'authoritative':True}

class Delta(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'runtime.db'
        self.r=Runtime(self.path)
        self.addCleanup(lambda:self.r.close())
        self.worker=patch('runtime.subprocess.run',side_effect=AssertionError('worker must not run'))
        self.mock=self.worker.start()
        self.addCleanup(self.worker.stop)
        self.addCleanup(lambda:self.mock.assert_not_called())
        self.r.enqueue(TASK,'worker','external',REQ)
    def reopen(self):
        self.r.close()
        self.r=Runtime(self.path)
    def reject(self,method,*args,match=None):
        before=snapshot(self.r)
        with self.assertRaisesRegex(ValueError,match or '.+'):
            method(*args)
        self.assertEqual(snapshot(self.r),before)
    def expire(self,at):
        self.assertIsNone(self.r.claim('worker',at))
        self.assertEqual(self.r.status(TASK),'RECONCILE')
    def first_release(self,dispatched):
        claim=self.r.claim('worker',100,ttl=5)
        self.r.prepare_effect(claim,EFFECT,REQ,101)
        first_dispatch=None
        if dispatched:
            first_dispatch=self.r.mark_effect_dispatching(claim,EFFECT,REQ,102)
            self.assertEqual(first_dispatch[2],1)
        self.expire(106)
        obs=observation(first_dispatch[2],'NOT_APPLIED_FINAL','final-1') if dispatched else None
        self.assertEqual(self.r.reconcile_effect(EFFECT,obs),'READY')
        before=snapshot(self.r)
        self.assertEqual(self.r.reconcile_effect(EFFECT,obs),'READY')
        self.assertEqual(snapshot(self.r),before)
        return first_dispatch
    def test_lease_fence_full_identity_two_connections(self):
        a=self.r
        b=Runtime(self.path)
        self.addCleanup(b.close)
        old=a.claim('worker',100,ttl=5)
        self.reject(a.prepare_effect,old,EFFECT,REQ,105,match='stale claim')
        a.prepare_effect(old,EFFECT,REQ,101)
        self.reject(a.mark_effect_dispatching,old,EFFECT,REQ,105,match='stale claim')
        self.assertIsNone(b.claim('worker',106))
        self.assertEqual(b.reconcile_effect(EFFECT,None),'READY')
        live=b.claim('worker',107,ttl=5)
        self.assertNotEqual(old[3],live[3])
        for method in (a.prepare_effect,a.mark_effect_dispatching):
            self.reject(method,old,EFFECT,REQ,108,match='stale claim')
        for method in (b.prepare_effect,b.mark_effect_dispatching):
            for fake in ((live[0],'build',live[2],live[3]),
                         (live[0],live[1],{'x':True,'y':2},live[3])):
                self.reject(method,fake,EFFECT,REQ,108,match='claim content mismatch')
            self.reject(method,live,'wrong-fx',REQ,108,match='effect identity/request conflict')
            self.reject(method,live,EFFECT,{'x':9},108,match='effect identity/request conflict')
        self.assertEqual(b.prepare_effect(live,EFFECT,{'y':2,'x':1},108),digest(encode(REQ)))
        self.assertEqual(b.mark_effect_dispatching(live,EFFECT,REQ,108),(EFFECT,digest(encode(REQ)),1))
        self.reject(b.mark_effect_dispatching,live,EFFECT,REQ,109,match='reconciliation required')
        self.assertEqual(b.inspect_effect(EFFECT)['phase'],'DISPATCHING')
        self.assertEqual(sum(e[2]=='EFFECT_DISPATCHING' for e in snapshot(b)[1]),1)
    def test_stale_generation_no_third_attempt_until_fresh_release(self):
        first_dispatch=self.first_release(True)
        claim=self.r.claim('worker',107,ttl=5)
        self.r.prepare_effect(claim,EFFECT,REQ,108)
        second_dispatch=self.r.mark_effect_dispatching(claim,EFFECT,REQ,108)
        self.assertEqual(second_dispatch[2],2)
        self.reopen()
        self.expire(113)
        unknown=observation(second_dispatch[2],'UNKNOWN','unknown-2')
        self.assertEqual(self.r.reconcile_effect(EFFECT,unknown),'RECONCILE')
        before=snapshot(self.r)
        self.assertEqual(self.r.reconcile_effect(EFFECT,unknown),'RECONCILE')
        self.assertEqual(snapshot(self.r),before)
        self.reject(self.r.reconcile_effect,EFFECT,observation(first_dispatch[2],'NOT_APPLIED_FINAL','final-1'),match='stale dispatch observation')
        self.reject(self.r.reconcile_effect,EFFECT,observation(second_dispatch[2],'NOT_APPLIED_FINAL','final-1'),match='observation evidence identity conflict')
        self.reject(self.r.reconcile_effect,EFFECT,observation(True,'NOT_APPLIED_FINAL','bool-attempt'),match='positive integer')
        self.assertIsNone(self.r.claim('worker',114))
        self.reopen()
        self.assertEqual(self.r.status(TASK),'RECONCILE')
        self.assertEqual(self.r.inspect_effect(EFFECT)['attempt'],2)
        fresh=observation(second_dispatch[2],'NOT_APPLIED_FINAL','final-2')
        self.assertEqual(self.r.reconcile_effect(EFFECT,fresh),'READY')
        self.reopen()
        before=snapshot(self.r)
        self.assertEqual(self.r.reconcile_effect(EFFECT,fresh),'READY')
        self.assertEqual(snapshot(self.r),before)
        history=[json.loads(e[3]) for e in snapshot(self.r)[1] if e[2]=='EFFECT_RECONCILED_NOT_APPLIED_FINAL']
        self.assertEqual([(e['attempt'],e['evidence_id']) for e in history],[(1,'final-1'),(2,'final-2')])
        self.assertEqual(self.r.inspect_effect(EFFECT)['observation'],fresh)
        new=self.r.claim('worker',115,ttl=5)
        self.r.prepare_effect(new,EFFECT,REQ,116)
        self.assertEqual(self.r.mark_effect_dispatching(new,EFFECT,REQ,116)[2],3)
    def repeated_release(self,dispatched):
        self.first_release(dispatched)
        prior=self.r.inspect_effect(EFFECT)
        for now in (107,114):
            claim=self.r.claim('worker',now,ttl=5)
            self.r.prepare_effect(claim,EFFECT,REQ,now+1)
            self.reopen()
            self.expire(now+6)
            self.assertEqual(self.r.reconcile_effect(EFFECT,None),'READY')
            self.assertEqual(self.r.inspect_effect(EFFECT),prior)
            self.reopen()
            before=snapshot(self.r)
            self.assertEqual(self.r.reconcile_effect(EFFECT,None),'READY')
            self.assertEqual(snapshot(self.r),before)
        events=snapshot(self.r)[1]
        self.assertEqual(sum(e[2]=='EFFECT_RECONCILED_NOT_APPLIED_FINAL' for e in events),1)
        self.assertEqual(sum(e[2]=='UNDISPATCHED_LEASE_RELEASED' for e in events),2)
        self.assertEqual(self.r.status(TASK),'READY')
    def test_repeated_undispatched_release_attempt_zero(self):
        self.repeated_release(False)
    def test_repeated_undispatched_release_attempt_one(self):
        self.repeated_release(True)
    def new_marker_control(self,dispatched):
        self.first_release(dispatched)
        claim=self.r.claim('worker',107,ttl=5)
        self.r.prepare_effect(claim,EFFECT,REQ,108)
        expected=2 if dispatched else 1
        dispatch=self.r.mark_effect_dispatching(claim,EFFECT,REQ,108)
        self.assertEqual(dispatch[2],expected)
        self.reopen()
        self.expire(113)
        self.reject(self.r.reconcile_effect,EFFECT,None,match='authoritative adapter observation required')
        self.assertIsNone(self.r.claim('worker',114))
        self.assertEqual(self.r.inspect_effect(EFFECT)['attempt'],expected)
        self.r.enqueue('unrelated','other','build',{'n':2})
        self.assertEqual(self.r.claim('other',114)[0],'unrelated')
        self.assertEqual(self.r.status(TASK),'RECONCILE')
        # Changed observation schema should not break the current-generation
        # positive receipt path (synthetic, no provider execution).
        applied=observation(dispatch[2],'APPLIED','applied-current')
        self.assertEqual(self.r.reconcile_effect(EFFECT,applied),'DONE')
        self.reopen()
        before=snapshot(self.r)
        self.assertEqual(self.r.reconcile_effect(EFFECT,applied),'DONE')
        self.assertEqual(snapshot(self.r),before)
        self.assertEqual(self.r.inspect_effect(EFFECT)['observation'],applied)
    def test_new_marker_quarantines_after_predispatch_release(self):
        self.new_marker_control(False)
    def test_new_marker_quarantines_after_final_release(self):
        self.new_marker_control(True)
    def test_legacy_unbound_release_is_not_silently_promoted(self):
        # Make old-schema historical row via the exact baseline module, not a
        # handcrafted replacement. This is a migration safety control.
        import importlib.util
        spec=importlib.util.spec_from_file_location('baseline',Path(__file__).resolve().parent/'baseline'/'runtime.py')
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.r.close()
        old=mod.Runtime(self.path)
        old_claim=old.claim('worker',100,ttl=5)
        old.prepare_effect(TASK,EFFECT,REQ)
        old.mark_effect_dispatching(TASK)
        self.assertIsNone(old.claim('worker',106))
        legacy=observation(1,'NOT_APPLIED_FINAL','legacy-final')
        del legacy['attempt']
        self.assertEqual(old.reconcile_effect(EFFECT,legacy),'READY')
        old.close()
        self.r=Runtime(self.path)
        self.reject(self.r.reconcile_effect,EFFECT,None,match='prior release is not generation-bound')
        live=self.r.claim('worker',107,ttl=5)
        self.reject(self.r.prepare_effect,live,EFFECT,REQ,108,match='prior release is not generation-bound')
        self.reject(self.r.mark_effect_dispatching,live,EFFECT,REQ,108,match='prior release is not generation-bound')
        self.expire(113)
        self.reject(self.r.reconcile_effect,EFFECT,None,match='prior release is not generation-bound')
        self.assertEqual(self.r.status(TASK),'RECONCILE')
        self.assertEqual(self.r.inspect_effect(EFFECT)['attempt'],1)

if __name__=='__main__':
    print('Python',sys.version.split()[0],'SQLite',sqlite3.sqlite_version,flush=True)
    unittest.main(verbosity=2)
