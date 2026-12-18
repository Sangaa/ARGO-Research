import tempfile, unittest, json
from pathlib import Path
from unittest.mock import patch
from runtime import Runtime
class Eligibility(unittest.TestCase):
 def test_source_only_terminal_refusal(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'db'; r=Runtime(p)
   payload={'n':3,'value':9,'experience_query':'handoff behavioral transfer','experience_card':'handoff-readback-is-not-behavioral-transfer-20261128'}
   r.enqueue('t','reviewer','verify',payload)
   with patch('runtime.subprocess.run') as worker:
    self.assertEqual(r.run('reviewer',100),'NO_EXPERIENCE');worker.assert_not_called()
   receipt=json.loads(r.db.execute("SELECT data FROM events WHERE kind='EXPERIENCE_DECISION_V1'").fetchone()[0]);r.close();r=Runtime(p)
   self.assertEqual(receipt['reason'],'SELECTED_CARD_NOT_ELIGIBLE');self.assertEqual(receipt['rejected_candidate']['status'],'SOURCE_ONLY');self.assertIsNone(receipt['selected'])
   self.assertEqual(r.read_experience_receipt(('t','verify',payload,receipt['identity']['claim_token'])),receipt)
   self.assertIsNone(r.claim('reviewer',101));r.close()
