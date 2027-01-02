"""engine-use/use_engine.py: what the entry point itself decides. The search and the trail rules are the engine's and have their own suites.

A stand-in engine is used: no Library is needed here. The real path is the published use in engine-use/uses/."""
import contextlib, importlib.util, io, json, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load():
    spec = importlib.util.spec_from_file_location("use_engine", ROOT / "engine-use/use_engine.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

class Engine:
    MAX_ASKS = 4
    CODES = {"near": ["#x"], "idea": ["#x"], "named": ["#none"], "named-r02": ["#none"], "other": ["#none"]}
    @staticmethod
    def _text(name, v):
        if not v or not v.strip(): raise ValueError(name)
        return v.strip()
    @staticmethod
    def open_trail(need, relevant_if, by):
        return {"need": Engine._text("need", need), "relevant_if": Engine._text("relevant_if", relevant_if), "by": Engine._text("by", by), "no_code": None, "steps": []}
    @staticmethod
    def ask(t, route, q, code, why):
        if code == "#none": raise ValueError("no eligible card is left under #none; not eligible, as an idea only: named-r02, other")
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
        self.m.LOCKS = [("older", "older ids", "v2"), ("lock", "ids", "v1")]  # two, so the first and the current one differ, in rule too (MAAT, Research #955 8124405010, #962 8125164658)
        self.blobs, self.laid, self.cannot_lay = {"a.py": "1"}, [], None
        test = self
        class Runner:
            LIB_SHA, LOCK_IDS_SHA256, __file__ = "e9", "e9 ids", __file__
            engine_blobs = staticmethod(lambda: dict(test.blobs))
            git_blob = staticmethod(lambda b: "b")
            def lay(self, eng, lib):
                if test.cannot_lay: raise test.cannot_lay
                test.laid.append((self.LIB_SHA, self.LOCK_IDS_SHA256))
                return Engine, {"near": b'{"id": "near", "verifier": "CONFIRMED, only on Linux"}'}, None, None
        self.m.runner = Runner
        self.open()
        self.laid.clear()
    def open(self, **over):
        given = {**{"library": ".", "seat": "ARGO", "work": "w", "need": "n", "relevant-if": "r"}, **over}
        return self.go("open", *[x for k, v in given.items() if v is not None for x in ("--" + k, v)])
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

    def test_the_verdict_with_its_limits_is_shown_after_the_word_and_not_before(self):
        said = []
        for phase, more in (("ask", ("--question", "two words", "--why", "y")), ("look", ("--word", "PARTIAL", "--why", "y"))):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.m.main([phase, "--use", str(self.file), "--library", ".", *more])
            said.append("only on Linux" in out.getvalue())
        self.assertEqual(said, [False, True])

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
    def broken_replay(self, error=ValueError("question 1 now returns another card")):
        def broken(t): raise error
        saved = Engine.trail_receipt
        self.addCleanup(setattr, Engine, "trail_receipt", staticmethod(saved))
        Engine.trail_receipt = staticmethod(broken)
    def finished_then_broken(self, *looks):
        for w in looks: self.ask(); self.look(w)
        self.broken_replay()
        got = self.close()
        self.assertEqual((got["outcome"], got["card"], got["replay_error"]), ("REPLAY_FAILED", None, "ValueError: question 1 now returns another card"))
        self.assertNotIn("ideas_not_eligible", got)
        self.refused(self.go, "replay", "--library", ".")
    def test_a_found_use_whose_replay_fails_still_closes_and_says_so(self): self.finished_then_broken("RELEVANT")
    def test_a_full_use_whose_replay_fails_still_closes_and_says_so(self): self.finished_then_broken(*["PARTIAL"] * 4)
    def test_a_replay_that_fails_with_any_kind_of_error_still_closes(self):
        self.ask(); self.look("RELEVANT")
        before = self.file.read_bytes()
        for error, said in ((KeyError("selection"), "KeyError: 'selection'"), (TypeError("x"), "TypeError: x"), (OSError("gone"), "OSError: gone")):
            with self.subTest(said):
                self.file.write_bytes(before); self.broken_replay(error)
                got = self.close()
                self.assertEqual((got["outcome"], got["card"], got["replay_error"]), ("REPLAY_FAILED", None, said))
    def test_a_refused_question_is_kept_with_its_ideas_and_not_in_the_trail(self):
        with self.assertRaises(SystemExit): self.ask("--code", "#none")
        use = json.loads(self.file.read_text())
        self.assertEqual(use["trail"]["steps"], [])
        self.assertEqual([(q["code"], q["ideas"]) for q in use["refused"]], [("#none", ["named-r02", "other"])])  # not `idea` (a word of the message) nor `named` (inside another name)
        self.ask(); self.look("RELEVANT")
        got = self.close("--helped", "named-r02")
        self.assertEqual((got["helped"], got["ideas_not_eligible"], len(got["refused"])), ("named-r02", ["idea", "other"], 1))
    def test_the_card_that_helped_is_one_this_use_showed(self):
        self.ask(); self.look("RELEVANT")
        self.refused(self.close, "--helped", "named-r02")
        self.assertEqual(self.close("--helped", "idea")["helped"], "idea")
    def test_a_use_is_opened_on_the_doors_own_lock_with_its_ids(self):
        use = json.loads(self.file.read_text())
        self.assertEqual((use["library_sha"], use["eligible_ids_sha256"]), ("lock", "ids"))
        self.ask()
        self.assertEqual(self.laid, [("lock", "ids")])  # not E9's
    def test_after_the_lock_moves_an_open_use_can_only_be_stopped(self):
        self.ask(); self.look("RELEVANT")
        self.m.LOCKS.append(("new", "new ids", "v1"))
        self.refused(self.ask); self.refused(self.look, "PARTIAL"); self.refused(self.close); self.refused(self.close, "--stopped", " ")
        self.refused(self.go, "no_code", "--library", ".", "--why", "y")
        self.broken_replay()  # nothing may be asked again on the way out
        got = self.close("--stopped", "the lock moved")
        self.assertEqual((got["outcome"], got["library_sha"]), ("STOPPED", "lock"))
    def test_a_closed_use_replays_on_its_own_lock_after_a_move(self):
        self.ask(); self.look("RELEVANT")
        self.refused(self.go, "replay", "--library", ".")
        self.close(); self.m.LOCKS.append(("new", "new ids", "v1")); self.laid.clear()
        before = self.file.read_bytes()
        self.go("replay", "--library", ".")
        self.assertEqual((self.laid, self.file.read_bytes()), ([("lock", "ids")], before))
        for k, v in (("card", "other"), ("ideas_not_eligible", []), ("outcome", "X"), ("library_sha", "never a lock"), ("eligible_ids_sha256", "x")):
            with self.subTest(k):
                self.file.write_text(json.dumps({**json.loads(before), k: v}))
                self.refused(self.go, "replay", "--library", ".")
    def test_a_new_rule_on_the_same_library_commit_is_a_move(self):
        self.ask(); self.look("RELEVANT")
        self.assertEqual(json.loads(self.file.read_text())["eligibility_rule"], "v1")
        self.m.LOCKS.append(("lock", "v2 ids", "v2"))
        self.refused(self.ask); self.refused(self.close)
        self.assertEqual(self.close("--stopped", "the rule changed")["outcome"], "STOPPED")
    def test_each_use_replays_on_its_own_rule(self):
        self.ask(); self.look("RELEVANT"); self.close()
        old = json.loads(self.file.read_text()); del old["eligibility_rule"]  # as the uses of the first day
        self.m.LOCKS.append(("lock", "v2 ids", "v2")); self.laid.clear()
        self.file.write_text(json.dumps(old)); self.go("replay", "--library", ".")
        new = {**old, "eligibility_rule": "v2", "eligible_ids_sha256": "v2 ids"}
        self.file.write_text(json.dumps(new)); self.go("replay", "--library", ".")
        self.assertEqual(self.laid, [("lock", "ids"), ("lock", "v2 ids")])
        for bad in ("v1", "v3"):  # the other rule, and one that is not a rule
            with self.subTest(bad):
                self.file.write_text(json.dumps({**new, "eligibility_rule": bad}))
                self.refused(self.go, "replay", "--library", ".")
    def test_v2_drops_the_e9_word_clause_and_v1_and_the_runner_keep_it(self):
        real = load()  # the real run_e9.py, with a stand-in tier: every card is T2 except `low`
        cards = {"c%02d" % i: {"id": "c%02d" % i} for i in range(15)}
        cards.update(e9={"id": "e9", "t": "seen in E9"}, low={"id": "low"})
        texts = {c: json.dumps(v).encode() for c, v in cards.items()}
        got = {}
        for rule in ("v1", "v2"):
            m = real.ruled(rule)
            m.rule_tier = lambda: (lambda card: "T0" if card["id"] == "low" else "T2")
            m.ids_sha256 = lambda ids, m=m: m.LOCK_IDS_SHA256
            got[rule] = m.eligible_ids(texts)
        self.assertEqual((got["v2"] - got["v1"], got["v1"] - got["v2"], "low" in got["v2"]), ({"e9"}, set(), False))
        self.assertTrue(real.runner().SELFREF_RE.search("seen in e9"))
    def test_an_older_use_without_the_new_fields_still_closes_and_replays(self):
        self.ask(); self.look("RELEVANT")
        use = json.loads(self.file.read_text())
        for k in ("eligible_ids_sha256", "eligibility_rule", "engine", "plan"): del use[k]
        self.file.write_text(json.dumps(use))
        self.assertNotIn("engine_changed", self.close())
        self.go("replay", "--library", ".")
    def test_an_engine_file_that_changed_since_open_is_named(self):
        self.ask(); self.look("RELEVANT")
        self.blobs.update({"a.py": "2", "b.py": "1"})
        self.assertEqual(self.close()["engine_changed"], ["a.py", "b.py"])
    def test_what_changed_and_what_without_are_both_asked_for(self):
        self.ask(); self.look("RELEVANT")
        self.refused(self.go, "close", "--library", ".", "--changed", "c")
        self.refused(self.go, "close", "--library", ".", "--without", "x")
    def test_a_closed_use_and_an_existing_file_are_not_written_again(self):
        self.ask(); self.look("RELEVANT"); self.close()
        self.refused(self.ask)
        self.refused(self.open)
    def test_a_use_opens_only_where_the_engine_can_be_laid(self):  # else ask and close both refuse, and nobody counts the open use
        self.file.unlink()
        for error in (ValueError("pinned"), OSError("no such library"), KeyError("k"), SystemExit("blob mismatch")):
            with self.subTest(repr(error)):
                self.cannot_lay = error
                with self.assertRaises(SystemExit) as e: self.open()
                self.assertRegex(str(e.exception.code), r"^REFUSED \(nothing was written\).*" + str(error))
                self.assertFalse(self.file.exists())
        self.cannot_lay = SystemExit("REFUSED: said already")
        with self.assertRaises(SystemExit) as e: self.open()
        self.assertEqual(e.exception.code, "REFUSED: said already")
        self.cannot_lay = None
        self.assertEqual((self.open()["trail"]["steps"], self.laid), ([], [("lock", "ids")]))  # laid on the lock it is opened on
    def test_a_later_step_that_cannot_lay_refuses_and_the_use_closes_once_it_can(self):
        for error in (ValueError("pinned"), OSError("no such library")):
            with self.subTest(repr(error)):
                self.cannot_lay = error
                self.refused(self.ask); self.refused(self.close, "--stopped", "s")
        self.cannot_lay = None
        self.assertEqual(self.close("--stopped", "s")["outcome"], "STOPPED")
    def test_opening_inside_this_public_repository_says_so_and_outside_does_not(self):
        given = ["--library", ".", "--seat", "ARGO", "--work", "w", "--need", "n", "--relevant-if", "r"]
        def said(path, root):
            self.m.REPO = root
            with contextlib.redirect_stdout(io.StringIO()) as out: self.m.main(["open", "--use", str(path), *given])
            return "This repository is public" in out.getvalue()
        here = Path(self.tmp.name).resolve()
        (here / "repo").mkdir(); (here / "room").mkdir()
        self.assertEqual((said(here / "repo/a.json", here / "repo"), said(here / "room/a.json", here / "repo")), (True, False))
    def test_a_use_with_a_blank_opening_is_not_written(self):
        self.file.unlink()
        for k in ("library", "seat", "work", "need", "relevant-if"):
            for blank in (None,) if k == "library" else (None, " "):
                with self.subTest(k, blank=blank):
                    with self.assertRaises(SystemExit) as e: self.open(**{k: blank})
                    if blank is None: self.assertEqual(e.exception.code, 2)  # the argument is asked for
                    else: self.assertEqual(e.exception.code, "REFUSED (nothing was written): " + {"seat": "by", "relevant-if": "relevant_if"}.get(k, k))  # by its own check, not by another refusal
                    self.assertFalse(self.file.exists())
    def test_pool_that_cannot_read_a_library_refuses_and_says_why(self):  # each of its two reads on its own (MAAT, Research #955 8124405010)
        for broken in ("lock", "asked"):
            for error in (ValueError("shallow"), OSError("no such library"), SystemExit("blob mismatch")):
                with self.subTest(broken, error=repr(error)):
                    def pool(rule, library, commit):
                        if commit == broken: raise error
                        return {"near"}, "ids"
                    self.m.pool = pool
                    with self.assertRaises(SystemExit) as e: self.go("pool", "--library", ".", "--at", "asked")
                    self.assertRegex(str(e.exception.code), r"^REFUSED \(nothing was written\).*" + str(error))
    def test_a_failure_names_the_shallow_clone_only_when_it_is_the_cause(self):  # HORUS, Research #1094 8284730652
        root = Path(self.tmp.name)
        def git(where, *a):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(where), *a], check=True, capture_output=True, text=True).stdout.strip()
        (root / "full").mkdir(); git(root / "full", "init", "-q")
        commits = []
        for n in "12":
            git(root / "full", "commit", "-q", "--allow-empty", "-m", n); commits.append(git(root / "full", "rev-parse", "HEAD"))
        git(root, "clone", "-q", "--depth", "1", (root / "full").as_uri(), "short")
        (root / "none").mkdir()
        old, new = commits
        self.cannot_lay = ValueError("status 128")
        for library, commit, named in (("short", old, True), ("short", new, False), ("full", old, False), ("full", "f" * 40, False), ("none", old, False), ("absent", old, False)):
            with self.subTest(library, commit=commits.index(commit) if commit in commits else "unknown"):
                self.m.LOCKS = [(commit, "ids", "v2")]
                self.file.unlink(missing_ok=True)
                with self.assertRaises(SystemExit) as e: self.open(library=str(root / library))
                said = [str(e.exception.code)]
                def pool(rule, lib, at): raise ValueError("status 128")
                self.m.pool = pool
                with self.assertRaises(SystemExit) as e: self.go("pool", "--library", str(root / library), "--at", commit)
                for line in said + [str(e.exception.code)]:
                    self.assertIn("status 128", line)  # the first reason is kept
                    self.assertEqual("git fetch --unshallow origin" in line and commit[:8] in line, named, line)
                    self.assertNotIn(str(root), line)
                self.assertFalse(self.file.exists())

if __name__ == "__main__":
    unittest.main()
