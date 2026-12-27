"""engine-use/use_engine.py: what the entry point itself decides. The search and the trail rules are the engine's and have their own suites.

A stand-in engine is used: no Library is needed here. The real path is the published use in engine-use/uses/."""
import contextlib, importlib.util, io, json, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load():
    spec = importlib.util.spec_from_file_location("use_engine", ROOT / "engine-use/use_engine.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

class Engine:
    MAX_ASKS = 4
    @staticmethod
    def _text(name, v):
        if not v or not v.strip(): raise ValueError(name)
        return v.strip()
    @staticmethod
    def ask(t, route, q, code, why):
        t["steps"].append({"route": route, "question": q, "code": code, "card": "near", "look": None}); return "near"
    @staticmethod
    def look(t, word, why): t["steps"][-1]["look"] = word
    @staticmethod
    def trail_receipt(t):
        found = t["steps"][-1]["look"] == "RELEVANT"
        return {"reason": "FOUND" if found else "NOTHING", "selection": {"selected_id": "near" if found else None},
                "ask_look": {"searched": [{"considered": [{"id": "near", "eligible": True}, {"id": "idea", "eligible": False}],
                                           "coded_not_eligible": ["idea", "other"]}]}}

class Use(unittest.TestCase):
    def setUp(self):
        self.m, self.tmp = load(), tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.file = Path(self.tmp.name) / "u.json"
        class Runner:
            LIB_SHA = "lock"
            lay = staticmethod(lambda eng, lib: (Engine, {"near": b'{"id": "near"}'}, None, None))
        self.m.runner = lambda: Runner
        self.go("open", "--seat", "ARGO", "--work", "w", "--need", "n", "--relevant-if", "r")
    def go(self, phase, *a):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.m.main([phase, "--use", str(self.file), *a])
        return json.loads(self.file.read_text())
    def ask(self, *a): return self.go("ask", "--library", ".", "--question", "two words", "--why", "y", *a)
    def look(self, w): return self.go("look", "--library", ".", "--word", w, "--why", "y")
    def close(self, *a): return self.go("close", "--library", ".", "--changed", "c", "--without", "x", *a)
    def refused(self, f, *a):
        before = self.file.read_bytes()
        with self.assertRaises(SystemExit) as e: f(*a)
        self.assertNotIn(e.exception.code, (0, None))
        self.assertEqual(self.file.read_bytes(), before)

    def test_a_found_use_closes_with_its_card_and_the_ideas_once_each(self):
        self.ask(); self.look("RELEVANT")
        got = self.close()
        self.assertEqual((got["outcome"], got["card"], got["ideas_not_eligible"]), ("FOUND", "near", ["idea", "other"]))
        self.assertEqual((got["changed"], got["without"]), ("c", "x"))
    def test_the_code_decides_the_route(self):
        self.assertEqual(self.ask("--code", "#x")["trail"]["steps"][0]["route"], "code")
        self.assertEqual(self.ask()["trail"]["steps"][1]["route"], "words")
    def test_an_unfinished_use_says_why_it_stopped(self):
        self.ask(); self.look("PARTIAL")
        self.refused(self.close)
        got = self.close("--stopped", "no time")
        self.assertEqual((got["outcome"], got["card"], got["stopped"]), ("STOPPED", None, "no time"))
    def test_a_finished_use_is_not_called_stopped(self):
        self.ask(); self.look("RELEVANT")
        self.refused(self.close, "--stopped", "x")
    def test_four_questions_and_nothing_is_a_full_use(self):
        for _ in range(4): self.ask(); self.look("PARTIAL")
        got = self.close()
        self.assertEqual((got["outcome"], got["card"], got["ideas_not_eligible"]), ("NOTHING", None, ["idea", "other"]))
    def test_a_fourth_card_not_looked_at_can_only_be_stopped(self):
        for _ in range(3): self.ask(); self.look("PARTIAL")
        self.ask()
        self.refused(self.close)
        self.assertEqual(self.close("--stopped", "called away")["outcome"], "STOPPED")
    def test_what_changed_and_what_without_are_both_asked_for(self):
        self.ask(); self.look("RELEVANT")
        self.refused(self.go, "close", "--library", ".", "--changed", "c")
        self.refused(self.go, "close", "--library", ".", "--without", "x")
    def test_a_closed_use_and_an_existing_file_are_not_written_again(self):
        self.ask(); self.look("RELEVANT"); self.close()
        self.refused(self.ask)
        self.refused(self.go, "open", "--seat", "S", "--work", "w", "--need", "n", "--relevant-if", "r")

if __name__ == "__main__":
    unittest.main()
