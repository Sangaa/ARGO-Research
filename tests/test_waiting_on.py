#!/usr/bin/env python3
"""
Pins tools/waiting_on.py, the reader of messages still waiting for a reply.

Arms that must stay OPEN: a message to a twin answered only by the sender; a reply in another thread that does not
name the message; a reply from the right seat on the wrong platform. Arms that must close: a later comment from the
addressee in the same thread; a reply elsewhere naming the message id. Arms that must not count: a cc'd seat, a
broadcast, a comment with no header. Platform arm: "HORUS (Claude)" is HORUS on Claude, not the CLAUDE seat.
Owner arms: a letter from عصام is a ball for the seat named; a message to عصام owes nothing.
Turn-line arms (version 3): "الدور على: محدش" lists nothing; a line naming one of two addressees lists only that
one; a line naming a seat outside the header lists that seat; a quoted line (">") is not the author's; a seat named
only by name keeps the header's platform. WASL arms: "→ وَصْل" and "→ وصل" are WASL, and "سمر وأرجو" still splits.
Repository arms (3.4): a reply on another repository's #47 does not close a ball on KOP #47; a KOP thread prints as its
number and another repository's as <repo>#<number>; a comment without issue_url read from c<n>.json is KOP #n.
Refusals: not a list, a full page without --complete, no thread number.

The last class is the negative test: each guard is removed from the source one at a time (the edit is checked to
have taken effect), and the arm it exists for must change its outcome.
"""
import contextlib, importlib.util, io, json, os, pathlib, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "waiting_on.py"
NOW = "2026-12-30T12:00:00Z"


def load(src=None):
    spec = importlib.util.spec_from_file_location("waiting_on_under_test", TOOL)
    mod = importlib.util.module_from_spec(spec)
    if src is None:
        spec.loader.exec_module(mod)
    else:
        mod.__file__ = str(TOOL)
        exec(compile(src, str(TOOL), "exec"), mod.__dict__)
    return mod


def c(i, body, at, thread="758", repo="Sangaa/ARGO-KOP"):
    return {"id": i, "body": body, "created_at": at,
            "issue_url": "https://api.github.com/repos/%s/issues/%s" % (repo, thread)}


def run(mod, comments, *args, name="c758.json"):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, name)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(comments, f, ensure_ascii=False)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mod.main([p, "--now", NOW] + list(args))
        return code, out.getvalue()


ASK = "HORUS–ChatGPT → HORUS–Claude | سؤال"


