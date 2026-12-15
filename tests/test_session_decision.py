"""Controller integration checks: real guard/Git modules; retrieval adapter
uses an explicitly synthetic executable to test the subprocess contract."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_decision.py"


def receipt(ref):
    return {"ref": ref, "origin": "synthetic"}


def task(tid="A"):
    return {"id": tid, "state": "READY", "condition": "h1", "methods": ["git", "api"],
            "evidence": receipt(tid), "experience": {"query": "merge conflict",
            "revision": "a"*40, "own_authors": ["HORUS"]}}


def ledger(tasks=None, events=None):
    return {"cycle_id": "fixture", "inventory_complete": True,
            "inventory_evidence": receipt("inventory"), "history_complete": True,
            "history_evidence": receipt("history"), "prior_attempts": [],
            "tasks": [task()] if tasks is None else tasks, "events": events or []}


def done():
    return [{"seq": 0, "kind": "attempt", "id": "a", "task": "A",
             "condition": "h1", "method": "git"},
            {"seq": 1, "kind": "outcome", "attempt": "a", "result": "DONE",
             "evidence": receipt("claim")}]


class SessionDecision(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.lib = self.root / "library"
        (self.lib / "tools").mkdir(parents=True)
        self.marker = self.root / "called"
        script = "import json, pathlib, sys\n"
        script += "pathlib.Path(" + repr(str(self.marker)) + ").touch()\n"
        script += "args=sys.argv\n"
        script += "print(json.dumps(dict(status='LEXICAL_CANDIDATES',authority='NONE',library_revision=args[args.index('--revision')+1],query=args[args.index('--query')+1])))\n"
        self.stub = self.lib / "tools" / "session_experience_review.py"
        self.stub.write_text(script, encoding="utf-8")

    def run_tool(self, data, library=True, repo=None):
        path = self.root / "input.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        args = [sys.executable, "-I", str(TOOL), str(path),
                "--repo", str(repo or self.root)]
        if library:
            args.extend(["--library", str(self.lib)])
        p = subprocess.run(args, capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_entry_retrieval_and_next(self):
        code, out = self.run_tool({"ledger": ledger()})
        self.assertEqual((code, out["status"], out["authority"]),
                         (0, "CONTINUE_ELIGIBLE_WORK", "NONE"))
        self.assertEqual(out["next"]["task"], "A")
        self.assertEqual(out["experience"]["status"], "LEXICAL_CANDIDATES")
        self.assertTrue(self.marker.exists())

    def test_stop_precedes_bad_ledger_and_retrieval(self):
        code, out = self.run_tool({"stop": {"reason": "OWNER_STOP",
                                   "evidence": receipt("stop")}, "ledger": None})
        self.assertEqual((code, out["status"], out["next"]), (0, "STOP_RECORDED", None))
        self.assertFalse(self.marker.exists())

    def test_missing_library_not_new_hold(self):
        code, out = self.run_tool({"ledger": ledger()}, library=False)
        self.assertEqual((code, out["experience"]["status"], out["next"]["task"]),
                         (0, "UNAVAILABLE", "A"))

    def test_retrieval_binding_mismatch(self):
        self.stub.write_text("print('{\"status\":\"LEXICAL_CANDIDATES\",\"authority\":\"NONE\"}')\n",
                             encoding="utf-8")
        code, out = self.run_tool({"ledger": ledger()})
        self.assertEqual((code, out["experience"]["status"]), (0, "UNAVAILABLE"))

    def test_report_then_end_rejected(self):
        code, out = self.run_tool({"ledger": ledger(events=[
            {"seq": 0, "kind": "report", "completed_attempts": []},
            {"seq": 1, "kind": "end"}])})
        self.assertEqual((code, out["status"]), (1, "VIOLATION"))
        self.assertFalse(self.marker.exists())

    def test_false_completion_not_verified_and_other_task_continues(self):
        code, out = self.run_tool({"ledger": ledger([task(), task("B")], done())})
        self.assertEqual(out["next"]["task"], "B")
        self.assertEqual(out["unverified_completion_attempts"], ["a"])
        code, out = self.run_tool({"ledger": ledger(events=done())})
        self.assertEqual((code, out["status"]), (1, "RECONCILE_REPORTED_COMPLETION"))

    def test_wrong_scope_binding_not_silent(self):
        t = task()
        t["review_scope"] = dict(reviewed_head="a", reviewed_base="b", candidate_head="wrong",
                                 candidate_base="c", reviewed_paths=["x"], dependencies=[])
        code, out = self.run_tool({"ledger": ledger([t])})
        self.assertEqual(out["review_scope"]["status"], "UNAVAILABLE")
        self.assertEqual(out["next_decision"], "ASSESS_REVIEW_DELTA_BEFORE_RELYING_ON_REVIEW")

    def test_actual_merge_and_scope_modules(self):
        repo = self.root / "repo"
        repo.mkdir()
        def git(*args):
            return subprocess.check_output(["git", "-C", str(repo), *args], text=True,
                                           stderr=subprocess.PIPE).strip()
        def write(name, contents):
            (repo / name).write_text(contents, encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", "fixture")
            return git("rev-parse", "HEAD")
        git("init", "-q", "-b", "main")
        git("config", "user.email", "test@example.invalid")
        git("config", "user.name", "Fixture")
        git("config", "commit.gpgsign", "false")
        before = write("base.txt", "base")
        git("checkout", "-qb", "candidate")
        head = write("result.txt", "new")
        git("checkout", "-q", "main")
        git("merge", "--no-ff", "-qm", "fixture merge", "candidate")
        merged = git("rev-parse", "HEAD")
        t = task()
        t["merge_binding"] = dict(target_ref="refs/heads/main", before=before, head=head)
        claim = dict(t["merge_binding"], merged=merged, tested=merged)
        code, out = self.run_tool({"ledger": ledger([t], done()), "merge_claims": {"a": claim}},
                                  repo=repo)
        self.assertEqual(code, 0)
        self.assertEqual(out["completion_evidence"][0]["status"], "LOCAL_EFFECT_TREE_MATCH_ONLY")
        self.assertEqual(out["completion_evidence"][0]["witness"]["ci_attestation"], "NOT_VERIFIED")
        claim["head"] = before
        code, out = self.run_tool({"ledger": ledger([t], done()), "merge_claims": {"a": claim}},
                                  repo=repo)
        self.assertEqual((code, out["completion_evidence"][0]["status"]), (1, "BINDING_MISMATCH"))
        t["condition"] = head
        t["review_scope"] = dict(reviewed_head=head, reviewed_base=before, candidate_head=head,
                                 candidate_base=before, reviewed_paths=["result.txt"], dependencies=[])
        code, out = self.run_tool({"ledger": ledger([t])}, repo=repo)
        self.assertEqual(out["review_scope"]["status"], "SCOPED_IDENTITY_ONLY")


if __name__ == "__main__":
    unittest.main()
