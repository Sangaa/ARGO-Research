"""session_receipt_review: the three refusals no test pinned (HERMUZ tooltest C, #571).

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-689f7b06e5054a1f93a7cdc93c4ef14b (self-claimed). SESSION-DERIVED / AWAITS REVIEW.

HERMUZ removed tools/session_receipt_review.py lines 16, 19 and 34 one at a time and no test
noticed. Each test below holds every other input valid, so the guard under test is the one
that decides, and each input is one that the tool WITHOUT that guard would accept as a
matching receipt (or crash on), not merely refuse with another message:
  16 claims that are a mapping but not a dict  -> without the guard: a MATCH row
  19 a receipt for an attempt not in the ledger -> without the guard: KeyError, not a refusal
  34 the attempt directory is a symlink to a real, valid receipt -> without the guard: MATCH
The control proves the shared fixture really produces LOCAL_RECEIPT_BYTES_MATCH.
"""
from pathlib import Path
import sys
import tempfile
import types
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

import session_command_receipt as receipt  # noqa: E402
import session_receipt_review as srr  # noqa: E402

LEDGER = {"cycle_id": "C1", "events": [
    {"id": "A1", "kind": "attempt", "task": "T1", "method": "M1", "condition": "K1"}]}
CHECKED = {"recorded_outcomes": {"A1": "DONE"}}
BINDING = {"cycle": "C1", "attempt": "A1", "task": "T1", "method": "M1", "condition": "K1"}


class ReceiptReviewRefusals(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.root = base / "root"
        self.root.mkdir()
        got = receipt.run(self.root / "A1", base, BINDING, [sys.executable, "-c", "pass"], 30)
        self.assertEqual(got["status"], "LOCAL_RECEIPT_BYTES_MATCH")
        self.sha = got["receipt_sha256"]
        self.base = base

    def test_control_valid_receipt_matches(self):
        rows = srr.review(LEDGER, CHECKED, {"A1": self.sha}, self.root)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "LOCAL_RECEIPT_BYTES_MATCH")
        self.assertEqual(rows[0]["exit"], 0)
        self.assertFalse(rows[0]["needs_reconciliation"])

    def test_line16_mapping_that_is_not_a_dict_is_refused(self):
        claims = types.MappingProxyType({"A1": self.sha})
        with self.assertRaisesRegex(ValueError, r"^command_receipts must be an object$"):
            srr.review(LEDGER, CHECKED, claims, self.root)

    def test_line19_receipt_for_an_attempt_outside_the_ledger_is_refused(self):
        other = dict(BINDING, attempt="A2")
        got = receipt.run(self.root / "A2", self.base, other, [sys.executable, "-c", "pass"], 30)
        self.assertEqual(got["status"], "LOCAL_RECEIPT_BYTES_MATCH")
        with self.assertRaisesRegex(ValueError,
                                    r"^command receipt must name a current-cycle attempt$"):
            srr.review(LEDGER, CHECKED, {"A2": got["receipt_sha256"]}, self.root)

    def test_line34_symlinked_attempt_directory_is_unverified(self):
        link_root = self.base / "linkroot"
        link_root.mkdir()
        (link_root / "A1").symlink_to(self.root / "A1", target_is_directory=True)
        rows = srr.review(LEDGER, CHECKED, {"A1": self.sha}, link_root)
        self.assertEqual(rows[0]["status"], "UNVERIFIED")
        self.assertNotIn("receipt_sha256", rows[0])
        self.assertTrue(rows[0]["needs_reconciliation"])


if __name__ == "__main__":
    unittest.main()
