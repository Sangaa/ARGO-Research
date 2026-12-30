#!/usr/bin/env python3
"""
Pins tools/seat_footprints.py, the reader of signed footprints.

Arms that must read as attention: a named seat never seen, a seat whose newest footprint is older than the window.
Arms that must read as fine: a seat seen inside the window. Classification arms: scheduled, interactive, ChatGPT,
unknown. Arms that must not count: an unsigned comment, a quoted signature, a relay naming two seats.
Refusals: not a list, a full page without --complete, a bad --now, nothing signed.
Scope arm: a QUIET or NOT_SEEN line names the channels read, and every seat line names where its newest footprint was,
so "quiet" cannot be read as "quiet everywhere" (HORUS). A file with no comment still counts as read, under its
file name (the automated reviewer on the pull request that added looked_in=).

The last class is the negative test: each guard is removed from the source one at a time (the edit is checked to
have taken effect), and the arm it exists for must change its outcome.
"""
import contextlib, importlib.util, io, json, os, pathlib, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "seat_footprints.py"
NOW = "2026-12-30T12:00:00Z"


def load(src=None):
    spec = importlib.util.spec_from_file_location("seat_footprints_under_test", TOOL)
    mod = importlib.util.module_from_spec(spec)
    if src is None:
        spec.loader.exec_module(mod)
    else:
        mod.__file__ = str(TOOL)
        exec(compile(src, str(TOOL), "exec"), mod.__dict__)
    return mod


def c(i, body, at="2026-12-30T11:00:00Z"):
    return {"id": i, "body": body, "created_at": at}


def sched(seat):
    return "%s | done\n`SEAT_ID=%s, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle), SESSION_ID=x`" % (seat, seat)


def run(mod, comments, *args):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "c.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(comments, f)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mod.main([p, "--now", NOW, *args])
        return code, out.getvalue()


