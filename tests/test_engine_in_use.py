#!/usr/bin/env python3
"""engine-in-use/use.py on a small Library made here: the record, its refusals, and that a hand-edited record is not believed.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5.6 (Claude Code cloud). The search itself is tested in tests/test_engine_suites.py.
"""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("engine_in_use", ROOT / "engine-in-use/use.py")
U = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(U)
VERDICT = 'VERDICT=CONFIRMED_BOUNDED SEAT=MAAT WITNESS=https://github.com/Sangaa/ARGO-Research/pull/1 SCOPE="one case"'


def card(cid, title, verifier):
    return {"id": cid, "title": title, "mechanisms": ["made for a test"], "problem": title, "failure": title, "correction": title,
            "transfer": title, "limits": "synthetic", "source": {"url": "https://github.com/Sangaa/ARGO-Research", "visibility": "public"},
            "status": "SOURCE_ONLY", "author": "CLAUDE", "extractor": "CLAUDE", "verifier": verifier}


class EngineInUse(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lib, self.rec = Path(tmp.name) / "lib", Path(tmp.name) / "r.json"
        (self.lib / "cards").mkdir(parents=True)
        (self.lib / "index").mkdir()
        self.git("init", "-q")
        for c in (card("good-1", "quartz lantern repair", VERDICT), card("idea-1", "violet anchor drift", None)):
            (self.lib / "cards" / (c["id"] + ".json")).write_text(json.dumps(c))
        (self.lib / "index/card_codes.txt").write_text("good-1 #guard-design\nidea-1 #time-date\n")
        self.commit()

    def git(self, *a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=self.lib, check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    def run_it(self, cmd, *a):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            U.main([cmd, "--library", str(self.lib), "--record", str(self.rec), *a])
        return out.getvalue()

    def refused(self, words, cmd, *a):
        before = self.rec.read_bytes() if self.rec.exists() else None
        with self.assertRaisesRegex(ValueError, words):
            self.run_it(cmd, *a)
        self.assertEqual(before, self.rec.read_bytes() if self.rec.exists() else None)

    def start(self):
        return self.run_it("open", "--by", "CLAUDE", "--need", "a lantern", "--relevant-if", "it repairs one", "--plan", "buy a new one",
                           "--library-ref", "HEAD")

    def ask(self, words="quartz lantern", *more):
        return self.run_it("ask", "--words", words, "--why", "the thing", *more)

    def data(self):
        return json.loads(self.rec.read_text())

    def test_a_relevant_card_closes_the_record(self):
        self.assertIn("2 cards, 1 eligible", self.start())
        self.assertIn("card: good-1", self.ask())
        self.run_it("look", "--word", "RELEVANT", "--reason", "it repairs it")
        self.run_it("close", "--effect", "CHANGED_PLAN", "--because", "repair, not buy", "--idea", "idea-1")
        d = self.data()
        self.assertEqual((d["decision"], d["card"], d["effect"], d["ideas_not_eligible"], d["plan_before"]),
                         ("FOUND", "good-1", "CHANGED_PLAN", ["idea-1"], "buy a new one"))
        self.refused("this record is closed", "close", "--effect", "NO_HELP", "--because", "second thoughts")

    def test_the_record_stays_on_the_library_it_was_opened_on(self):
        self.start()
        self.git("rm", "-q", "cards/good-1.json")
        (self.lib / "index/card_codes.txt").write_text("idea-1 #time-date\n")
        self.commit()
        self.assertIn("card: good-1", self.ask())

    def test_a_card_edited_into_the_record_is_refused(self):
        self.start()
        self.ask()
        d = self.data()
        d["trail"]["steps"][0]["card"] = "idea-1"
        self.rec.write_text(json.dumps(d))
        self.refused("the record says 'idea-1'", "look", "--word", "RELEVANT", "--reason", "x")

    def test_a_need_rewritten_after_opening_is_refused(self):
        self.start()
        self.ask()
        d = self.data()
        d["trail"]["need"] = "another need"
        self.rec.write_text(json.dumps(d))
        self.refused("opening was changed", "look", "--word", "RELEVANT", "--reason", "x")

    def test_a_plan_rewritten_after_a_card_was_seen_is_refused(self):
        self.start()
        self.ask()
        d = self.data()
        d["plan_before"] = "repair it, as the card says"
        self.rec.write_text(json.dumps(d))
        self.refused("opening was changed", "look", "--word", "RELEVANT", "--reason", "x")

    def test_four_word_questions_when_no_code_fits(self):
        self.start()
        for words in ("violet anchor", "anchor drift", "violet drift"):
            self.assertIn("card: None", self.ask(words))
        self.refused("must take the other route", "ask", "--words", "violet anchor drift", "--why", "last")
        self.assertIn("questions left: 0", self.ask("violet anchor drift", "--no-code-fits", "no code speaks of anchors"))
        self.run_it("close", "--effect", "NO_HELP", "--because", "nothing on it")
        self.assertEqual((self.data()["decision"], self.data()["trail"]["no_code"]), ("NO_EXPERIENCE", "no code speaks of anchors"))

    def test_a_line_added_to_the_trail_by_hand_is_refused(self):
        self.start()
        self.ask()
        d = self.data()
        d["trail"]["steps"][0]["note"] = "added by hand"
        self.rec.write_text(json.dumps(d))
        self.refused("did not write", "look", "--word", "RELEVANT", "--reason", "x")

    def test_an_eligible_or_unknown_card_is_not_an_idea(self):
        self.start()
        self.ask()
        self.run_it("look", "--word", "RELEVANT", "--reason", "yes")
        for wrong in ("good-1", "no-such-card"):
            self.refused("not eligible; " + wrong, "close", "--effect", "NO_HELP", "--because", "x", "--idea", wrong)

    def test_no_help_from_the_cards_cannot_be_called_a_change(self):
        self.start()
        for words in ("violet anchor", "anchor drift", "violet drift"):
            self.assertIn("card: None", self.ask(words))
        self.assertIn("card: good-1", self.ask("anchor drift", "--code", "#guard-design"))
        self.run_it("look", "--word", "NOT_RELEVANT", "--reason", "another thing")
        self.refused("none can have changed", "close", "--effect", "CHANGED_PLAN", "--because", "x")
        self.run_it("close", "--effect", "NO_HELP", "--because", "nothing on it")
        self.assertEqual((self.data()["decision"], self.data()["card"]), ("NO_EXPERIENCE", None))

    def test_a_record_is_not_opened_twice(self):
        self.start()
        self.refused("already there", "open", "--by", "CLAUDE", "--need", "n", "--relevant-if", "r", "--plan", "p", "--library-ref", "HEAD")

    def test_the_plan_is_written_before_the_first_question(self):
        self.refused("plan must say", "open", "--by", "CLAUDE", "--need", "n", "--relevant-if", "r", "--plan", " ", "--library-ref", "HEAD")


if __name__ == "__main__":
    unittest.main()
