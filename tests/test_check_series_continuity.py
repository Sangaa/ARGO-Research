#!/usr/bin/env python3
"""End-to-end tests for the numbered-round continuity guard.

WHY THESE EXIST. check_series_continuity.py guards the census gap declaration:
it fails when a numbered series has a hole that GAPS_DECLARED.json does not
account for. Until 2026-11-30 it had NO test and NO validator, and it could not
have had one, because its scan path was hardcoded to its own directory. A guard
nobody can aim at a fixture is a guard nobody can prove fails when it should --
and this one shipped with three defects that surfaced only from running it on
real data.

Pointing it at a fixture immediately found a fourth: an empty series reached
min()/max() and crashed with a ValueError traceback instead of reporting.
Invisible on the real repository, where the TOTO series always exists.

Every fixture below is synthetic. No repository round numbers, paths, hashes or
record contents appear here, and each case runs the complete checker as a
subprocess so the test exercises the real exit status rather than an import of
its internals.
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

CHECKER = pathlib.Path(__file__).resolve().parents[1] / "check_series_continuity.py"


def write(root: pathlib.Path, rel: str, body: str = "x\n") -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body, encoding="utf-8")


def declare(root: pathlib.Path, gaps: dict) -> None:
    (root / "GAPS_DECLARED.json").write_text(
        json.dumps({"declared_gaps": gaps}, ensure_ascii=False), encoding="utf-8")


def run(root: pathlib.Path):
    r = subprocess.run([sys.executable, "-I", str(CHECKER), str(root)],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


class ContinuityGuard(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    # ---------------------------------------------------------------- basics

    def test_continuous_series_passes(self):
        for n in (1, 2, 3, 4):
            write(self.root, f"lane-a/R{n:02d}_TOPIC.md")
        code, out = run(self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("SERIES_CONTINUITY=PASS", out)

    def test_undeclared_gap_fails_and_names_the_round(self):
        for n in (1, 2, 4):
            write(self.root, f"lane-a/R{n:02d}_TOPIC.md")
        code, out = run(self.root)
        self.assertEqual(code, 1, out)
        self.assertIn("SERIES_CONTINUITY=FAIL", out)
        self.assertIn("R03", out)

    def test_declared_gap_passes(self):
        for n in (1, 2, 4):
            write(self.root, f"lane-a/R{n:02d}_TOPIC.md")
        declare(self.root, {"lane: lane-a": {"missing": [3]}})
        code, out = run(self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("SERIES_CONTINUITY=PASS", out)

    def test_declaring_the_wrong_round_still_fails(self):
        """Declaring A GAP is not declaring THE gap."""
        for n in (1, 3, 4):           # R02 is the real hole
            write(self.root, f"lane-a/R{n:02d}_TOPIC.md")
        declare(self.root, {"lane: lane-a": {"missing": [3]}})   # wrong round
        code, out = run(self.root)
        self.assertEqual(code, 1, out)
        self.assertIn("R02", out)

    def test_partial_declaration_still_fails(self):
        # Three rounds present so the lane clears the series threshold, with
        # BOTH R02 and R03 missing. An earlier version of this test used only
        # two present rounds, which sits below the threshold -- so it asserted a
        # failure the checker was right not to report. The test was wrong, not
        # the checker.
        for n in (1, 4, 5):           # R02 and R03 both missing
            write(self.root, f"lane-a/R{n:02d}_TOPIC.md")
        declare(self.root, {"lane: lane-a": {"missing": [2]}})
        code, out = run(self.root)
        self.assertEqual(code, 1, out)
        self.assertIn("R03", out)
        self.assertNotIn("R02", out.split("UNDECLARED GAP")[1].split("\n")[0])

    # -------------------------------------------- the defects that bit for real

    def test_global_round_directory_does_not_create_a_lane_round(self):
        """The host-directory rule.

        A probe sitting beside a global-series record is that round's EVIDENCE,
        not a lane round of its own. The first version of the checker counted
        the probe and reported a phantom lane series.
        """
        write(self.root, "lane-a/R49/TOTO_R49_SOMETHING.md")
        write(self.root, "lane-a/R49/probe.py")
        write(self.root, "lane-a/R49/probe.log")
        write(self.root, "lane-a/R50/TOTO_R50_SOMETHING.md")
        write(self.root, "lane-a/R51/TOTO_R51_SOMETHING.md")
        code, out = run(self.root)
        self.assertEqual(code, 0, out)
        self.assertNotIn("lane: lane-a", out)
        self.assertIn("TOTO global rounds", out)

    def test_a_directory_alone_is_not_a_round(self):
        """A DIRECTORY named R05 holding nothing is not a round."""
        for n in (1, 2, 3):
            write(self.root, f"lane-a/R{n:02d}_TOPIC.md")
        (self.root / "lane-a" / "R05").mkdir(parents=True)
        code, out = run(self.root)
        self.assertEqual(code, 0, out)
        self.assertNotIn("R04", out.split("SERIES_CONTINUITY")[0].split("present")[-1])

    def test_arabic_paths_do_not_crash(self):
        """The repository has Arabic paths; a scan must survive them."""
        for n in (1, 2, 3):
            write(self.root, f"تدبرات/R{n:02d}_موضوع.md")
        write(self.root, "تدبرات/ملاحظة.md")
        code, out = run(self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("SERIES_CONTINUITY=PASS", out)

    def test_empty_tree_reports_instead_of_crashing(self):
        """The defect found by making this checker testable at all."""
        write(self.root, "lane-a/notes.md")
        code, out = run(self.root)
        self.assertEqual(code, 0, out)
        self.assertNotIn("Traceback", out)
        self.assertIn("SERIES_CONTINUITY=PASS", out)

    # --------------------------------------------------------------- threshold

    def test_two_rounds_are_not_treated_as_a_series(self):
        """Below the threshold a lane is not a series, so no gap is asserted."""
        write(self.root, "lane-a/R01_TOPIC.md")
        write(self.root, "lane-a/R09_TOPIC.md")
        code, out = run(self.root)
        self.assertEqual(code, 0, out)
        self.assertNotIn("lane: lane-a", out)

    def test_missing_declaration_file_is_not_an_error(self):
        for n in (1, 2, 3):
            write(self.root, f"lane-a/R{n:02d}_TOPIC.md")
        self.assertFalse((self.root / "GAPS_DECLARED.json").exists())
        code, out = run(self.root)
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
