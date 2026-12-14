"""Real local Git probes through decision CLI. No external service or writes
outside disposable fixture repositories. No simulated positive capability."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_decision.py"


def receipt(ref):
    return {"origin": "fixture", "ref": ref}


class Capability(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.origin = "https://example.invalid/target.git"
        self.git("remote", "add", "origin", self.origin)
        (self.repo / "a").write_text("fixture", encoding="utf-8")
        self.git("add", "a")
        self.git("commit", "-qm", "fixture")
        self.head = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       text=True, stderr=subprocess.PIPE).strip()

    def task(self, tid="A", **changes):
        spec = {"kind": "LOCAL_GIT_READ", "ref": "refs/heads/main",
                "head": self.head, "origin": self.origin}
        spec.update(changes)
        return {"id": tid, "state": "READY", "condition": self.head,
                "methods": ["local-read"], "evidence": receipt(tid),
                "method_requirements": {"local-read": spec}}

    def call(self, tasks, **extra):
        ledger = {"cycle_id": "fixture", "inventory_complete": True,
                  "inventory_evidence": receipt("inventory"), "history_complete": True,
                  "history_evidence": receipt("history"), "prior_attempts": [],
                  "events": [], "tasks": tasks}
        data = {"ledger": ledger}
        data.update(extra)
        f = self.root / "input.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", str(TOOL), str(f),
                            "--repo", str(self.repo)], capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_real_read(self):
        code, out = self.call([self.task()])
        self.assertEqual((code, out["next"]["task"]), (0, "A"))
        probe = out["capability_probes"][0]["probe"]
        self.assertEqual(probe["status"], "LOCAL_READ_OBSERVED")
        self.assertEqual(probe["head"], self.head)
        self.assertEqual(probe["tree"], self.git("rev-parse", "HEAD^{tree}"))
        self.assertEqual(probe["authority"], "NONE")

    def test_sibling_target_rejected_and_independent_option_selected(self):
        code, out = self.call([self.task(origin="https://example.invalid/sibling.git"),
                               self.task("B")])
        self.assertEqual((code, out["next"]["task"]), (0, "B"))
        self.assertEqual(out["capability_probes"][0]["probe"]["status"], "TARGET_MISMATCH")

    def test_wrong_head_and_unsupported_write(self):
        code, out = self.call([self.task(head="a"*40)])
        self.assertEqual((code, out["status"]), (1, "CAPABILITY_REOBSERVATION_REQUIRED"))
        self.assertIsNone(out["next"])
        code, out = self.call([self.task(kind="REMOTE_WRITE")])
        self.assertEqual((code, out["status"]), (1, "CAPABILITY_REOBSERVATION_REQUIRED"))

    def test_ref_mismatch_even_with_bound_condition(self):
        t = self.task(head="a"*40)
        t["condition"] = "a"*40
        code, out = self.call([t])
        self.assertEqual(code, 1)
        self.assertEqual(out["capability_probes"][0]["probe"]["observed_head"], self.head)

    def test_missing_ref_and_unknown_method(self):
        code, out = self.call([self.task(ref="refs/heads/missing")])
        self.assertEqual(code, 1)
        t = self.task()
        t["method_requirements"] = {}
        code, out = self.call([t])
        self.assertEqual(code, 1)

    def test_stop_and_legacy(self):
        code, out = self.call([self.task()], stop={"reason": "OWNER_STOP", "evidence": receipt("stop")})
        self.assertEqual((code, out["status"]), (0, "STOP_RECORDED"))
        self.assertNotIn("capability_probes", out)
        t = self.task()
        del t["method_requirements"]
        code, out = self.call([t])
        self.assertEqual(code, 0)
        self.assertEqual(out["capability_probes"][0]["probe"]["status"], "NOT_REQUESTED")


if __name__ == "__main__":
    unittest.main()
