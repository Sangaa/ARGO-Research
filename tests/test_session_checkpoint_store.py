"""Local checkpoint store tests; actual CLI and filesystem."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "session_checkpoint_store.py"
sys.path.insert(0, str(ROOT / "tools"))
import session_checkpoint_resume as resume


def receipt(ref):
    return {"origin": "synthetic", "ref": ref}


def ledger():
    return {"cycle_id": "one", "inventory_complete": True, "inventory_evidence": receipt("inv"),
            "history_complete": True, "history_evidence": receipt("history"),
            "prior_attempts": [], "events": [],
            "tasks": [{"id": "A", "state": "READY", "condition": "head-1",
                       "methods": ["git", "api"], "evidence": receipt("A")}]}


def attempt():
    return {"seq": 0, "kind": "attempt", "id": "a", "task": "A",
            "method": "git", "condition": "head-1"}


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.store = self.root / "store"

    def call(self, *args):
        p = subprocess.run([sys.executable, "-I", str(TOOL), "--store",
                            str(self.store), *args], capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def save(self, obj, parent=None):
        f = self.root / "ledger.json"
        f.write_text(json.dumps(obj), encoding="utf-8")
        args = ["save", str(f)]
        if parent is not None:
            args += ["--parent", parent]
        return self.call(*args)

    def test_roundtrip_and_idempotent_save(self):
        code, out = self.save(ledger())
        self.assertEqual(code, 0)
        key = out["checkpoint"]
        self.assertEqual(self.save(ledger())[1]["checkpoint"], key)
        code, result = self.call("load", key)
        self.assertEqual((code, result["ledger"]), (0, ledger()))
        self.assertEqual(len(list(self.store.glob("*.json"))), 1)

    def test_same_cycle_append_and_rewrite(self):
        old = ledger()
        key = self.save(old)[1]["checkpoint"]
        old["events"].append(attempt())
        code, out = self.save(old, key)
        self.assertEqual(code, 0)
        child = out["checkpoint"]
        self.assertEqual(self.call("load", child)[1]["parent"], key)
        old["events"] = []
        self.assertEqual(self.save(old, child)[0], 2)

    def test_new_cycle_preserves_attempts(self):
        old = ledger()
        old["events"] = [attempt(), {"seq": 1, "kind": "outcome", "attempt": "a",
            "result": "BLOCKED", "evidence": receipt("failure"), "owner": "reviewer",
            "resume_when": "condition changed"}]
        key = self.save(old)[1]["checkpoint"]
        fresh = ledger()
        fresh["cycle_id"] = "two"
        result = resume.resume({"checkpoint": old, "checkpoint_digest": resume.digest(old),
                                "fresh": fresh})
        self.assertEqual(result["status"], "RESUME_LEDGER_PREPARED")
        code, out = self.save(result["ledger"], key)
        self.assertEqual(code, 0)
        self.assertEqual(self.call("load", out["checkpoint"])[1]["ledger"]["prior_attempts"][0]["id"], "a")
        self.assertEqual(self.save(fresh, key)[0], 2)

    def test_unresolved_write_rejects_new_cycle(self):
        old = ledger()
        old["events"] = [attempt()]
        key = self.save(old)[1]["checkpoint"]
        fresh = ledger()
        fresh["cycle_id"] = "two"
        self.assertEqual(self.save(fresh, key)[0], 2)

    def test_corrupt_record_and_missing_parent(self):
        key = self.save(ledger())[1]["checkpoint"]
        (self.store / (key + ".json")).write_text("{}", encoding="utf-8")
        self.assertEqual(self.call("load", key)[0], 2)
        self.assertEqual(self.save(ledger(), "a"*64)[0], 2)

    def test_invalid_ledger_and_path(self):
        old = ledger()
        old["events"] = [{"seq": 0, "kind": "end"}]
        self.assertEqual(self.save(old)[0], 2)
        self.assertEqual(self.call("load", "../escape")[0], 2)

    def test_missing_parent_after_save(self):
        key = self.save(ledger())[1]["checkpoint"]
        child_ledger = ledger()
        child_ledger["events"] = [attempt()]
        child = self.save(child_ledger, key)[1]["checkpoint"]
        (self.store / (key + ".json")).unlink()
        self.assertEqual(self.call("load", child)[0], 2)


if __name__ == "__main__":
    unittest.main()