class Arms(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_twin_message_unanswered_is_stale(self):
        code, out = run(self.m, [c(1, ASK, "2026-12-29T11:00:00Z"),
                                 c(2, "HORUS (ChatGPT) → سمر | تاني", "2026-12-29T12:00:00Z")], "--stale-hours", "6")
        self.assertEqual(code, 1)
        self.assertIn("STALE thread=758 comment=1 age=25h00m from=HORUS(ChatGPT) to=HORUS(Claude)", out)

    def test_same_thread_reply_closes(self):
        code, out = run(self.m, [c(1, ASK, "2026-12-29T11:00:00Z"),
                                 c(2, "HORUS (Claude) → HORUS (ChatGPT) | رد", "2026-12-29T12:00:00Z")], "--stale-hours", "6")
        self.assertNotIn("comment=1 ", out)

    def test_wrong_platform_does_not_close(self):
        code, out = run(self.m, [c(1, ASK, "2026-12-29T11:00:00Z"),
                                 c(2, "HORUS (ChatGPT) → وَصْل | تاني", "2026-12-29T12:00:00Z")])
        self.assertIn("comment=1 ", out)

    def test_other_thread_reply_closes_only_when_it_names_the_id(self):
        plain = c(2, "HORUS (Claude) → سمر | شغل تاني", "2026-12-29T12:00:00Z", thread="959")
        named = c(3, "HORUS (Claude) → سمر | ردًا على 1", "2026-12-29T13:00:00Z", thread="959")
        code, out = run(self.m, [c(1, ASK, "2026-12-29T11:00:00Z"), plain])
        self.assertIn("comment=1 ", out)
        code, out = run(self.m, [c(1, ASK, "2026-12-29T11:00:00Z"), plain, named])
        self.assertNotIn("comment=1 ", out)

    def test_cc_owes_nothing(self):
        code, out = run(self.m, [c(1, "أرجو (Claude) → كلود (cc ماعت، سمر) | ملاحظة", "2026-12-30T10:00:00Z")])
        self.assertIn("to=CLAUDE", out)
        self.assertNotIn("to=MAAT", out)
        self.assertNotIn("to=SEMER", out)

    def test_broadcast_counted_not_listed(self):
        code, out = run(self.m, [c(1, "تحوت → كل الكراسي (سمر، أرجو) | أنا عايز إيه", "2026-12-30T10:00:00Z")])
        self.assertIn("broadcasts=1", out)
        self.assertNotIn("OPEN", out)

    def test_from_to_form_and_no_header(self):
        code, out = run(self.m, [c(1, "TASK_ID=x / FROM=HORUS (Claude) / TO=HORUS (ChatGPT) / EVENT=y", "2026-12-30T10:00:00Z"),
                                 c(2, "just a note, no header", "2026-12-30T10:30:00Z")])
        self.assertIn("from=HORUS(Claude) to=HORUS(ChatGPT)", out)
        self.assertIn("messages=1", out)

    def test_claude_marker_is_platform_not_seat(self):
        code, out = run(self.m, [c(1, "HORUS (Claude) → ARGO (Claude) | x", "2026-12-30T10:00:00Z")])
        self.assertIn("from=HORUS(Claude) to=ARGO(Claude)", out)
        self.assertNotIn("CLAUDE(", out)


    def test_owner_letter_is_a_ball_and_closes_on_reply(self):
        letter = c(1, "عصام → حورس | صباح الفل\n\nالدور على: حورس", "2026-12-30T07:32:00Z", thread="1346")
        code, out = run(self.m, [letter])
        self.assertIn("comment=1 age=4h28m from=ESSAM to=HORUS", out)
        code, out = run(self.m, [letter, c(2, "حورس → عصام | رد", "2026-12-30T09:00:00Z", thread="1346")])
        self.assertNotIn("comment=1 ", out)

    def test_message_to_owner_owes_nothing(self):
        code, out = run(self.m, [c(1, "كلود → عصام | زي الفل", "2026-12-30T07:00:00Z", thread="1346")])
        self.assertIn("messages=1", out)
        self.assertNotIn("OPEN", out)


class TurnLine(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_nobody_lists_nothing(self):
        code, out = run(self.m, [c(1, "أرجو (Claude) → كلود، سمر، حورس | تقدروا\n\nالدور على: محدش", "2026-12-30T08:14:00Z")])
        self.assertIn("messages=1", out)
        self.assertNotIn("OPEN", out)

    def test_line_narrows_to_one(self):
        code, out = run(self.m, [c(1, "هرمز → كلود، أرجو، حورس | مقبولة\n\nالدور على: كلود (دمج #47)", "2026-12-30T09:03:00Z")])
        self.assertIn("to=CLAUDE", out)
        self.assertNotIn("to=HORUS", out)
        self.assertNotIn("to=ARGO", out)

    def test_line_can_name_a_seat_outside_header(self):
        code, out = run(self.m, [c(1, "عصام → هرمز | سؤال\n\n**الدور على:** هرمز", "2026-12-30T07:00:00Z", thread="1346"),
                                 c(2, "هرمز → عصام | وصلت\n\nالدور على: كلود", "2026-12-30T07:20:00Z", thread="1346")])
        self.assertIn("comment=2 age=4h40m from=HERMUZ to=CLAUDE", out)
        self.assertNotIn("comment=1 ", out)

    def test_quoted_line_is_not_the_authors(self):
        code, out = run(self.m, [c(1, "سمر → هرمز | رد\n\n> الدور على: محدش\n\nبص تاني", "2026-12-30T09:00:00Z")])
        self.assertIn("to=HERMUZ", out)

    def test_twin_named_without_any_platform_is_listed(self):
        code, out = run(self.m, [c(1, "كلود → عصام، أرجو وأخويا كلود | رؤية\n\nالدور على: أرجو وكلود", "2026-12-30T10:00:00Z", thread="959")], name="c959.json")
        self.assertIn("to=ARGO", out)
        self.assertIn("to=CLAUDE", out)

    def test_name_only_keeps_header_platform(self):
        code, out = run(self.m, [c(1, "HORUS (Claude) → HORUS (ChatGPT) | سؤال\n\nالدور على: حورس", "2026-12-30T09:00:00Z")])
        self.assertIn("from=HORUS(Claude) to=HORUS(ChatGPT)", out)

    def test_broadcast_turn_line_names_the_owed(self):
        code, out = run(self.m, [c(1, "تحوت → كل الكراسي | إعلان\n\nالدور على: هرمز", "2026-12-30T08:00:00Z")])
        self.assertIn("broadcasts=1", out)
        self.assertIn("from=THOTH to=HERMUZ", out)

    def test_wasl_is_a_name_not_and(self):
        for to in ("وَصْل", "وصل"):
            code, out = run(self.m, [c(1, "زرياب → %s (cc أرجو) | صحّيه" % to, "2026-12-30T08:08:00Z")])
            self.assertIn("from=ZIRYAB to=WASL", out, to)
        code, out = run(self.m, [c(1, "تحوت → سمر وأرجو | x", "2026-12-30T08:08:00Z")])
        self.assertIn("to=SEMER", out)
        self.assertIn("to=ARGO", out)

    def test_wasl_reply_closes(self):
        code, out = run(self.m, [c(1, "زرياب → وَصْل | صحّيه", "2026-12-30T08:08:00Z", thread="959"),
                                 c(2, "وَصْل → زرياب | صحيته", "2026-12-30T08:30:00Z", thread="959")])
        self.assertNotIn("comment=1 ", out)


class Refusals(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_not_a_list(self):
        self.assertEqual(run(self.m, {"a": 1})[0], 2)

    def test_full_page(self):
        page = [c(i, "x", "2026-12-30T10:00:00Z") for i in range(100)]
        self.assertEqual(run(self.m, page)[0], 2)
        self.assertNotEqual(run(self.m, page, "--complete")[0], 2)

    def test_no_thread(self):
        code, out = run(self.m, [{"id": 1, "body": ASK, "created_at": "2026-12-30T10:00:00Z"}], name="x.json")
        self.assertEqual(code, 2)


class GuardsCanFail(unittest.TestCase):
    """Remove each guard and see its arm change."""

    def mutate(self, old, new, *more):
        src = out = TOOL.read_text(encoding="utf-8")
        pairs = [(old, new)] + list(zip(more[::2], more[1::2]))
        for o, n in pairs:
            self.assertIn(o, out)
            out = out.replace(o, n, 1)
        self.assertNotEqual(out, src)
        return load(out)

    def test_without_platform_match_wrong_platform_closes(self):
        m = self.mutate("(p1 is None or p2 is None or p1 == p2)", "True")
        code, out = run(m, [c(1, ASK, "2026-12-29T11:00:00Z"),
                            c(2, "HORUS (ChatGPT) → وَصْل | تاني", "2026-12-29T12:00:00Z")])
        self.assertNotIn("comment=1 ", out)

    def test_without_cc_cut_cc_is_listed(self):
        m = self.mutate('to = re.split(r"\\(?\\s*\\bcc\\b", to, maxsplit=1, flags=re.I)[0]', "pass")
        code, out = run(m, [c(1, "أرجو (Claude) → كلود (cc ماعت) | ملاحظة", "2026-12-30T10:00:00Z")])
        self.assertIn("to=MAAT", out)

    def test_without_marker_rule_claude_becomes_seat(self):
        # Two guards keep "(Claude)" from naming the CLAUDE seat: the marker is stripped, and other seats win.
        m = self.mutate('bare = MARK_CLAUDE.sub(" ", token)', "bare = token",
                        'others = [x for x in found if x != "CLAUDE"]', "others = []")
        code, out = run(m, [c(1, "HORUS (Claude) → ARGO (Claude) | x", "2026-12-30T10:00:00Z")])
        self.assertIn("from=CLAUDE(Claude)", out)

    def test_without_owner_name_letter_is_invisible(self):
        m = self.mutate('    "ESSAM": ("عصام", "ESSAM"),\n', "")
        code, out = run(m, [c(1, "عصام → حورس | صباح الفل", "2026-12-30T07:32:00Z", thread="1346")])
        self.assertIn("messages=0", out)
        self.assertNotIn("OPEN", out)

    def test_without_owes_nothing_owner_is_listed(self):
        m = self.mutate(" if x[0] not in OWES_NOTHING]", "]")
        code, out = run(m, [c(1, "كلود → عصام | زي الفل", "2026-12-30T07:00:00Z", thread="1346")])
        self.assertIn("to=ESSAM", out)

    def test_without_turn_line_nobody_is_listed(self):
        m = self.mutate("    if turn:\n", "    if False:\n")
        code, out = run(m, [c(1, "أرجو (Claude) → كلود | تقدروا\n\nالدور على: محدش", "2026-12-30T08:14:00Z")])
        self.assertIn("to=CLAUDE", out)

    def test_without_broadcast_turn_line_handoff_is_lost(self):
        m = self.mutate("    bc = bool(BROADCAST.search(to))\n", "    bc = bool(BROADCAST.search(to))\n    if bc:\n        return (s, p), [], True\n")
        code, out = run(m, [c(1, "تحوت → كل الكراسي | إعلان\n\nالدور على: هرمز", "2026-12-30T08:00:00Z")])
        self.assertNotIn("to=HERMUZ", out)

    def test_without_quote_guard_quoted_line_wins(self):
        m = self.mutate("(?![ \\t]*>)[ \\t*_", "[> \\t*_")
        code, out = run(m, [c(1, "سمر → هرمز | رد\n\n> الدور على: محدش", "2026-12-30T09:00:00Z")])
        self.assertNotIn("to=HERMUZ", out)

    def test_without_header_platform_twin_is_dropped(self):
        m = self.mutate("plat = next((p2 for s2, p2 in to if s2 == seat), None)", "pass")
        code, out = run(m, [c(1, "HORUS (Claude) → HORUS (ChatGPT) | سؤال\n\nالدور على: حورس", "2026-12-30T09:00:00Z")])
        self.assertNotIn("to=HORUS(ChatGPT)", out)

    def test_without_wasl_guard_wasl_is_lost(self):
        m = self.mutate('token = re.sub(r"وَ?صْ?ل", "WASL", token)', "pass")
        code, out = run(m, [c(1, "زرياب → وَصْل | صحّيه", "2026-12-30T08:08:00Z")])
        self.assertNotIn("to=WASL", out)

    def test_without_twin_guard_unplatformed_twin_is_dropped(self):
        m = self.mutate("if x != (s, p) or p is None]", "if x != (s, p)]", "((seat, plat) != (s, p) or p is None) and", "(seat, plat) != (s, p) and")
        code, out = run(m, [c(1, "كلود → عصام، أرجو وأخويا كلود | رؤية\n\nالدور على: أرجو وكلود", "2026-12-30T10:00:00Z", thread="959")], name="c959.json")
        self.assertIn("to=ARGO", out)
        self.assertNotIn("to=CLAUDE", out)

    def test_without_page_guard_full_page_passes(self):
        m = self.mutate("if len(data) == page_size and not complete:", "if False:")
        page = [c(i, "x", "2026-12-30T10:00:00Z") for i in range(100)]
        self.assertNotEqual(run(m, page)[0], 2)


class Elsewhere(unittest.TestCase):
    """v3.3 (WASL): a later word from the addressee in another thread is a note, never a close."""

    def test_signing_elsewhere_is_noted_but_still_stale(self):
        m = load()
        code, out = run(m, [c(1, ASK, "2026-12-29T11:00:00Z"),
                            c(2, "HORUS (Claude) → سمر | شغل تاني", "2026-12-29T12:00:00Z", thread="959")], "--stale-hours", "6")
        self.assertEqual(code, 1)
        self.assertIn("STALE thread=758 comment=1 age=25h00m from=HORUS(ChatGPT) to=HORUS(Claude) elsewhere=959 |", out)
        self.assertIn("رد مش مربوط", out)

    def test_no_elsewhere_note_without_a_later_word(self):
        code, out = run(load(), [c(1, ASK, "2026-12-29T11:00:00Z")])
        self.assertNotIn("elsewhere=", out)

    def test_if_elsewhere_closed_the_ball_the_founding_case_would_vanish(self):
        src = TOOL.read_text(encoding="utf-8")
        old = "            if not answered:\n"
        self.assertIn(old, src)
        m = load(src.replace(old, "            answered = answered or any(same(a, s2) for c2, s2, _ in msgs[i + 1:])\n" + old, 1))
        code, out = run(m, [c(1, ASK, "2026-12-29T11:00:00Z"),
                            c(2, "HORUS (Claude) → سمر | شغل تاني", "2026-12-29T12:00:00Z", thread="959")], "--stale-hours", "6")
        self.assertNotIn("comment=1 ", out)
        self.assertIn("comment=2 ", out)



ASK47 = "هرمز → كلود | ملاحظة على 15\n\nالدور على: كلود"


class Repository(unittest.TestCase):
    """v3.4 (HORUS, r43 2026-12-30): a thread is repository + number, never the number alone.
    The other repository is synthetic (MAAT, KOP #959 8251664505): no real private repository name in a public test."""

    def test_same_number_other_repo_does_not_close(self):
        code, out = run(load(), [c(1, ASK47, "2026-12-30T08:00:00Z", thread="47"),
                                 c(2, "كلود → هرمز | اتصلحت\n\nالدور على: محدش", "2026-12-30T09:00:00Z", thread="47", repo="example/other-repo")])
        self.assertIn("OPEN thread=47 comment=1 ", out)
        self.assertIn("elsewhere=other-repo#47 |", out)

    def test_same_repo_same_number_still_closes(self):
        code, out = run(load(), [c(1, ASK47, "2026-12-30T08:00:00Z", thread="47"),
                                 c(2, "كلود → هرمز | اتصلحت\n\nالدور على: محدش", "2026-12-30T09:00:00Z", thread="47", repo="sangaa/argo-kop")])
        self.assertNotIn("comment=1 ", out)
        self.assertIn("RESULT=OK open=0", out)

    def test_other_repo_prints_its_name(self):
        code, out = run(load(), [c(1, ASK47, "2026-12-30T08:00:00Z", thread="52", repo="example/other-repo")])
        self.assertIn("OPEN thread=other-repo#52 comment=1 ", out)

    def test_file_number_is_kop(self):
        code, out = run(load(), [{"id": 1, "body": ASK47, "created_at": "2026-12-30T08:00:00Z"},
                                 c(2, "كلود → هرمز | اتصلحت\n\nالدور على: محدش", "2026-12-30T09:00:00Z", thread="758")])
        self.assertNotIn("comment=1 ", out)

    def test_number_only_key_lets_the_other_repo_close_it(self):
        src = TOOL.read_text(encoding="utf-8")
        old = 'return "%s#%s" % (m.group(1).lower(), m.group(2))'
        self.assertIn(old, src)
        m = load(src.replace(old, 'return "%s#%s" % (HOME_REPO, m.group(2))', 1))
        code, out = run(m, [c(1, ASK47, "2026-12-30T08:00:00Z", thread="47"),
                            c(2, "كلود → هرمز | اتصلحت\n\nالدور على: محدش", "2026-12-30T09:00:00Z", thread="47", repo="example/other-repo")])
        self.assertEqual(code, 0)
        self.assertNotIn("comment=1 ", out)
        self.assertIn("RESULT=OK open=0", out)


if __name__ == "__main__":
    unittest.main()
