"""Checks of measure3.py on made-up findings, causes, cards and readings. It never runs a cause or a finding of the sample.
usage: python3 -I -B experience-r05-e9/relevance-measure-3/test_measure3.py
"""
import contextlib, io, json, subprocess, sys, tempfile, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure3 as X
M = X.M

bad = []
def check(name, got, want):
    print(("ok   " if got == want else "FAIL ") + name + ("" if got == want else "  got %r want %r" % (got, want)))
    if got != want:
        bad.append(name)
def refused(fn):
    """What the refusal says, or False if nothing was refused. Any other error is not a refusal and stops the test."""
    try:
        fn()
    except SystemExit as e:
        return str(e)
    return False

# the sample
BODY = "**<sub>![P2 Badge](https://x/y)</sub>  Title %d**\n\nText.\n\nUseful? React\n\n<!-- codex-code-review-finding:v1 -->"
check("a finding loses its badge and footer", X.finding(BODY % 1), ("Title 1", "Text."))
check("another comment is not a finding", X.finding("**Title**\n\nText."), None)
def pair(i, pr, path="tools/a.py", when="2026-12-20T00:00:%02dZ", answer="Fixed in #900, see #130", who="chatgpt-codex-connector[bot]"):
    url = "https://api/pulls/%d" % pr
    out = [{"id": i, "created_at": when % (i % 60) if "%" in when else when, "pull_request_url": url, "body": BODY % i, "path": path, "user": {"login": who}}]
    return out + ([{"id": 5000 + i, "in_reply_to_id": i, "created_at": "2026-12-21T00:00:00Z", "pull_request_url": url, "body": answer,
                    "path": path, "user": {"login": "Sangaa"}}] if answer else [])
base = [c for i in range(1, 17) for c in pair(i, 100 + i)]
prs = {str(n): {"merged": True, "ref": "claude/x"} for n in list(range(101, 126)) + [900]}
ids = lambda extra, **more: [c["comment"] for c in X.choose(base + extra, {**prs, **more})]
check("newest first", ids([]), list(range(16, 0, -1)))
check("own PRs: its own and the merged ones the answer names", X.choose(base, prs)[0]["own_prs"], ["116", "900"])
want = list(range(16, 0, -1))
check("one a PR: the newest finding stands, the older one goes", refused(lambda: X.choose(base + pair(30, 115, when="2026-12-20T00:00:30Z"), prs)) or
      ids(pair(30, 115, when="2026-12-20T00:00:30Z")), [30, 16] + list(range(14, 0, -1)))
for name, extra, more in (
        ("no answer in the thread", pair(20, 120, answer=None), {}),
        ("an answer by the reviewer itself", pair(20, 120, answer=None) + [{**pair(20, 120)[1], "user": {"login": "chatgpt-codex-connector[bot]"}}], {}),
        ("a document, not a script", pair(20, 120, path="a.md"), {}),
        ("work on this engine", pair(20, 120, path="log/e9_probe.py"), {}),
        ("a seat's own comment", pair(20, 120, who="Sangaa"), {}),
        ("after the window", pair(20, 120, when="2026-12-26T00:00:00Z"), {}),
        ("a PR main did not merge", pair(20, 120), {"120": {"merged": False, "ref": "claude/x"}}),
        ("a PR of the seat that writes the causes", pair(20, 120), {"120": {"merged": True, "ref": "thoth/x"}}),
        ("a PR of the reader", pair(20, 120), {"120": {"merged": True, "ref": "wasl/x"}})):
    check("left out: " + name, ids(extra, **more), want)
check("taken: one more case that passes", ids(pair(20, 120)), [20] + want[:15])
check("a short sample is refused", refused(lambda: X.choose(base[2:], prs)), "the rule finds 15 cases, the plan needs 16")
check("a finding from before the window does not fill the sample", refused(lambda: X.choose(base[2:] + pair(20, 120, when="2026-12-17T23:59:59Z"), prs)),
      "the rule finds 15 cases, the plan needs 16")
check("the frozen cases load", len(X.load_cases()), 16)
with tempfile.TemporaryDirectory() as tmp:
    here, X.HERE = X.HERE, Path(tmp)
    (X.HERE / "cases.json").write_bytes((here / "cases.json").read_bytes() + b" ")
    check("changed cases are refused", refused(X.load_cases), "cases.json is not the frozen one")
    X.HERE = here

# the causes
GOOD = "a check passes because the thing it was meant to catch never ran"
causes = lambda **o: "\n".join("C%02d %s" % (i, o.get("c%d" % i, GOOD)) for i in range(1, 17) if o.get("c%d" % i, GOOD))
check("sixteen causes", sorted(X.parse_causes(causes())), list(range(1, 17)))
for name, text in (("fifteen causes", causes(c4="")), ("two causes for one case", causes() + "\nC03 " + GOOD), ("seven words", causes(c2="one two three four five six seven")),
                   ("thirty-one words", causes(c2=" ".join(["word"] * 31))), ("a file name", causes(c2=GOOD + " in runner.py")), ("a tool name", causes(c2=GOOD + " in guard_part_arms")),
                   ("a PR number", causes(c2=GOOD + " 845")), ("Arabic", causes(c2=GOOD + " هنا"))):
    check("refused: " + name, bool(refused(lambda: X.parse_causes(text))), True)

