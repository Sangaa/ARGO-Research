"""Frozen R02 package, actual portable pilot, negative source controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
KERNEL = ROOT / "tools/portable/session-kernel-r02.json"
LIBRARY = ROOT / "tools/portable/library-runtime-r01.json"
RUNNER = ROOT / "tools/run_portable_session_pilot.py"
REV = "ab7358cf558dc3b634d297ddb8e6fdd72a1c8d69"


def blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


class FrozenPilot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dest = self.root / "trial"

    def call(self, kernel=KERNEL, expected=None, library=LIBRARY):
        p = subprocess.run([sys.executable, "-I", str(RUNNER),
                            "--kernel", str(kernel), "--expected-kernel-blob",
                            expected or blob(KERNEL.read_bytes()),
                            "--library", str(library), "--dest", str(self.dest)],
                           cwd=self.root, capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_frozen_source_and_complete_pilot(self):
        doc = json.loads(KERNEL.read_bytes())
        self.assertEqual(doc["revision"], REV)
        for row in doc["files"]:
            original = subprocess.check_output(["git", "-C", str(ROOT), "show",
                                                REV + ":tools/" + row["path"]])
            self.assertEqual(row["source"].encode(), original)
            self.assertEqual(row["blob"], blob(original))
        code, out = self.call()
        self.assertEqual((code, out["status"]), (0, "BOUNDED_PORTABLE_PILOT_PASSED"))
        self.assertTrue(all(out["checks"].values()))
        self.assertEqual(out, json.loads((self.dest / "pilot-report.json").read_bytes()))
        self.assertEqual(hashlib.sha256((self.dest / "stdout.txt").read_bytes()).hexdigest(),
                         out["stdout_sha256"])
        print("Frozen R02 portable pilot", out["checks"], flush=True)

    def test_corrupt_kernel_or_library(self):
        bad = self.root / "altered.json"
        bad.write_bytes(KERNEL.read_bytes() + b" ")
        self.assertEqual(self.call(kernel=bad)[0], 2)
        self.assertFalse(self.dest.exists())
        bad.write_bytes(LIBRARY.read_bytes() + b" ")
        self.assertEqual(self.call(library=bad)[0], 2)
        self.assertFalse(self.dest.exists())

    def test_old_kernel_is_not_current_release(self):
        old = ROOT / "tools/portable/session-kernel-r01.json"
        self.assertEqual(self.call(kernel=old, expected=blob(old.read_bytes()))[0], 2)
        self.assertFalse(self.dest.exists())

    def test_no_overwrite_existing_trial(self):
        self.dest.mkdir()
        marker = self.dest / "marker"
        marker.write_text("untouched")
        self.assertEqual(self.call()[0], 2)
        self.assertEqual(marker.read_text(), "untouched")


if __name__ == "__main__":
    unittest.main()
