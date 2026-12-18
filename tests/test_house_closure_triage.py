import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
import pathlib as _pathlib, sys as _sys  # noqa: E402
# Moved here from tools/ on 2026-12-18: the gate collects tests/test_*.py, so
# while these lived beside their subject nothing ever ran them. The subject
# still lives in tools/, hence the path insert that every other module here uses.
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent.parent / "tools"))
from house_closure_triage import main
from house_closure_triage import classify

class T(unittest.TestCase):
    def base(self, **kw):
        p=dict(number=1,headRefOid="h",baseRefOid="b",baseRefName="main",isDraft=False,mergeStateStatus="CLEAN",statusCheckRollup=[{"conclusion":"SUCCESS"}])
        p.update(kw)
        return classify(p)
    def test_clean_not_authority(self):
        self.assertEqual(self.base()["next_actions"],["INSPECT_EXACT_EVIDENCE_AND_HOLD"])
        self.assertEqual(self.base()["authority"],"NONE")
    def test_green_stale(self):
        self.assertIn("SYNC_TARGET_AND_REVALIDATE",self.base(mergeStateStatus="BEHIND")["next_actions"])
    def test_draft(self):
        self.assertIn("INSPECT_DRAFT_DISPOSITION",self.base(isDraft=True)["next_actions"])
    def test_target(self):
        self.assertIn("PRESERVE_EXPLICIT_TARGET",self.base(baseRefName="feature")["next_actions"])
    def test_empty(self):
        self.assertIn("RETRIEVE_REQUIRED_CHECKS",self.base(statusCheckRollup=[])["next_actions"])
    def test_failure(self):
        self.assertIn("INSPECT_FAILED_CHECK",self.base(statusCheckRollup=[{"conclusion":"FAILURE"}])["next_actions"])
    def test_pending(self):
        self.assertIn("WAIT_OR_INSPECT_PENDING_CHECK",self.base(statusCheckRollup=[{"status":"QUEUED"}])["next_actions"])
    def test_conflict(self):
        self.assertIn("RECONCILE_CONFLICT",self.base(mergeStateStatus="DIRTY")["next_actions"])
    def test_missing_binding(self):
        self.assertIn("RETRIEVE_HEAD_AND_BASE",self.base(baseRefOid=None)["next_actions"])
    def test_skipped_only(self):
        self.assertIn("NO_SUCCESS_CHECK_OBSERVED",self.base(statusCheckRollup=[{"conclusion":"SKIPPED"}])["next_actions"])
    def test_source_bound_to_collection_path(self):
        row = dict(url="https://example.org/pull/1", headRefOid="a"*40,
                   baseRefOid="b"*40, origin="api")
        raw = json.dumps([row])
        def collect(*args):
            out = io.StringIO()
            with patch.object(sys, "argv", ["triage", *args]), redirect_stdout(out):
                main()
            return json.loads(out.getvalue())["observations"][0]

        with patch("house_closure_triage.subprocess.check_output", return_value=raw):
            live = collect("--repo", "example/repo")
        self.assertEqual(live["origin"], "api")
        self.assertEqual(live["authority"], "NONE")
        with tempfile.TemporaryDirectory() as d:
            from pathlib import Path
            path = Path(d) / "rows.json"
            path.write_text(raw, encoding="utf-8")
            self.assertEqual(collect("--input", str(path))["origin"], "file")
        self.assertNotIn("origin", classify(row))

if __name__=="__main__":
    unittest.main()
