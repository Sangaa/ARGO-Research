"""Real disposable Git objects, not mocked success flags."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "review_scope_delta.py"


class ReviewDelta(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Synthetic test")
        self.git("config", "commit.gpgsign", "false")
        self.base = self.write_commit({"claim.py": "old\n", "dep.txt": "v1\n",
                                       "index.md": "base\n"})
        self.review = self.write_commit({"claim.py": "reviewed\n"})

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       stderr=subprocess.PIPE).decode().strip()

    def write_commit(self, files):
        for path, value in files.items():
            (self.repo / path).write_text(value, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def run_tool(self, candidate=None, base=None, reviewed=None, dependency=True,
                 scope="claim.py"):
        args = [sys.executable, str(TOOL), "--repo", str(self.repo),
                "--reviewed-head", reviewed or self.review, "--reviewed-base", self.base,
                "--candidate-head", candidate or self.review,
                "--candidate-base", base or self.base, "--reviewed-path", scope]
        args += ["--dependency", "dep.txt"] if dependency else ["--no-known-dependencies"]
        p = subprocess.run(args, capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_exact_review(self):
        code, out = self.run_tool()
        self.assertEqual((code, out["status"], out["authority"]),
                         (0, "SCOPED_IDENTITY_ONLY", "NONE"))
        self.assertEqual(out["unchanged_reviewed_paths"], ["claim.py"])

    def test_new_base_unrelated(self):
        self.git("checkout", "-q", "--detach", self.base)
        newbase = self.write_commit({"index.md": "unrelated addition\n"})
        head = self.write_commit({"claim.py": "reviewed\n"})
        code, out = self.run_tool(head, newbase)
        self.assertEqual(code, 0)
        self.assertEqual(out["base_delta_paths"], ["index.md"])
        self.assertEqual(out["candidate_delta_outside_review_scope"], [])

    def test_resolver_owned_change(self):
        head = self.write_commit({"index.md": "new resolution\n"})
        code, out = self.run_tool(head)
        self.assertEqual(code, 1)
        self.assertEqual(out["candidate_delta_outside_review_scope"], ["index.md"])
        self.assertEqual(out["unchanged_reviewed_paths"], ["claim.py"])

    def test_scope_change(self):
        code, out = self.run_tool(self.write_commit({"claim.py": "altered\n"}))
        self.assertEqual(code, 1)
        self.assertEqual(out["changed_reviewed_paths"], ["claim.py"])

    def test_dependency_drift(self):
        self.git("checkout", "-q", "--detach", self.base)
        newbase = self.write_commit({"dep.txt": "v2\n"})
        head = self.write_commit({"claim.py": "reviewed\n"})
        code, out = self.run_tool(head, newbase)
        self.assertEqual(code, 1)
        self.assertEqual(out["changed_dependencies"], ["dep.txt"])
        self.assertEqual(out["candidate_delta_outside_review_scope"], [])

    def test_deleted_reviewed_file(self):
        self.git("rm", "claim.py")
        self.git("commit", "-qm", "delete")
        code, out = self.run_tool(self.git("rev-parse", "HEAD"))
        self.assertEqual(code, 1)
        self.assertEqual(out["changed_reviewed_paths"], ["claim.py"])

    def test_mode_only(self):
        self.git("update-index", "--chmod=+x", "claim.py")
        self.git("commit", "-qm", "mode only")
        code, out = self.run_tool(self.git("rev-parse", "HEAD"))
        self.assertEqual(code, 1)
        self.assertEqual(out["changed_reviewed_paths"], ["claim.py"])

    def test_blob_and_fabricated_commit_are_not_observations(self):
        blob = self.git("rev-parse", "HEAD:claim.py")
        for wrong in (blob, "a"*40, self.review[:9], "HEAD"):
            code, out = self.run_tool(reviewed=wrong)
            self.assertEqual((code, out["status"], out["authority"]),
                             (2, "UNVERIFIED", "NONE"))

    def test_unknown_scope_and_nonancestor(self):
        for kwargs in ({"scope": "unknown.py"}, {"candidate": self.base, "base": self.review}):
            code, out = self.run_tool(**kwargs)
            self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))


if __name__ == "__main__":
    unittest.main()