# the picks, on made-up cards and a made-up ranking
card = lambda author="CLAUDE", problem="x", **k: json.dumps({"title": "t", "mechanisms": [], "problem": problem, "failure": "", "correction": "", "transfer": "", "author": author, **k}).encode()
CASE = {"path": "tools/some_tool.py", "own_prs": ["116", "900"], "finding": "f", "title": "T", "comment": 1}
def engine(selected, order, eligible, **cards):
    return types.SimpleNamespace(texts={c: cards.get(c, card()) for c in order}, ids=set(eligible), query=lambda q: (selected, list(order)))
got = lambda *a, **k: X.picks(engine(*a, **k), CASE, "q")
p = got("b", "abcdef", "bdf")
check("two and two, in rank order", (p["eligible"], p["other"], p["counts"]), (["b", "d"], ["a", "c"], True))
for name, c in (("names its file", card(problem="see some_tool")), ("names its PR", card(source="#116")), ("names the repair's PR", card(source="#900")),
                ("by the writer of the causes", card(author="THOTH (exec)")), ("by the reader", card(author="WASL")), ("shows the reader's name", card(problem="WASL said"))):
    p = {"eligible": None, "counts": refused(lambda: got("b", "abcdef", "bdf", b=c))}
    p = p if p["counts"] else got("b", "abcdef", "bdf", b=c)
    check("passed over, and the choice does not count: " + name, (p["eligible"], p["counts"]), (["d", "f"], False))
check("a longer PR number is another PR", got("b", "abcdef", "bdf", b=card(source="#1160"))["counts"], True)
check("the check cards are about the case", got("a", "abc", "a", a=card(source="#116"), c=card(author="WASL", source="#116"))["own_tool"], ["a"])
check("a choice that is not the first eligible stops", refused(lambda: got("d", "abcdef", "bdf")), "the engine's selection is not the first eligible pick")

# the gate
g = lambda n, sel=16: [{"selected": "c%d" % (i % 3) if i < sel else None, "counts": i < n, "eligible": ["a"] * 2, "other": ["b"] * 2} for i in range(16)]
check("five may go on, four may not", (X.gate(g(5))[0], X.gate(g(4))[0]), (True, False))
check("the gate says the most s can be, not how often a card was chosen", X.gate(g(6, 9))[1][1:3],
      ["the engine chose a card in 9 | of these, passed over by the plan: 3", "the most s can be: 6 (a route A needs 5) | distinct cards behind it: 3"])

# the packet
E = engine("b", "abcd", "bd", a=card(problem="VERDICT=CONFIRMED_BOUNDED"))
text, key = X.packet(E, [CASE], {1: "THE-CAUSE"}, [X.picks(E, CASE, "q")])
check("the packet shows the finding and the scale, not the cause, a kind or an id", ("```\nf\n```" in text, all(s in text for s in X.SCALE), "THE-CAUSE" in text, '"kind"' in text, "CONFIRMED" in text),
      (True, True, False, False, False))
check("the packet explains both marks", [m in text for m in X.MARKS], [True, True])
check("the packet closes the finding's PR and thread to the reader", "do not open the finding's PR or its thread" in text, True)
check("the packet says that words in a reason are not a mark", "words in a reason, in any language, are not a mark" in text, True)
check("the scale asks about the repair the finding calls for, not one the packet does not show", ("the repair it calls for" in X.SCALE[0], "and its repair are" in X.SCALE[0]), (True, False))
check("the key holds every card", sorted(c["kind"] for c in key[0]["cards"].values()), ["E1", "E2", "N1", "N2"])
check("the plan carries the same scale", all(s in (X.HERE / "PLAN.md").read_text("utf-8") for s in X.SCALE), True)

