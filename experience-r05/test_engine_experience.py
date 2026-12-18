import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from runtime import Runtime,encode,digest
HIT='a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201'
OTHER='handoff-readback-is-not-behavioral-transfer-20261128'
QUERY='truthiness coercion guard'
class Integration(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.p=Path(self.t.name)/'db'
        self.r=Runtime(self.p)
        self.addCleanup(lambda:self.r.close())
    def enqueue(self,query,card):
        payload={'n':3,'value':9,'experience_query':query,'experience_card':card}
        self.r.enqueue('t','reviewer','verify',payload)
        return payload
    def reopen(self):
        self.r.close();self.r=Runtime(self.p)
    def snapshot(self):
        return list(self.r.db.iterdump())
    def event(self,kind):
        rows=self.r.db.execute('SELECT data FROM events WHERE task=? AND kind=?',('t',kind)).fetchall()
        self.assertEqual(len(rows),1)
        return json.loads(rows[0][0])
    def refusal(self,query,card,reason):
        payload=self.enqueue(query,card)
        with patch('runtime.subprocess.run',side_effect=AssertionError('worker must not run')) as worker:
            self.assertEqual(self.r.run('reviewer',100),'NO_EXPERIENCE')
            worker.assert_not_called()
        receipt=self.event('EXPERIENCE_DECISION_V1')
        self.assertEqual(receipt['reason'],reason)
        self.assertEqual(receipt['mode'],'FULL_LIBRARY_MODULE')
        self.assertIs(receipt['full_library_module_executed'],True)
        self.assertEqual(receipt['identity']['payload_sha256'],digest(encode(payload)))
        self.reopen()
        c=('t','verify',payload,receipt['identity']['claim_token'])
        before=self.snapshot()
        self.assertEqual(self.r.read_experience_receipt(c),receipt)
        for fake in (('t','build',payload,c[3]),('t','verify',{**payload,'n':True},c[3]),('t','verify',payload,'wrong')):
            with self.assertRaises(ValueError):self.r.read_experience_receipt(fake)
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.r.status('t'),'NO_EXPERIENCE')
        self.assertIsNone(self.r.claim('reviewer',101))
        self.assertEqual(self.r.db.execute("SELECT count(*) FROM events WHERE kind='WORKER_DISPATCH_BOUNDARY_COMMITTED'").fetchone()[0],0)
    def test_shared_run_empty(self): self.refusal('qzjxv_argo_425_absent',HIT,'NO_CANDIDATES')
    def test_shared_run_selected_missing(self): self.refusal(QUERY,OTHER,'SELECTED_CARD_NOT_RETRIEVED')
    def test_shared_run_hit(self):
        self.enqueue(QUERY,HIT)
        self.assertEqual(self.r.run('reviewer',100),'DONE')
        self.reopen()
        decision=self.event('EXPERIENCE_DECISION_V1')
        boundary=self.event('WORKER_DISPATCH_BOUNDARY_COMMITTED')
        done=self.event('DONE')
        self.assertEqual(decision['selected']['id'],HIT)
        self.assertEqual(boundary['experience_receipt_sha256'],digest(encode(decision)))
        self.assertEqual(done['experience_receipt_sha256'],digest(encode(decision)))
        self.assertEqual(self.r.status('t'),'DONE')
    def test_direct_complete_and_effect_cannot_bypass(self):
        self.enqueue(QUERY,HIT)
        c=self.r.claim('reviewer',100)
        before=self.snapshot()
        with self.assertRaisesRegex(ValueError,'experience receipt required'): self.r.complete(c,{'exit':0,'stdout':'{"verified":true}','stderr':''},101)
        with self.assertRaisesRegex(ValueError,'not supported'): self.r.prepare_effect(c,'fx',{},101)
        with self.assertRaisesRegex(ValueError,'full search required'):
            self.r.record_no_experience(c,query='absent',selected_card_id=HIT,reason='NO_CANDIDATES',candidate_ids=[],search_source_blob='a'*40,search_core_blob='b'*40,search_mode='BOUNDED_LIBRARY_CARDS_CORE',now=101)
        self.assertEqual(self.snapshot(),before)
    def test_legacy_refusal_remains_bounded(self):
        import importlib.util
        self.r.close()
        spec=importlib.util.spec_from_file_location('maat_legacy',Path(__file__).parent/'legacy_noexperience.py')
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        self.r=mod.Runtime(self.p)
        self.r.enqueue('t','reviewer','verify',{'n':3,'value':9})
        c=self.r.claim('reviewer',100)
        args=dict(query='absent',selected_card_id=HIT,reason='NO_CANDIDATES',candidate_ids=[],search_source_blob='a'*40,search_core_blob='b'*40,search_mode='BOUNDED_LIBRARY_CARDS_CORE',now=101)
        receipt=self.r.record_no_experience(c,**args)
        self.reopen();before=self.snapshot()
        self.assertEqual(self.r.record_no_experience(c,**args),receipt)
        self.assertIs(receipt['full_library_module_executed'],False)
        with self.assertRaises(ValueError):self.r.record_no_experience(('t','build',c[2],c[3]),**args)
        self.assertEqual(self.snapshot(),before)
if __name__=='__main__':unittest.main(verbosity=2)
