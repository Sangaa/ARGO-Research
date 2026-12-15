"""Actual capsule from a pinned Git commit; extraction and CLI in empty directory.

This verifies the package, not delivery through Chat's connector or live Git
access. The fixture also proves source alteration cannot silently pass.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "install_session_kernel.py"
BUNDLE = ROOT / "tools" / "portable" / "session-kernel-r01.json"
REV = "e22008ec0c43df4c8b952947be8c84291c90dbf4"


def blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


class Capsule(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dest = self.root / "kernel"
        self.raw = BUNDLE.read_bytes()

    def call(self, raw=None, expected=None, revision=REV):
        raw = self.raw if raw is None else raw
        path = self.root / "bundle.json"
        path.write_bytes(raw)
        cmd = [sys.executable, "-I", str(TOOL), str(path),
               "--expected-blob", expected or blob(raw), "--source-revision", revision,
               "--dest", str(self.dest)]
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=self.root)
        return p.returncode, json.loads(p.stdout)

    def test_pinned_source_and_execution_without_checkout(self):
        doc = json.loads(self.raw)
        self.assertEqual(doc["revision"], REV)
        for row in doc["files"]:
            gitpath = REV + ":tools/" + row["path"]
            original = subprocess.check_output(["git", "-C", str(ROOT), "show", gitpath])
            self.assertEqual(row["source"].encode(), original)
            self.assertEqual(row["blob"], blob(original))
        code, out = self.call()
        self.assertEqual((code, out["status"], out["files"]),
                         (0, "SOURCE_CAPSULE_EXTRACTED", 10))
        self.assertFalse((self.dest / ".git").exists())
        cmd = [sys.executable, "-I", str(self.dest / "session_decision.py"),
               str(self.dest / "session-decision-example.json")]
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=self.root)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        decision = json.loads(p.stdout)
        self.assertEqual((decision["status"], decision["next"]["method"]),
                         ("CONTINUE_ELIGIBLE_WORK", "api"))
        self.assertEqual(decision["experience"]["status"], "UNAVAILABLE")
        print("Actual pinned source capsule:", len(self.raw), "bytes;",
              "decision CLI ran without checkout or Library", flush=True)

    def test_wrong_bundle_blob_and_revision(self):
        self.assertEqual(self.call(expected="a"*40)[0], 2)
        self.assertEqual(self.call(revision="b"*40)[0], 2)
        self.assertFalse(self.dest.exists())

    def test_modified_source_even_if_outer_blob_matches(self):
        doc = json.loads(self.raw)
        doc["files"][0]["source"] += "\n# altered"
        self.assertEqual(self.call(json.dumps(doc).encode())[0], 2)
        self.assertFalse(self.dest.exists())

    def test_missing_duplicate_and_traversal(self):
        for mode in ("missing", "duplicate", "traversal"):
            doc = json.loads(self.raw)
            if mode == "missing":
                doc["files"].pop()
            elif mode == "duplicate":
                doc["files"].append(doc["files"][0])
            else:
                doc["files"][0]["path"] = "../escape.py"
            self.assertEqual(self.call(json.dumps(doc).encode())[0], 2)
            self.assertFalse(self.dest.exists())

    def test_no_overwrite(self):
        self.dest.mkdir()
        marker = self.dest / "existing"
        marker.write_text("untouched")
        self.assertEqual(self.call()[0], 2)
        self.assertEqual(marker.read_text(), "untouched")

if __name__ == "__main__":
    unittest.main()
