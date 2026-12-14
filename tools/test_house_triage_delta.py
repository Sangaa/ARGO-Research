import unittest
from house_triage_delta import compare

def snap(**kw):
    r = dict(url="https://example.invalid/pr/1", head="h", base="b", target="main", checks=["SUCCESS"], next_actions=["SYNC_TARGET_AND_REVALIDATE"])
    r.update(kw)
    return {"observations":[r]}

class DeltaTests(unittest.TestCase):
    def test_unchanged(self):
        self.assertEqual(compare(snap(),snap())["observations"][0]["status"],"UNCHANGED_NO_REPEAT_OF_SAME_CHECK")
    def test_new_head(self):
        r=compare(snap(),snap(head="new"))["observations"][0]
        self.assertEqual(r["changed_fields"],["head"])
        self.assertEqual(r["authority"],"NONE")
    def test_base_change(self):
        self.assertEqual(compare(snap(),snap(base="new"))["observations"][0]["changed_fields"],["base"])
    def test_check_change(self):
        self.assertEqual(compare(snap(),snap(checks=["FAILURE"]))["observations"][0]["changed_fields"],["checks"])
    def test_absence(self):
        self.assertEqual(compare(snap(),{"observations":[]})["observations"][0]["status"],"NOT_OBSERVED_VERIFY_DISPOSITION")
    def test_new(self):
        self.assertEqual(compare({"observations":[]},snap())["observations"][0]["status"],"NEW_OBSERVATION")
    def test_duplicate(self):
        s=snap()
        s["observations"]*=2
        with self.assertRaises(ValueError): compare(s,snap())
    def test_cap(self):
        s=snap()
        s["possibly_truncated"]=True
        self.assertTrue(compare(s,snap())["coverage_incomplete"])

if __name__=="__main__":
    unittest.main()