# the score
key = [{"engine_selected_e1": i <= 6, "cards": {"Q%02d-A" % i: {"kind": "E1", "id": "e%d" % (i % 2)}, "Q%02d-B" % i: {"kind": "N1", "id": "n"}}} for i in range(1, 17)]
read = lambda yes, mark=(): "\n".join("Q%02d-%s %s%s" % (i, l, "SAME_INCIDENT " if (i, l) in mark else "", "RELEVANT" if (i, l) in yes else "PARTIAL") for i in range(1, 17) for l in "AB")
sc = lambda *a, seen=(): X.score(key, *X.parse_reading(read(*a)), set(seen))
five = [(i, "A") for i in range(1, 6)]
r = sc(five + [(9, "A")])
check("s, e and the route", (r["s_engine_choice_relevant"], r["e_eligible_relevant"], r["routes"], r["distinct_cards_behind"]), (5, 6, ["A_SAME_RULE"], {"s": 2, "e": 2, "n": 0}))
r = sc(five, [(3, "A")])
check("a card about this very finding does not count", (r["s_engine_choice_relevant"], r["same_incident"], r["routes"]), (4, 1, ["D_NOT_THERE"]))
r = sc(five, seen=["e1"])
check("without the earlier packets: a line beside, not the route", (r["without_earlier_packets"], r["routes"]), ({"s": 2, "e": 2, "n": 0}, ["A_SAME_RULE"]))
ONE = read([]).split("\n", 1)[1] + "\n"
for name, line in (("after the word", "Q01-A RELEVANT SAME_INCIDENT"), ("after the word, in brackets", "Q01-A RELEVANT (SAME_INCIDENT)"), ("in the reason, in small letters", "Q01-A RELEVANT: the same incident"),
                   ("with a hyphen", "Q01-A SAME-INCIDENT RELEVANT"), ("on the next line", "Q01-A RELEVANT\nSAME_INCIDENT"), ("before the label", "SAME_INCIDENT Q01-A RELEVANT")):
    check("a mark in another place is refused: " + name, refused(lambda: X.parse_reading(ONE + line)), "SAME_INCIDENT stands somewhere else than between a label and its word")
check("the other mark in another place is refused", refused(lambda: X.parse_reading(ONE + "Q01-A RELEVANT, I knew the card")) or refused(lambda: X.parse_reading(ONE + "Q01-A RELEVANT KNEW_CARD")),
      "KNEW_CARD stands somewhere else than between a label and its word")
check("both marks in their place, in either order", [(X.parse_reading(ONE + t)[0]["Q01-A"], {m: sorted(l) for m, l in X.read_marks(ONE + t)[1].items()}) for t in
      ("Q01-A SAME_INCIDENT KNEW_CARD RELEVANT", "- **Q01-A** KNEW_CARD, SAME_INCIDENT: RELEVANT")], [("RELEVANT", {"SAME_INCIDENT": ["Q01-A"], "KNEW_CARD": ["Q01-A"]})] * 2)
r = X.score(key, *X.parse_reading(read(five)), set(), {"Q01-A", "Q02-A", "Q03-B"})
check("without the known cards: a line beside, not the route", (r["knew_card"], r["without_known_cards"], r["without_earlier_packets"]["s"], r["routes"]), (3, {"s": 3, "e": 3, "n": 0}, 5, ["A_SAME_RULE"]))
check("a missing word is refused", bool(refused(lambda: X.score(key, *X.parse_reading(read([]).split("\n", 1)[1]), set()))), True)
check("both earlier keys are read", len(X.seen_before()) > max(len({c["id"] for q in json.loads((X.HERE.parent / d / "packet/key.json").read_text("utf-8")) for c in q["cards"].values()}) for d in X.EARLIER_KEYS), True)

# the command itself: the gate and the build, on a made-up engine
def run(mode, n, *more):
    old = M.Engine, X.picks, X.load_cases
    M.Engine, X.load_cases = (lambda *_: E), (lambda: [CASE] * 16)
    calls = iter(range(16))
    X.picks = lambda *_: {"selected": "b", "counts": next(calls) < n, "eligible": ["b", "d"], "other": ["a", "c"], "own_tool": []}
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "causes.txt").write_text(causes(), encoding="utf-8")
        sys.argv = ["x", mode, "--library", tmp, "--causes", tmp + "/causes.txt", "--out", tmp + "/out", *more]
        try:
            with contextlib.redirect_stdout(out):
                X.main()
            said = out.getvalue().strip().splitlines()[-1]
        except SystemExit as e:
            said = "refused: " + str(e)
        built = (Path(tmp) / "out/packet.md").exists()
    M.Engine, X.picks, X.load_cases = old
    return said.split(":")[0] if mode == "gate" else said[:40], built
link = ("--accepted", "https://github.com/Sangaa/x")
check("gate at 5 and at 4", (run("gate", 5)[0], run("gate", 4)[0]), ("GO", "STOP__A_UNREACHABLE"))
check("build after a STOP", run("build", 4, *link), ("refused: the gate says STOP: no packet", False))
check("build without an acceptance", run("build", 5), ("refused: build waits for HERMUZ's accept", False))
check("build after a GO", run("build", 5, *link)[1], True)
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "key.json").write_text(json.dumps(key)); (Path(tmp) / "words.txt").write_text(read(five).replace("Q01-A ", "Q01-A KNEW_CARD "))
    sys.argv, out = ["x", "score", "--key", tmp + "/key.json", "--reading", tmp + "/words.txt"], io.StringIO()
    with contextlib.redirect_stdout(out):
        X.main()
r = json.loads(out.getvalue())
check("the score command reads the known cards from the words", (r["s_engine_choice_relevant"], r["knew_card"], r["without_known_cards"]["s"]), (5, 1, 4))

print("\n%s" % ("FAIL %d: %s" % (len(bad), bad) if bad else "PASS"))
sys.exit(1 if bad else 0)
