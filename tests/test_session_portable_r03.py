"""Frozen R03: exact sources, offline retrieval and actual command receipt."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
REV = "dba3aad42455802e0c7d8c84804557db69d964a4"
LIB_REV = "06dfbe38f4bebfa498e8179bbea8928ca57b3ef1"
LIB_BLOB = "15362a18da2c425d3e92cda83ca51d16c5aea8d9"
CARD_REV = "2333cacc09164b8bc37a9be9e8fc2950c3d0a40d"
CARD_BLOB = "e7514c4617d4494039af87cd8a0d1c19228dfe77"


def blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


class PortableR03(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.kernel = self.root / "kernel"
        self.library = self.root / "library"
        self.raw = (TOOLS / "portable/session-kernel-r03.json").read_bytes()
        self.bundle = self.root / "kernel.json"

    def call(self, *args):
        p = subprocess.run([sys.executable, "-I", *map(str, args)],
                           cwd=self.root, capture_output=True, text=True, timeout=30)
        self.assertTrue(p.stdout.strip(), p.stderr)
        return p.returncode, json.loads(p.stdout)

    def install(self, raw=None, kind="kernel-r03"):
        data = self.raw if raw is None else raw
        self.bundle.write_bytes(data)
        return self.call(TOOLS / "install_session_kernel.py", self.bundle,
                         "--kind", kind, "--source-revision", REV,
                         "--expected-blob", blob(data), "--dest", self.kernel)

    def test_exact_frozen_sources_and_offline_execution(self):
        doc = json.loads(self.raw)
        self.assertEqual(doc["revision"], REV)
        self.assertEqual(len(doc["files"]), 12)
        for row in doc["files"]:
            original = subprocess.check_output(["git", "-C", str(ROOT), "show",
                                                REV + ":tools/" + row["path"]])
            self.assertEqual(row["source"].encode(), original)
            self.assertEqual(row["blob"], blob(original))
        code, out = self.install()
        self.assertEqual((code, out["status"], out["files"]),
                         (0, "SOURCE_CAPSULE_EXTRACTED", 12))
        code, _ = self.call(TOOLS / "install_session_kernel.py",
                            TOOLS / "portable/library-runtime-r01.json",
                            "--kind", "library", "--source-revision", LIB_REV,
                            "--expected-blob", LIB_BLOB, "--dest", self.library)
        self.assertEqual(code, 0)
        request = json.loads((self.kernel / "session-decision-example.json").read_bytes())
        for task in request["ledger"]["tasks"]:
            task["experience"]["revision"] = CARD_REV
        receipt_root = self.root / "receipts"
        receipt_root.mkdir()
        code, captured = self.call(self.kernel / "session_command_receipt.py", "run",
            "--dest", receipt_root / "a1", "--cwd", self.root,
            "--cycle", request["ledger"]["cycle_id"], "--attempt", "a1",
            "--task", "A", "--method", "git", "--condition", "head-1",
            "--", sys.executable, "-I", "-c", "raise SystemExit(7)")
        self.assertEqual(code, 1)
        request["command_receipts"] = {"a1": captured["receipt_sha256"]}
        f = self.root / "request.json"
        f.write_text(json.dumps(request))
        args = (self.kernel / "session_decision.py", f, "--repo", self.root / "absent",
                "--library", self.library, "--library-capsule",
                self.library / "portable/session-experience-selected-r01.json",
                "--expected-library-capsule-blob", CARD_BLOB, "--receipt-root", receipt_root)
        code, out = self.call(*args)
        self.assertEqual((code, out["next"]["method"]), (0, "api"))
        self.assertEqual(out["command_receipts"][0]["exit"], 7)
        self.assertEqual(out["command_receipts"][0]["task_effect"], "NOT_VERIFIED")
        self.assertEqual(out["experience"]["cards_read"], 8)
        self.assertFalse((self.kernel / ".git").exists())
        self.assertFalse((self.library / ".git").exists())
        (receipt_root / "a1" / "stdout.bin").write_bytes(b"altered")
        code, out = self.call(*args)
        self.assertEqual((code, out["status"]), (1, "RECONCILE_COMMAND_RECEIPTS"))
        self.assertIsNone(out["next"])
        self.assertEqual([x["task"] for x in out["other_candidates_unverified"]], ["B"])
        f.write_text(json.dumps({"stop": {"reason": "OWNER_STOP",
                     "evidence": {"origin": "fixture", "ref": "stop"}}}))
        code, out = self.call(*args)
        self.assertEqual((code, out["status"]), (0, "STOP_RECORDED"))
        self.assertNotIn("command_receipts", out)
        self.assertNotIn("experience", out)

    def test_legacy_kind_and_missing_dependency_rejected(self):
        self.assertEqual(self.install(kind="kernel")[0], 2)
        doc = json.loads(self.raw)
        doc["files"] = [row for row in doc["files"]
                        if row["path"] != "session_receipt_review.py"]
        self.assertEqual(self.install(json.dumps(doc).encode())[0], 2)
        self.assertFalse(self.kernel.exists())


if __name__ == "__main__":
    unittest.main()
