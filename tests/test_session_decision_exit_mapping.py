"""The decision CLI must classify every verdict it prints.

WHY. `session_decision.py` used to choose its exit code from an allowlist of
non-zero statuses with `else 0`: a status the interface did not know exited 0
while its own output said it could not proceed. `session_recovery_route.py`,
the same kernel, names its success statuses and defaults the other way, so this
was an inconsistency rather than a convention. Nothing reachable today fell
through the gap, which is precisely why it was invisible -- it was measured
under mutation in CLAUDE's review of #332, where a fabricated refusal status
printed `"next": null` and exited 0.

These checks fail on the previous mapping: the unknown-status case exited 0.
"""
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_decision.py"


def load_tool():
    spec = importlib.util.spec_from_file_location("session_decision_under_test", TOOL)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(TOOL.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


class ExitClassification(unittest.TestCase):
    def setUp(self):
        self.tool = load_tool()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.input = Path(self.tmp.name) / "request.json"
        self.input.write_text(json.dumps({"ledger": "unused: decision is stubbed"}),
                              encoding="utf-8")

    def run_with_status(self, status):
        """Drive main() with a stubbed decision returning exactly `status`."""
        out = {"status": status, "authority": "NONE", "next": None}
        buffer = io.StringIO()
        with mock.patch.object(self.tool, "decision", return_value=out), \
                mock.patch.object(sys, "argv", ["session_decision.py", str(self.input)]), \
                mock.patch.object(sys, "stdout", buffer):
            code = self.tool.main()
        return code, buffer.getvalue()

    def test_sets_are_disjoint_and_nonempty(self):
        attention, proceed = set(self.tool.NEEDS_ATTENTION), set(self.tool.MAY_PROCEED)
        self.assertTrue(attention and proceed)
        self.assertEqual(attention & proceed, set())
        self.assertEqual(len(attention), len(self.tool.NEEDS_ATTENTION))
        self.assertEqual(len(proceed), len(self.tool.MAY_PROCEED))

    def test_known_statuses_keep_their_exit_codes(self):
        for status in self.tool.NEEDS_ATTENTION:
            with self.subTest(status=status):
                code, printed = self.run_with_status(status)
                self.assertEqual(code, 1)
                self.assertEqual(json.loads(printed)["status"], status)
        for status in self.tool.MAY_PROCEED:
            with self.subTest(status=status):
                code, printed = self.run_with_status(status)
                self.assertEqual(code, 0)
                self.assertEqual(json.loads(printed)["status"], status)

    def test_unclassified_status_is_unverified_and_exits_two(self):
        code, printed = self.run_with_status("SOME_STATUS_ADDED_LATER")
        self.assertEqual(code, 2)
        # One JSON document on stdout: callers parse this output, so a second
        # document appended after the decision would break them.
        parsed = json.loads(printed)
        self.assertEqual(parsed["status"], "UNVERIFIED")
        self.assertIn("SOME_STATUS_ADDED_LATER", parsed["error"])
        self.assertEqual(parsed["decision"]["status"], "SOME_STATUS_ADDED_LATER")

    # The 14 statuses these modules are known to return at top level. This is
    # a DECLARED list, written by reading the modules, not derived from them:
    # see the two tests below for exactly what each can and cannot catch.
    DECLARED_TOP_LEVEL = {
        "PRIOR_STOP_REQUIRES_AUTHORIZED_RESOLUTION", "RECONCILE_UNRESOLVED_ATTEMPTS",
        "RECONCILE_CHECKPOINT_DISPOSITIONS", "RESUME_LEDGER_PREPARED",
        "INDEPENDENCE_UNESTABLISHED", "NO_DECLARED_INDEPENDENT_CANDIDATE",
        "INDEPENDENT_CANDIDATES_IDENTIFIED",
        "VIOLATION", "STOP_RECORDED", "CYCLE_END_CONSISTENT", "RESOLVE_OUTCOME",
        "CONTINUE_ELIGIBLE_WORK", "REFRESH_TASK_OBSERVATION", "END_OR_WAIT_CONSISTENT",
    }

    # Status literals these modules produce that are NOT this interface's own
    # verdict: nested field values, and the two error statuses the CLIs print
    # from their own exception handlers with their own exit codes.
    NOT_A_TOP_LEVEL_VERDICT = {
        "REPORTED_ONLY", "BINDING_MISMATCH", "LOCAL_EFFECT_TREE_MATCH_ONLY",
        "UNAVAILABLE", "DECLARED_DISJOINT_REQUIRES_LIVE_CHECK", "UNVERIFIED",
    }

    MODULES = ("session_decision.py", "session_checkpoint_resume.py",
               "session_recovery_route.py", "session_cycle_guard.py")

    def test_declared_top_level_statuses_are_all_classified(self):
        """Declared-status coverage, NOT exhaustive reachability.

        SEMER's integration review of this change (#336, head 605044db5dba)
        asked for this to be named for what it is: the set below was written by
        reading the modules, so this test cannot detect a NEWLY reachable status
        that nobody added to it. The scan test below covers part of that gap and
        states its own.
        """
        classified = set(self.tool.NEEDS_ATTENTION) | set(self.tool.MAY_PROCEED)
        self.assertEqual(sorted(self.DECLARED_TOP_LEVEL - classified), [])
        self.assertEqual(len(self.DECLARED_TOP_LEVEL), 14)

    def test_every_status_literal_found_by_scan_is_accounted_for(self):
        """Every status literal in the kernel modules is classified or declared
        non-verdict, so a NEW literal in these shapes turns this red.

        What it catches: a status added as `"status": "X"`, `status = "X"` or
        `out["status"] = "X"` in any of the four modules.
        What it cannot catch, demonstrated rather than claimed: a status written
        as a branch of a conditional expression. `NO_DECLARED_INDEPENDENT_CANDIDATE`
        is real, reachable and classified, and this scan does not see it, because
        in session_recovery_route.py it is the `else` arm of a ternary. The
        assertion below pins that blind spot: if the shape changes, this test
        goes red and whoever touches it reads this note.
        """
        pattern = re.compile(r'"status"\s*:\s*"([A-Z_]+)"'
                             r'|status"?\]?\s*=\s*\(?\s*"([A-Z_]+)"')
        tools_dir = TOOL.parent
        found = set()
        for name in self.MODULES:
            source = (tools_dir / name).read_text(encoding="utf-8")
            self.assertTrue(source, name)
            for match in pattern.finditer(source):
                found.add(match.group(1) or match.group(2))
        self.assertTrue(len(found) >= 20, "scan found only %d literals" % len(found))
        classified = set(self.tool.NEEDS_ATTENTION) | set(self.tool.MAY_PROCEED)
        unaccounted = sorted(found - classified - self.NOT_A_TOP_LEVEL_VERDICT)
        self.assertEqual(unaccounted, [], "unclassified status literal(s): %s"
                         % unaccounted)
        self.assertNotIn("NO_DECLARED_INDEPENDENT_CANDIDATE", found)
        self.assertIn("NO_DECLARED_INDEPENDENT_CANDIDATE", self.DECLARED_TOP_LEVEL)


if __name__ == "__main__":
    unittest.main()
