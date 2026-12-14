"""Actual local child process and receipt byte checks, no network."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_command_receipt.py"


class Receipt(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dest = self.root / "attempt"
        self.binding = ["--cycle", "c1", "--attempt", "a1", "--task", "A",
                        "--method", "python", "--condition", "h1"]

    def call(self, args):
        p = subprocess.run([sys.executable, "-I", str(TOOL), *args],
                           cwd=self.root, capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def run_command(self, code, timeout=30, executable=None):
        return self.call(["run", "--dest", str(self.dest), *self.binding,
                          "--cwd", str(self.root), "--timeout", str(timeout),
                          "--", executable or sys.executable, "-I", "-c", code])

    def verify(self, receipt_digest, binding=None):
        return self.call(["verify", "--dest", str(self.dest),
                          *(binding or self.binding), "--expected-receipt-sha256", receipt_digest])

    def test_observed_command_not_task_completion(self):
        code, out = self.run_command("import sys; print('actual'); print('err', file=sys.stderr)")
        self.assertEqual((code, out["status"]), (0, "LOCAL_RECEIPT_BYTES_MATCH"))
        self.assertEqual(out["receipt"]["exit"], 0)
        self.assertEqual(out["task_effect"], "NOT_VERIFIED")
        self.assertEqual((self.dest / "stdout.bin").read_bytes(), b"actual\n")
        self.assertEqual((self.dest / "stderr.bin").read_bytes(), b"err\n")
        self.assertEqual(self.verify(out["receipt_sha256"])[0], 0)

    def test_nonzero_is_preserved_not_success(self):
        code, out = self.run_command("print('failure'); raise SystemExit(7)")
        self.assertEqual((code, out["receipt"]["exit"]), (1, 7))
        self.assertEqual(self.verify(out["receipt_sha256"])[0], 1)

    def test_timeout_cannot_claim_no_effect(self):
        code, out = self.run_command("import time; time.sleep(5)", timeout=1)
        self.assertEqual((code, out["receipt"]["status"]), (1, "TIMEOUT_EFFECT_UNRESOLVED"))
        self.assertIsNone(out["receipt"]["exit"])

    def test_launch_error(self):
        code, out = self.run_command("", executable=str(self.root / "missing"))
        self.assertEqual((code, out["receipt"]["status"]), (1, "LAUNCH_ERROR"))

    def test_tamper_and_binding(self):
        _, out = self.run_command("print(1)")
        sha = out["receipt_sha256"]
        self.assertEqual(self.verify("0"*64)[0], 2)
        changed = self.binding.copy()
        changed[-1] = "h2"
        self.assertEqual(self.verify(sha, changed)[0], 2)
        (self.dest / "stdout.bin").write_bytes(b"altered")
        self.assertEqual(self.verify(sha)[0], 2)

    def test_incomplete_attempt_and_no_replay(self):
        _, out = self.run_command("print(1)")
        (self.dest / "receipt.json").unlink()
        code, state = self.verify(out["receipt_sha256"])
        self.assertEqual((code, state["status"]), (1, "ATTEMPT_EFFECT_UNRESOLVED"))
        self.assertEqual(self.run_command("print(2)")[0], 2)
        self.assertEqual((self.dest / "stdout.bin").read_bytes(), b"1\n")


if __name__ == "__main__":
    unittest.main()
