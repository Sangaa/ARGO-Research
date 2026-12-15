#!/usr/bin/env python3
"""End-to-end synthetic tests for the public retraction guard.

These fixtures contain no repository retraction paths, hashes, or source records.
Each case runs the complete verifier in isolated mode as a subprocess.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VERIFIER = Path(__file__).resolve().parents[1] / "verify_all_transfers.py"
MARKER = b"SYNTHETIC-WITHHELD-FIXTURE-NOT-REAL-CONTENT"


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class RetractionGuardSubprocessTests(unittest.TestCase):
    def run_guard(self, present_files):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copy2(VERIFIER, root / "verify_all_transfers.py")
            registry = {
                "retractions": [
                    {
                        "lane": "SYNTHETIC_TEST_ONLY",
                        "paths": ["synthetic/withheld.txt"],
                        "blobs": [git_blob_sha1(MARKER)],
                    }
                ]
            }
            (root / "RETRACTED_RECORDS.json").write_text(
                json.dumps(registry), encoding="utf-8"
            )
            for relative_path, data in present_files.items():
                target = root / relative_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)

            return subprocess.run(
                [sys.executable, "-I", str(root / "verify_all_transfers.py")],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_clean_fixture_passes(self):
        result = self.run_guard({})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("retraction guard: ok", result.stdout)
        self.assertIn("TRANSFERS=PASS", result.stdout)

    def test_reappeared_path_fails_the_complete_verifier(self):
        result = self.run_guard(
            {"synthetic/withheld.txt": b"SYNTHETIC-DIFFERENT-CONTENT"}
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("RETRACTED PATH REAPPEARED", result.stdout)
        self.assertIn("TRANSFERS=FAIL", result.stdout)
        self.assertNotIn("UnboundLocalError", result.stderr)

    def test_reappeared_blob_under_new_name_fails_the_complete_verifier(self):
        result = self.run_guard({"renamed/synthetic.txt": MARKER})
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("RETRACTED CONTENT REAPPEARED", result.stdout)
        self.assertIn("TRANSFERS=FAIL", result.stdout)
        self.assertNotIn("UnboundLocalError", result.stderr)


    def test_both_at_once_reports_BOTH_not_the_first_one(self):
        """The case HORUS named and the suite did not cover.

        Path and blob reappearing together is not a third flavour of the same
        failure: it is the case where a guard that stops at its first finding
        reports half the problem and the reader repairs half of it. The
        accumulator fix is what makes both survive to the final result, so this
        is the test that actually exercises what #165 changed -- the other three
        would each pass against a guard that returned early.
        """
        result = self.run_guard({
            "synthetic/withheld.txt": b"SYNTHETIC-DIFFERENT-CONTENT",
            "renamed/synthetic.txt": MARKER,
        })
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("RETRACTED PATH REAPPEARED", result.stdout)
        self.assertIn("RETRACTED CONTENT REAPPEARED", result.stdout)
        self.assertIn("TRANSFERS=FAIL", result.stdout)
        self.assertNotIn("UnboundLocalError", result.stderr)

    def test_a_retraction_finding_can_never_end_in_PASS(self):
        """The exact failure mode #165 repaired: the guard printed its finding
        and the verifier still reported PASS, because the accumulator was bound
        after the guard had written to it. Pinned directly, on the final line
        rather than on the guard's own output."""
        for fixture in ({"synthetic/withheld.txt": b"SYNTHETIC-DIFFERENT-CONTENT"},
                        {"renamed/synthetic.txt": MARKER},
                        {"synthetic/withheld.txt": b"SYNTHETIC-DIFFERENT-CONTENT",
                         "renamed/synthetic.txt": MARKER}):
            with self.subTest(fixture=sorted(fixture)):
                result = self.run_guard(fixture)
                self.assertIn("REAPPEARED", result.stdout)
                self.assertNotIn("TRANSFERS=PASS", result.stdout)
                self.assertNotEqual(result.returncode, 0)

    def test_uppercase_research_manifest_is_not_a_transfer_manifest(self):
        research = {"schema": "ARGO-RESEARCH-SOURCE-MANIFEST/V1",
                    "records": [{"path": "other/README.md", "blob_sha": "0" * 40}]}
        result = self.run_guard({
            "research/SOURCE_MANIFEST.json": json.dumps(research).encode("utf-8")
        })
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("transfer manifests found: 0", result.stdout)
        self.assertIn("TRANSFERS=PASS", result.stdout)

    def test_lowercase_transfer_manifest_still_fails_closed(self):
        result = self.run_guard({
            "research/SOURCE_MANIFEST.json": b'{"records": []}',
            "transfer/source_manifest.json": b'{"records": [{}]}'
        })
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("transfer manifests found: 1", result.stdout)
        self.assertIn("INVALID_RECORD", result.stdout)
        self.assertIn("TRANSFERS=FAIL", result.stdout)

    def test_missing_file_field_fails_closed(self):
        manifest = {
            "schema": "ARGO-RESEARCH-TRANSFER-MANIFEST/V1",
            "records": [{"git_blob_sha1": "0" * 40, "bytes": 0}],
        }
        fixture = {
            "synthetic/lane/source_manifest.json": json.dumps(manifest).encode("utf-8")
        }
        result = self.run_guard(fixture)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("INVALID_RECORD", result.stdout)
        self.assertIn("TRANSFERS=FAIL", result.stdout)
        self.assertNotIn("KeyError", result.stderr)



if __name__ == "__main__":
    unittest.main()
