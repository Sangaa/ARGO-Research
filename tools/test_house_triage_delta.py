import unittest
from house_triage_delta import compare

def snap(**kw):
    # `origin` added 2026-12-14: an observation now declares how it was obtained.
    # The fixture says "read" because that is what it models -- a real reading.
    # Every assertion below is unchanged; only the fixture gained the field.
    r = dict(url="https://example.invalid/pr/1", head="h", base="b", target="main", checks=["SUCCESS"], next_actions=["SYNC_TARGET_AND_REVALIDATE"], origin="read")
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

class ProvenanceTests(unittest.TestCase):
    """Added after the tool was used on real work and gave a clean answer from
    three identifiers that were never read: one was a blob id scraped from a
    comment, two did not exist at all, one of those reconstructed by padding a
    9-character prefix to 40. The comparison reported CHANGED_REVALIDATE and
    looked like a measurement."""

    def test_missing_origin_cannot_report_unchanged(self):
        """Unsafe by default: no declared origin means it was not read."""
        a = snap(); b = snap()
        for s in (a, b):
            s["observations"][0].pop("origin")
        r = compare(a, b)["observations"][0]
        self.assertEqual(r["status"], "PROVENANCE_NOT_READ")
        self.assertEqual(r["provenance_not_read"], ["before", "after"])

    def test_recalled_origin_cannot_report_unchanged(self):
        r = compare(snap(origin="recalled"), snap(origin="recalled"))["observations"][0]
        self.assertEqual(r["status"], "PROVENANCE_NOT_READ")

    def test_one_read_side_is_still_not_enough(self):
        r = compare(snap(origin="read"), snap(origin="recalled"))["observations"][0]
        self.assertEqual(r["status"], "PROVENANCE_NOT_READ")
        self.assertEqual(r["provenance_not_read"], ["after"])

    def test_a_real_change_is_still_reported_as_changed(self):
        """Provenance must not mask a difference that is actually there."""
        r = compare(snap(origin="recalled"), snap(head="new", origin="recalled"))["observations"][0]
        self.assertEqual(r["status"], "CHANGED_REVALIDATE")
        self.assertEqual(r["changed_fields"], ["head"])

    def test_malformed_identifier_is_not_compared(self):
        """A head that cannot be a commit is refused, not diffed."""
        r = compare(snap(head="", origin="read"), snap(head="", origin="read"))["observations"][0]
        self.assertEqual(r["status"], "MALFORMED_IDENTIFIER_NOT_COMPARED")

    def test_counts_and_limitation_are_surfaced(self):
        out = compare(snap(origin="recalled"), snap(origin="recalled"))
        self.assertEqual(out["unread_observations"], 1)
        self.assertEqual(out["authority"], "NONE")
        self.assertIn("offline", out["limitation"])

    def test_a_40_hex_head_is_well_formed(self):
        h = "0" * 40
        r = compare(snap(head=h, origin="read"), snap(head=h, origin="read"))["observations"][0]
        self.assertEqual(r["status"], "UNCHANGED_NO_REPEAT_OF_SAME_CHECK")


if __name__ == "__main__":
    unittest.main()
