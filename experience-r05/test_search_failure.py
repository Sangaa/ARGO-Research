import tempfile, unittest, json
from pathlib import Path
from unittest.mock import patch
from runtime import Runtime
from test_engine_experience import HIT, QUERY
class SearchFailure(unittest.TestCase):
    def test_failure_durable(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db'; r=Runtime(p)
            r.enqueue('t','reviewer','verify',{'n':3,'value':9,'experience_query':QUERY,'experience_card':HIT})
            with patch('library_search_receipt.search_receipt',side_effect=OSError('synthetic read failure')), patch('runtime.subprocess.run') as worker:
                self.assertEqual(r.run('reviewer',100),'SEARCH_FAILED'); worker.assert_not_called()
            r.close(); r=Runtime(p)
            self.assertEqual(r.status('t'),'SEARCH_FAILED'); self.assertIsNone(r.claim('reviewer',200))
            events=r.db.execute('select kind,data from events where task=? order by id',('t',)).fetchall()
            self.assertEqual([x[0] for x in events],['ENQUEUED','CLAIMED','EXPERIENCE_SEARCH_FAILED'])
            self.assertEqual(json.loads(events[-1][1])['error'],'synthetic read failure'); r.close()
    def test_expired_failure_cannot_mutate(self):
        with tempfile.TemporaryDirectory() as d:
            r=Runtime(Path(d)/'db'); r.enqueue('t','reviewer','verify',{'n':3,'value':9,'experience_query':QUERY,'experience_card':HIT}); c=r.claim('reviewer',100); before=list(r.db.iterdump())
            with patch('library_search_receipt.search_receipt',side_effect=OSError('synthetic')):
                with self.assertRaisesRegex(ValueError,'stale claim'): r._commit_experience(c,lambda:131)
            self.assertEqual(before,list(r.db.iterdump())); r.close()