class Arms(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_seen_inside_window_is_ok(self):
        code, out = run(self.m, [c(1, sched("ARGO"))], "--seats", "ARGO", "--quiet-hours", "12")
        self.assertEqual(code, 0, out)
        self.assertIn("SEAT=ARGO VERDICT=SEEN", out)

    def test_named_seat_never_seen_needs_attention(self):
        code, out = run(self.m, [c(1, sched("ARGO"))], "--seats", "ARGO,SEMER", "--quiet-hours", "12")
        self.assertEqual(code, 1, out)
        self.assertIn("SEAT=SEMER VERDICT=NOT_SEEN", out)

    def test_old_footprint_is_quiet(self):
        code, out = run(self.m, [c(1, sched("HORUS"), "2026-12-29T20:00:00Z")], "--seats", "HORUS", "--quiet-hours", "12")
        self.assertEqual(code, 1, out)
        self.assertIn("SEAT=HORUS VERDICT=QUIET", out)

    def test_newest_wins(self):
        code, out = run(self.m, [c(1, sched("HORUS"), "2026-12-29T20:00:00Z"), c(2, sched("HORUS"))], "--seats", "HORUS", "--quiet-hours", "12")
        self.assertEqual(code, 0, out)
        self.assertIn("comment=2", out)

    def test_classes(self):
        m = self.m
        self.assertEqual(m.signature("SEAT_ID=WASL | EXECUTOR=ChatGPT Dot")[1], "chatgpt")
        self.assertEqual(m.signature(sched("ARGO"))[1], "scheduled")
        self.assertEqual(m.signature("SEAT_ID=ARGO, EXECUTOR=Claude Opus (جلسة تفاعلية)")[1], "interactive")
        self.assertEqual(m.signature("`SEAT_ID=MAAT`")[1], "unknown")
        self.assertEqual(m.signature("SEAT_ID: thoth · EXECUTOR: Claude, دورية")[0], "THOTH")

    def test_unsigned_quoted_and_relay_do_not_count(self):
        m = self.m
        self.assertIsNone(m.signature("just text, no signature"))
        self.assertIsNone(m.signature("> SEAT_ID=SEMER, EXECUTOR=x\nmy reply without a signature"))
        self.assertEqual(m.signature("SEAT_ID=ARGO ... quoting SEAT_ID=SEMER")[0], "")
        code, out = run(self.m, [c(1, sched("ARGO")), c(2, "SEAT_ID=ARGO relay SEAT_ID=SEMER")], "--seats", "SEMER")
        self.assertEqual(code, 1, out)
        self.assertIn("AMBIGUOUS comment=2", out)

    def test_silence_says_where_it_looked(self):
        kop = "https://api.github.com/repos/OWNER/HOUSE/issues/"
        rows = [dict(c(1, sched("ARGO")), issue_url=kop + "959"),
                dict(c(2, sched("HORUS"), at="2026-12-29T10:00:00Z"), issue_url=kop + "1324")]
        code, out = run(self.m, rows, "--seats", "ARGO,HORUS,ZIRYAB", "--quiet-hours", "12")
        self.assertEqual(code, 1, out)
        self.assertIn("CHANNELS HOUSE#1324,HOUSE#959", out)
        self.assertRegex(out, r"SEAT=HORUS VERDICT=QUIET .*where=HOUSE#1324\).* looked_in=HOUSE#1324,HOUSE#959 \|")
        self.assertIn("SEAT=ZIRYAB VERDICT=NOT_SEEN looked_in=HOUSE#1324,HOUSE#959 |", out)
        self.assertRegex(out, r"SEAT=ARGO VERDICT=SEEN .*where=HOUSE#959\)")
        self.assertNotIn("looked_in", [l for l in out.splitlines() if l.startswith("SEAT=ARGO")][0])
        # A comment without issue_url is placed by the file it came from.
        code, out = run(self.m, [c(3, sched("ARGO"), at="2026-12-29T10:00:00Z")], "--quiet-hours", "12")
        self.assertRegex(out, r"SEAT=ARGO VERDICT=QUIET .* looked_in=\S*c\.json \|")

    def test_an_empty_channel_is_read_not_unread(self):
        with tempfile.TemporaryDirectory() as d:
            full, empty = os.path.join(d, "c101.json"), os.path.join(d, "c102.json")
            with open(full, "w", encoding="utf-8") as f:
                json.dump([dict(c(1, sched("ARGO")), issue_url="https://api.github.com/repos/OWNER/HOUSE/issues/101")], f)
            with open(empty, "w", encoding="utf-8") as f:
                json.dump([], f)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = self.m.main([full, empty, "--now", NOW, "--seats", "ARGO,ZIRYAB"])
        out = out.getvalue()
        self.assertEqual(code, 1, out)
        both = ",".join(sorted(["HOUSE#101", empty]))
        self.assertIn("CHANNELS %s\n" % both, out)
        self.assertIn("SEAT=ZIRYAB VERDICT=NOT_SEEN looked_in=%s |" % both, out)

    def test_refusals(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            for data, extra in (({"not": "a list"}, []), ([c(i, sched("ARGO")) for i in range(100)], []), ([c(1, "unsigned")], [])):
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(data, f)
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    code = self.m.main([p, "--now", NOW, *extra])
                self.assertEqual(code, 2, out.getvalue())
            with open(p, "w", encoding="utf-8") as f:
                json.dump([c(i, sched("ARGO")) for i in range(100)], f)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(self.m.main([p, "--now", NOW, "--complete"]), 0)
                self.assertEqual(self.m.main([p, "--now", "yesterday"]), 2)


class Mutants(unittest.TestCase):
    """Each guard removed alone must change the outcome of the arm it exists for."""

    CASES = [
        ('if len(data) == page_size and not complete:', 'if False:', "full page read as whole"),
        ('if len(seats) > 1:', 'if False:', "relay counted for a seat"),
        ('if not l.lstrip().startswith(">")', 'if True', "quoted signature counted"),
        ('if quiet and seat in named:', 'if False:', "quiet seat not flagged"),
        ('if r is None:\n            print("SEAT=%s VERDICT=NOT_SEEN', 'if False:\n            print("SEAT=%s VERDICT=NOT_SEEN', "unseen seat not flagged"),
        ('if row["newest"] is None or t > row["newest"][0]:', 'if row["newest"] is None:', "oldest footprint kept"),
        ('if "chatgpt" in e or "gpt" in e:', 'if False:', "ChatGPT misclassed"),
        ('" looked_in=" + looked if quiet else ""', '""', "quiet line hides where it looked"),
        ('VERDICT=NOT_SEEN looked_in=%s | %s" % (seat, looked,', 'VERDICT=NOT_SEEN %s| %s" % ("",', "unseen line hides where it looked"),
        ('return "%s#%s" % m.groups() if m else path', 'return path', "channel taken from the file, not the comment"),
        ('if isinstance(r, dict)} or {p}', 'if isinstance(r, dict)}', "an empty file drops out of the read scope"),
    ]

    def arms_pass(self, mod):
        r = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0)
        suite = unittest.TestSuite()
        for name in [n for n in dir(Arms) if n.startswith("test_")]:
            t = Arms(name)
            t.setUp = lambda t=t: setattr(t, "m", mod)
            suite.addTest(t)
        return r.run(suite).wasSuccessful()

    def test_every_guard_is_caught(self):
        src = TOOL.read_text(encoding="utf-8")
        self.assertTrue(self.arms_pass(load()), "the unmutated tool must pass its arms first")
        for old, new, what in self.CASES:
            self.assertEqual(src.count(old), 1, "guard not found exactly once: %s" % what)
            mutated = src.replace(old, new)
            self.assertNotEqual(mutated, src)
            self.assertFalse(self.arms_pass(load(mutated)), "mutant survived: %s" % what)


if __name__ == "__main__":
    unittest.main()
