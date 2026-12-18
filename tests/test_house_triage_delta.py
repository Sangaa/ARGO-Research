import unittest
import pathlib as _pathlib, sys as _sys  # noqa: E402
# Moved here from tools/ on 2026-12-18: the gate collects tests/test_*.py, so
# while these lived beside their subject nothing ever ran them. The subject
# still lives in tools/, hence the path insert that every other module here uses.
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent.parent / "tools"))
from house_triage_delta import compare

def snap(**kw):
    # `origin` added 2026-12-14: an observation now declares how it was obtained.
    # The fixture says "read" because that is what it models -- a real reading.
    r = dict(url="https://example.invalid/pr/1", head="a"*40, base="b"*40, target="main", checks=["SUCCESS"], next_actions=["SYNC_TARGET_AND_REVALIDATE"], origin="read")
    r.update(kw)
    return {"observations":[r]}

class DeltaTests(unittest.TestCase):
    def test_unresolved_base_cannot_support_unchanged(self):
        missing = snap()
        del missing["observations"][0]["base"]
        for bad in [missing] + [snap(base=b) for b in
                                (None, "", "main", "abc1234", "g"*40, [], {})]:
            for before, after, sides in ((bad, bad, ["before", "after"]),
                                         (bad, snap(), ["before"]),
                                         (snap(), bad, ["after"])):
                result = compare(before, after)
                row = result["observations"][0]
                self.assertEqual(row["status"], "MALFORMED_IDENTIFIER_NOT_COMPARED")
                self.assertEqual(row["malformed"], sides)
                self.assertEqual(result["malformed_observations"], 1)

    def test_resolved_base_move(self):
        row = compare(snap(), snap(base="c"*40))["observations"][0]
        self.assertEqual(row["status"], "CHANGED_REVALIDATE")
        self.assertEqual(row["changed_fields"], ["base"])

    def test_unresolved_heads(self):
        for head in ("main", "refs/heads/topic", "abc1234", "a"*39, "g"*40):
            with self.subTest(head=head):
                bad = snap(head=head, origin="api")
                row = compare(bad, bad)["observations"][0]
                self.assertEqual(row["status"], "MALFORMED_IDENTIFIER_NOT_COMPARED")
                self.assertEqual(row["malformed"], ["before", "after"])
                self.assertEqual(compare(snap(), bad)["observations"][0]["malformed"], ["after"])

    def test_non_string_origin(self):
        for origin in ([], {}):
            row = compare(snap(), snap(origin=origin))["observations"][0]
            self.assertEqual(row["status"], "PROVENANCE_NOT_READ")
            self.assertEqual(row["provenance_not_read"], ["after"])

    def test_unchanged(self):
        self.assertEqual(compare(snap(),snap())["observations"][0]["status"],"UNCHANGED_NO_REPEAT_OF_SAME_CHECK")
    def test_new_head(self):
        r=compare(snap(),snap(head="c"*40))["observations"][0]
        self.assertEqual(r["changed_fields"],["head"])
        self.assertEqual(r["authority"],"NONE")
    def test_base_change(self):
        self.assertEqual(compare(snap(),snap(base="d"*40))["observations"][0]["changed_fields"],["base"])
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
        r = compare(snap(origin="recalled"), snap(head="c"*40, origin="recalled"))["observations"][0]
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
