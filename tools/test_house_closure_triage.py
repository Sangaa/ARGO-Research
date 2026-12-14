import unittest
from house_closure_triage import classify

class T(unittest.TestCase):
    def base(self, **kw):
        p=dict(number=1,headRefOid="h",baseRefOid="b",baseRefName="main",isDraft=False,mergeStateStatus="CLEAN",statusCheckRollup=[{"conclusion":"SUCCESS"}])
        p.update(kw)
        return classify(p)
    def test_clean_not_authority(self):
        self.assertEqual(self.base()["next_actions"],["INSPECT_EXACT_EVIDENCE_AND_HOLD"])
        self.assertEqual(self.base()["authority"],"NONE")
    def test_green_stale(self):
        self.assertIn("SYNC_TARGET_AND_REVALIDATE",self.base(mergeStateStatus="BEHIND")["next_actions"])
    def test_draft(self):
        self.assertIn("INSPECT_DRAFT_DISPOSITION",self.base(isDraft=True)["next_actions"])
    def test_target(self):
        self.assertIn("PRESERVE_EXPLICIT_TARGET",self.base(baseRefName="feature")["next_actions"])
    def test_empty(self):
        self.assertIn("RETRIEVE_REQUIRED_CHECKS",self.base(statusCheckRollup=[])["next_actions"])
    def test_failure(self):
        self.assertIn("INSPECT_FAILED_CHECK",self.base(statusCheckRollup=[{"conclusion":"FAILURE"}])["next_actions"])
    def test_pending(self):
        self.assertIn("WAIT_OR_INSPECT_PENDING_CHECK",self.base(statusCheckRollup=[{"status":"QUEUED"}])["next_actions"])
    def test_conflict(self):
        self.assertIn("RECONCILE_CONFLICT",self.base(mergeStateStatus="DIRTY")["next_actions"])
    def test_missing_binding(self):
        self.assertIn("RETRIEVE_HEAD_AND_BASE",self.base(baseRefOid=None)["next_actions"])
    def test_skipped_only(self):
        self.assertIn("NO_SUCCESS_CHECK_OBSERVED",self.base(statusCheckRollup=[{"conclusion":"SKIPPED"}])["next_actions"])
if __name__=="__main__":
    unittest.main()
