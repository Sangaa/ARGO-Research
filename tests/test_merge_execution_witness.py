"""Disposable real Git graph controls for the merge witness CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "merge_execution_witness.py"


class MergeWitnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Synthetic test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.initial = self.write("base.txt", "initial\n")
        self.git("checkout", "-qb", "candidate")
        self.head = self.write("result.txt", "reviewed\n")
        self.git("checkout", "-q", "main")
        self.before = self.write("base.txt", "main moved\n")
        self.git("merge", "--no-ff", "-qm", "integrate", "candidate")
        self.merged = self.git("rev-parse", "HEAD")

    def git(self, *args, text_input=None):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       input=text_input, text=True,
                                       stderr=subprocess.PIPE).strip()

    def write(self, path, value):
        (self.repo / path).write_text(value, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def witness(self, **kw):
        args = {"target-ref": "refs/heads/main", "before": self.before,
                "head": self.head, "merged": self.merged, "tested": self.merged}
        args.update(kw)
        cmd = [sys.executable, str(TOOL), "--repo", str(self.repo)]
        for k, v in args.items():
            cmd.extend(["--" + k, v])
        p = subprocess.run(cmd, capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_real_merge(self):
        code, out = self.witness()
        self.assertEqual((code, out["status"], out["effect"]),
                         (0, "MERGE_EFFECT_AND_TREE_MATCH", "LOCAL_MERGE_EFFECT_OBSERVED"))
        self.assertEqual((out["ci_attestation"], out["authority"]), ("NOT_VERIFIED", "NONE"))

    def test_tested_tree_mismatch(self):
        code, out = self.witness(tested=self.head)
        self.assertEqual(code, 1)
        self.assertEqual(out["effect"], "LOCAL_MERGE_EFFECT_OBSERVED")
        self.assertIn("TEST_TREE_MISMATCH", out["problems"])

    def test_distinct_commit_same_tree(self):
        tree = self.git("rev-parse", self.merged + "^{tree}")
        tested = self.git("commit-tree", tree, "-p", self.before, "-p", self.head,
                          text_input="synthetic tested candidate\n")
        self.assertNotEqual(tested, self.merged)
        code, out = self.witness(tested=tested)
        self.assertEqual(code, 0)
        self.assertTrue(out["tree_match"])

    def test_wrong_parent(self):
        code, out = self.witness(before=self.initial)
        self.assertEqual(code, 1)
        self.assertIn("PARENT_BINDING_MISMATCH", out["problems"])

    def test_ref_not_containing_merge(self):
        code, out = self.witness(**{"target-ref": "refs/heads/candidate"})
        self.assertEqual(code, 1)
        self.assertIn("MERGE_NOT_ON_LOCAL_TARGET_FIRST_PARENT", out["problems"])

    def test_later_target_commit(self):
        tip = self.write("later.txt", "unrelated\n")
        code, out = self.witness()
        self.assertEqual(code, 0)
        self.assertEqual(out["observed_local_tip"], tip)

    def test_side_branch_ancestry_not_target_history(self):
        self.git("checkout", "-qb", "other", self.before)
        self.write("side.txt", "side\n")
        self.git("merge", "--no-ff", "-qm", "bring in main", "main")
        code, out = self.witness(**{"target-ref": "refs/heads/other"})
        self.assertEqual(code, 1)
        self.assertIn("MERGE_NOT_ON_LOCAL_TARGET_FIRST_PARENT", out["problems"])

    def test_already_merged_candidate(self):
        tree = self.git("rev-parse", self.merged + "^{tree}")
        redundant = self.git("commit-tree", tree, "-p", self.merged, "-p", self.head,
                             text_input="redundant candidate\n")
        self.git("update-ref", "refs/heads/main", redundant)
        code, out = self.witness(before=self.merged, merged=redundant, tested=redundant)
        self.assertEqual(code, 1)
        self.assertIn("CANDIDATE_ALREADY_REACHABLE_BEFORE", out["problems"])

    def test_invalid_objects_and_refs(self):
        blob = self.git("rev-parse", "HEAD:base.txt")
        for kw in ({"tested": blob}, {"head": "a"*40}, {"merged": "HEAD"},
                   {"target-ref": "main"}, {"target-ref": "refs/heads/missing"}):
            code, out = self.witness(**kw)
            self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))


    # SEMER #735 asked for four cases; each survivor flipped a real refusal
    # into MATCH. Each case pins the exact refusal, so a different error or
    # verdict cannot satisfy it (card nonzero-exit-is-not-assertion-failure).
    def test_tree_oid_as_tested_is_refused(self):
        tree = self.git("rev-parse", self.merged + "^{tree}")
        code, out = self.witness(tested=tree)
        self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))
        self.assertEqual(out["error"], "object is not a commit: " + tree)

    def test_tag_target_ref_is_refused(self):
        self.git("tag", "t1", self.merged)
        code, out = self.witness(**{"target-ref": "refs/tags/t1"})
        self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))
        self.assertEqual(out["error"],
                         "explicit local branch or remote-tracking ref required")

    def test_swapped_parents_is_mismatch(self):
        tree = self.git("rev-parse", self.merged + "^{tree}")
        swapped = self.git("commit-tree", tree, "-p", self.head, "-p", self.before,
                           text_input="swapped parents\n")
        self.git("update-ref", "refs/heads/main", swapped)
        code, out = self.witness(merged=swapped, tested=swapped)
        self.assertEqual((code, out["status"]), (1, "MISMATCH"))
        self.assertEqual(out["problems"], ["PARENT_BINDING_MISMATCH"])
        self.assertEqual(out["actual_parents"], [self.head, self.before])

    def test_shallow_clone_is_refused(self):
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        shallow = Path(other.name) / "shallow"
        subprocess.check_call(["git", "clone", "-q", "--depth", "2",
                               "file://" + str(self.repo), str(shallow)],
                              stderr=subprocess.DEVNULL)
        self.repo, real = shallow, self.repo
        try:
            code, out = self.witness(**{"target-ref": "refs/remotes/origin/main"})
        finally:
            self.repo = real
        self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))
        self.assertEqual(out["error"], "shallow history is not sufficient")

if __name__ == "__main__":
    unittest.main()
