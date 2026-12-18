import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from runtime import Runtime, encode, digest
from test_engine_experience import HIT, QUERY
class ChildPolicy(unittest.TestCase):
    def test_child_requires_fresh_decision(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db'; r=Runtime(p)
            r.enqueue('b','builder','build',{'n':3,'experience_query':QUERY,'experience_card':HIT})
            self.assertEqual(r.run('builder',100),'DONE'); r.close(); r=Runtime(p)
            def event(task,kind):
                return json.loads(r.db.execute('select data from events where task=? and kind=?',(task,kind)).fetchone()[0])
            parent=event('b','EXPERIENCE_DECISION_V1')
            self.assertEqual(event('b/verify','ENQUEUED')['parent_experience_receipt_sha256'],digest(encode(parent)))
            c=r.claim('reviewer',101); self.assertEqual(c[2]['experience_card'],HIT); self.assertEqual(c[2]['experience_query'],QUERY)
            before=list(r.db.iterdump())
            with self.assertRaisesRegex(ValueError,'experience receipt required'): r.complete(c,{'exit':0,'stdout':'{"verified":true}','stderr':''},102)
            self.assertEqual(before,list(r.db.iterdump()))
            decision=r._commit_experience(c,lambda:102)
            self.assertEqual(decision['decision'],'FOUND'); self.assertNotEqual(decision['identity'],parent['identity'])
            r.close(); r=Runtime(p); self.assertEqual(r.read_experience_receipt(c),decision); r.close()
    def test_legacy_child_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            r=Runtime(Path(d)/'db');r.enqueue('b','builder','build',{'n':3});self.assertEqual(r.run('builder',100),'DONE');self.assertEqual(r.run('reviewer',101),'DONE');r.close()
if __name__=='__main__':unittest.main()
