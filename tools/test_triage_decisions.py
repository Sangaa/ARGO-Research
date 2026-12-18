"""Capture state transitions even when the suggested next action is unchanged."""
import unittest

from house_closure_triage import classify
from house_triage_delta import compare


def observed(**fields):
    pr = dict(url="https://example.invalid/pull/1", headRefOid="a"*40,
              baseRefOid="b"*40, baseRefName="main", isDraft=False,
              mergeStateStatus="CLEAN",
              statusCheckRollup=[dict(name="tests", conclusion="SUCCESS")])
    pr.update(fields)
    return {"observations": [dict(classify(pr), origin="api")]}


class DecisionTests(unittest.TestCase):
    def test_same_action_distinct_evidence(self):
        for field, old, new, key in [
            ("reviewDecision", "REVIEW_REQUIRED", "CHANGES_REQUESTED", "review_decision"),
            ("reviewDecision", "APPROVED", None, "review_decision"),
            ("mergeStateStatus", "BLOCKED", "UNKNOWN", "merge_state"),
            ("mergeStateStatus", "UNSTABLE", "BLOCKED", "merge_state"),
        ]:
            with self.subTest(old=old, new=new):
                before = observed(**{field: old})
                after = observed(**{field: new})
                row = compare(before, after)["observations"][0]
                self.assertEqual(row["status"], "CHANGED_REVALIDATE")
                self.assertEqual(row["changed_fields"], [key])
                self.assertEqual(row["authority"], "NONE")

    def test_no_change(self):
        a = observed(reviewDecision="REVIEW_REQUIRED")
        self.assertEqual(compare(a, a)["observations"][0]["changed_fields"], [])


if __name__ == "__main__":
    unittest.main()
