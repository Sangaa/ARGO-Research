"""Regression cases for the #152 check substitution."""
import unittest

import pathlib as _pathlib, sys as _sys  # noqa: E402
# Moved here from tools/ on 2026-12-18: the gate collects tests/test_*.py, so
# while these lived beside their subject nothing ever ran them. The subject
# still lives in tools/, hence the path insert that every other module here uses.
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent.parent / "tools"))
from house_closure_triage import classify
from house_triage_delta import compare


def snapshot(*checks):
    row = classify(dict(url="https://example.invalid/pr/152",
                        headRefOid="a"*40, baseRefOid="b"*40,
                        baseRefName="main", mergeStateStatus="CLEAN",
                        isDraft=False, statusCheckRollup=list(checks)))
    return {"observations": [dict(row, origin="api")]}


class IdentityTests(unittest.TestCase):
    def test_green_replacement(self):
        green = dict(name="tests", workflowName="ci", conclusion="SUCCESS")
        for change in (dict(name="other"), dict(workflowName="other"),
                       dict(app={"id": 1}), dict(databaseId=17)):
            with self.subTest(change=change):
                result = compare(snapshot(green), snapshot(dict(green, **change)))
                row = result["observations"][0]
                self.assertEqual(row["status"], "CHANGED_REVALIDATE")
                self.assertEqual(row["changed_fields"], ["check_bindings"])
                self.assertEqual(row["authority"], "NONE")

    def test_legacy_context(self):
        a = snapshot(dict(context="lint", state="SUCCESS"))
        b = snapshot(dict(context="build", state="SUCCESS"))
        self.assertEqual(compare(a, b)["observations"][0]["status"], "CHANGED_REVALIDATE")

    def test_order_and_state_assignment(self):
        a = dict(name="a", conclusion="SUCCESS")
        b = dict(name="b", conclusion="FAILURE")
        old = snapshot(a, b)
        self.assertFalse(compare(old, snapshot(b, a))["observations"][0]["changed_fields"])
        swapped = snapshot(dict(a, name="b"), dict(b, name="a"))
        self.assertIn("check_bindings", compare(old, swapped)["observations"][0]["changed_fields"])

    def test_duplicates_and_legacy_snapshot(self):
        c = dict(name="tests", conclusion="SUCCESS")
        current = snapshot(c, c)
        self.assertEqual(len(current["observations"][0]["check_bindings"]), 2)
        old = snapshot(c, c)
        del old["observations"][0]["check_bindings"]
        self.assertEqual(compare(old, current)["observations"][0]["status"], "CHANGED_REVALIDATE")


if __name__ == "__main__":
    unittest.main()
