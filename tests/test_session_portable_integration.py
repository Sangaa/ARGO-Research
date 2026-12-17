"""Run real Research and pinned Library code in fresh directories without clones.

Research source is copied from the candidate under test; the Library package
is a frozen external source, not the current Library working tree.
"""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "install_session_kernel.py"
CAPSULE = ROOT / "tools" / "portable" / "library-runtime-r01.json"
LIB_REV = "06dfbe38f4bebfa498e8179bbea8928ca57b3ef1"
CARD_REV = "2333cacc09164b8bc37a9be9e8fc2950c3d0a40d"
CARD_BLOB = "e7514c4617d4494039af87cd8a0d1c19228dfe77"
PINS = {
    "tools/search.py": "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a",
    "tools/session_experience_review.py": "504ad3c6c4b42ddd3b8e55d10ce29a50319e362e",
    "tools/portable_card_corpus.py": "50929d51c097d9bd89787bc7acb286a7b7a569e5",
    "portable/session-experience-selected-r01.json": CARD_BLOB,
}


def blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def current_kernel_files(tools):
    """Collect current flat local Python imports plus the example input.

    The frozen capsules have their own independent byte/pin tests.
    A missing or dynamic dependency still fails the real isolated CLI.
    """
    pending = ["session_decision.py"]
    seen = set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        source = ast.parse((tools / name).read_bytes(), filename=name)
        for node in ast.walk(source):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                modules = [node.module] if node.module else []
            else:
                continue
            for module in modules:
                candidate = module.split(".")[0] + ".py"
                if (tools / candidate).is_file() and candidate not in seen:
                    pending.append(candidate)
    return sorted(seen | {"session-decision-example.json"})


class PortableIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.lib = self.root / "lib"
        self.kernel = self.root / "kernel"
        self.kernel.mkdir()
        # Test current source, not the names from a frozen historical capsule.
        for name in current_kernel_files(ROOT / "tools"):
            shutil.copyfile(ROOT / "tools" / name, self.kernel / name)
        self.data = self.root / "input.json"
        request = json.loads((self.kernel / "session-decision-example.json").read_bytes())
        for task in request["ledger"]["tasks"]:
            task["experience"]["revision"] = CARD_REV
        self.data.write_text(json.dumps(request), encoding="utf-8")
        raw = CAPSULE.read_bytes()
        doc = json.loads(raw)
        self.assertEqual(doc["revision"], LIB_REV)
        self.assertEqual({row["path"]: row["blob"] for row in doc["files"]}, PINS)
        for row in doc["files"]:
            self.assertEqual(blob(row["source"].encode()), PINS[row["path"]])
        code, out = self.install(raw)
        self.assertEqual((code, out["status"]), (0, "SOURCE_CAPSULE_EXTRACTED"))

    def install(self, raw, dest=None):
        f = self.root / "package.json"
        f.write_bytes(raw)
        p = subprocess.run([sys.executable, "-I", str(TOOL), str(f),
                            "--kind", "library", "--source-revision", LIB_REV,
                            "--expected-blob", blob(raw), "--dest", str(dest or self.lib)],
                           capture_output=True, text=True, cwd=self.root)
        return p.returncode, json.loads(p.stdout)

    def decision(self, expected=CARD_BLOB, with_capsule=True):
        args = [sys.executable, "-I", str(self.kernel / "session_decision.py"),
                str(self.data), "--repo", str(self.root / "absent-repo"),
                "--library", str(self.lib)]
        if with_capsule:
            args.extend(["--library-capsule",
                         str(self.lib / "portable/session-experience-selected-r01.json"),
                         "--expected-library-capsule-blob", expected])
        p = subprocess.run(args, cwd=self.root, capture_output=True, text=True)
        self.assertTrue(p.stdout.strip(), msg=f"decision exit={p.returncode}; stderr={p.stderr}")
        return p.returncode, json.loads(p.stdout)

    def test_real_offline_integration(self):
        code, out = self.decision()
        self.assertEqual((code, out["status"], out["next"]["method"]),
                         (0, "CONTINUE_ELIGIBLE_WORK", "api"))
        exp = out["experience"]
        self.assertEqual((exp["corpus_scope"], exp["cards_read"], exp["capsule_blob"]),
                         ("SELECTED_CARDS_ONLY", 8, CARD_BLOB))
        self.assertEqual(exp["library_revision"], CARD_REV)
        self.assertTrue(exp["groups"]["own_card_declared"])
        self.assertTrue(all(x["judgment"] == "NOT_ASSESSED"
                            for x in out["experience_applicability"]["candidates"]))
        self.assertFalse((self.lib / ".git").exists())
        self.assertFalse((self.kernel / ".git").exists())
        print("Actual offline decision and eight-card retrieval, no target checkouts")

    def test_wrong_capsule_and_missing_checkout_are_not_no_hits(self):
        for expected, enabled in (("a"*40, True), (CARD_BLOB, False)):
            code, out = self.decision(expected, enabled)
            self.assertEqual((code, out["experience"]["status"]), (0, "UNAVAILABLE"))
            self.assertEqual(out["next"]["method"], "api")

    def test_capsule_path_traversal_rejected(self):
        doc = json.loads(CAPSULE.read_bytes())
        doc["files"][0]["path"] = "../escape.py"
        dest = self.root / "other"
        code, _ = self.install(json.dumps(doc).encode(), dest)
        self.assertEqual(code, 2)
        self.assertFalse(dest.exists())

    def test_stop_no_retrieval(self):
        self.data.write_text(json.dumps({"stop": {"reason": "OWNER_STOP",
            "evidence": {"origin": "fixture", "ref": "stop"}}}))
        code, out = self.decision()
        self.assertEqual((code, out["status"]), (0, "STOP_RECORDED"))
        self.assertNotIn("experience", out)


if __name__ == "__main__":
    unittest.main()
