"""Checks of measure2.py on made-up rows, cases and readings. It never runs a query of the sample.
usage: python3 -I -B experience-r05-e9/relevance-measure-2/test_measure2.py --library <ARGO-Library clone holding LIB_SHA>
"""
import argparse, contextlib, io, json, subprocess, sys, tempfile, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure2 as X
M = X.M

ap = argparse.ArgumentParser(); ap.add_argument("--library", required=True)
library = ap.parse_args().library
bad = []
def check(name, got, want):
    print(("ok   " if got == want else "FAIL ") + name + ("" if got == want else "  got %r want %r" % (got, want)))
    if got != want:
        bad.append(name)
def refused(fn):
    try:
        fn()
    except SystemExit:
        return True
    return False

# what is a case
on_main = {"10", "11"}.__contains__
case = X.behind(["Kept. The fix is [open](a/b.md) in #9; more"], ["Kept. The fix is merged (#10); more"], on_main)
check("a line behind main is a case, links as text", (case["question"], case["main_had"]), ("The fix is open in #9;", ["10"]))
check("the PR was not on main yet: no case", X.behind(["Old text."], ["New text (#12)."], on_main), None)
check("the PR was already cited: no case", X.behind(["Old text #10."], ["New text #10."], on_main), None)
check("nothing removed: no case", X.behind(["Kept."], ["Kept. Added (#10)."], on_main), None)
check("merge subjects", [X.is_merged("10", s) for s in ("Merge pull request #10 from x", "title (#10)", "answers #10", "Merge pull request #100 from x")],
      [True, True, False, False])
check("another repository's numbers are not this one's", X.prs(["(Library #345 `f0ca3f73`, #351 `f197f809`); #12 and KOP #959, Research #13, #14; #351 is the lock"]), {"12", "13", "14"})
landed = "Merge pull request #10 from x\ntitle (#11)"
check("a number no merge carries, like the thread #130, is not named",
      X.named_prs({"question": "waits, see #130 and #11", "corrected_to": "merged in #10 (#130)"}, landed), ["10", "11"])
c = lambda commit, *had: {"commit": commit, "main_had": list(had)}
check("the same correction in one commit counts once", X.dedupe([c("a", "1"), c("a", "1"), c("a", "1", "2"), c("b", "1")]),
      [c("a", "1"), c("b", "1")])
check("two corrections in one commit are two", len(X.dedupe([c("a", "1"), c("a", "2")])), 2)
own = X.own_re({"folder": "made-up-lane", "named_prs": ["10"]})
check("cards about the case itself", [bool(own.search(s)) for s in ("see #10", "MADE-UP-LANE/x", "see #100", "made-up-lane-two")], [True, True, False, False])
check("a case with nothing named owns no card", bool(X.own_re({"folder": "", "named_prs": []}).search("anything #1")), False)

# the sample itself, read by cases() from a made-up repository (HERMUZ, #880 8069258786): a short sample is refused, not returned
def said(fn):
    try:
        return len(fn())
    except SystemExit as e:
        return str(e)
with tempfile.TemporaryDirectory() as tmp:
    full, cut = Path(tmp, "full"), Path(tmp, "cut")
    sh = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout.strip()
    sh("init", "-q", str(full))
    for i in range(4):          # the first commit makes the row; each of the other three corrects it, citing a PR its parent holds
        Path(full, "README.md").write_text("| lane | State %d. #%d |\n" % (i, 20 + i), "utf-8")
        sh("-C", str(full), "add", "README.md")
        sh("-C", str(full), "commit", "-q", "-m", "work (#%d)" % (21 + i))
    sh("clone", "-q", "--depth", "3", full.as_uri(), str(cut))
    kept = X.R.REPO, X.RESEARCH_SHA, X.QUESTIONS
    X.RESEARCH_SHA = sh("-C", str(full), "rev-parse", "HEAD")
    got = []
    for repo, n in ((full, 3), (full, 2), (full, 4), (cut, 1)):
        X.R.REPO, X.QUESTIONS = repo, n
        got.append(said(X.cases))
    X.R.REPO, X.RESEARCH_SHA, X.QUESTIONS = kept
check("the sample is exactly the planned number", got[:2], [3, 2])
check("fewer cases than planned are refused", got[2], "the sample is 3 questions, the plan says 4")
check("a shallow clone is refused even when it still holds enough cases", "shallow" in str(got[3]), True)

# the reader's name
names = {"s": "text by WASL", "e2": "text by WASL", "e3": "clean", "n1": "clean", "n2": "قالت وَصْل كده", "n3": "clean", "n4": "clean",
         "o1": "#77 by WASL", "o2": "#77", "x": "about e9"}
def fake(selected, order):
    return types.SimpleNamespace(ids={"s", "e2", "e3", "w"}, query=lambda q: (selected, order),
        texts={**{k: json.dumps({"title": v, "author": "A"}, ensure_ascii=False).encode() for k, v in names.items()},
               "w": json.dumps({"title": "clean", "author": "WASL (exec)"}).encode()})
CASE = {"question": "q", "folder": "", "named_prs": ["77"]}
p = X.picks(fake("s", ["x", "o1", "s", "w", "e2", "n1", "n2", "o2", "n3", "e3", "n4"]), CASE)
check("cards naming the reader are passed over and the next one is taken; the engine's own choice stays",
      (p["eligible"], p["other"], p["own_tool"], p["reader_named"], p["selected_is_own_tool"]), (["s", "e3"], ["n1", "n3"], ["o2"], 1, False))
check("the engine's choice must be the first eligible pick", refused(lambda: X.picks(fake("s", ["e3", "s"]), CASE)), True)

# scoring
def key_of(n, chosen=16):
    return [{"q": "Q%02d" % i, "engine_selected_e1": i <= chosen, "cards": {
        "Q%02d-%s" % (i, l): {"kind": k, "id": k} for l, k in zip("ABCDE", ("E1", "E2", "N1", "N2", "OWN"))}} for i in range(1, n + 1)]
def words(key, default="PARTIAL", **hits):
    return {l: "RELEVANT" if int(l[1:3]) <= hits.get(c["kind"], 0) else default for q in key for l, c in q["cards"].items()}
K = key_of(16, 8)
got = X.score(K, words(K, E1=5), set())
check("route A at five, and how far each route is", (got["routes"], got["nearness"]["A"], got["nearness"]["B"]),
      (["A_SAME_RULE"], {"short_by": 0, "questions_one_partial_away": 3}, {"short_by": 5, "questions_one_partial_away": 16}))
check("four is not five", X.score(K, words(K, E1=4), set())["routes"], ["D_NOT_THERE"])
check("nothing near when no word is PARTIAL", X.score(K, words(K, "NOT_RELEVANT"), set())["nearness"]["C"], {"short_by": 5, "questions_one_partial_away": 0})
spread = key_of(16, 8)
for i, q in enumerate(spread):
    for x in q["cards"].values():
        x["id"] = {"E1": "one" if i < 4 else "two", "N1": "n%d" % i}.get(x["kind"], x["kind"])
check("distinct cards are counted for each route alone", X.score(spread, words(spread, E1=9, N1=16, OWN=3), set())["distinct_cards_behind"], {"s": 2, "e": 2, "n": 16})
for q in spread[8:]:
    q["cards"][q["q"] + "-A"]["id"] = "three"
check("an E1 the engine did not choose is not behind s", X.score(spread, words(spread, E1=9), set())["distinct_cards_behind"], {"s": 2, "e": 3, "n": 0})
two = key_of(2, 1)
two[1]["cards"]["Q02-A"]["id"] = "seen-e1"; two[0]["cards"]["Q01-C"]["id"] = "seen-n1"
got = X.score(two, words(two, E1=2, N1=1), {"seen-e1", "seen-n1"})
check("cards of the first packet leave only the side count, with the most it could reach",
      (got["s_engine_choice_relevant"], got["e_eligible_relevant"], got["n_not_eligible_relevant"], got["without_first_packet_cards"]),
      (1, 2, 1, {"counts": {"s": 1, "e": 1, "n": 0}, "at_most": {"s": 1, "e": 2, "n": 2}}))
check("the seen cards come from the published first key", (len(X.first_packet_ids()) > 20, "E1" in X.first_packet_ids()), (True, False))

# the same count through the command itself: a check of score() alone cannot see what main hands it (HERMUZ, #880 8064055221)
seen_id = sorted(X.first_packet_ids())[0]
cli = [{"q": "Q01", "engine_selected_e1": True, "cards": {"Q01-A": {"kind": "E1", "id": seen_id}, "Q01-B": {"kind": "E2", "id": "new-e2"},
        "Q01-C": {"kind": "N1", "id": "new-n1"}, "Q01-D": {"kind": "N2", "id": seen_id}}}]
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as printed:
    Path(tmp, "key.json").write_text(json.dumps(cli), "utf-8")
    Path(tmp, "words.txt").write_text("Q01-A RELEVANT - r\nQ01-B RELEVANT - r\nQ01-C NOT_RELEVANT - r\nQ01-D RELEVANT - r\n", "utf-8")
    kept, sys.argv = sys.argv, ["measure2.py", "score", "--key", tmp + "/key.json", "--reading", tmp + "/words.txt"]
    X.main()
    sys.argv = kept
got = json.loads(printed.getvalue())
check("the score command leaves the first packet's cards out of the side count, and an unseen NOT_RELEVANT card still raises the most",
      (got["s_engine_choice_relevant"], got["e_eligible_relevant"], got["n_not_eligible_relevant"], got["without_first_packet_cards"]),
      (1, 1, 1, {"counts": {"s": 0, "e": 1, "n": 0}, "at_most": {"s": 0, "e": 1, "n": 1}}))
pick = lambda s, own, e, n: {"selected": s, "selected_is_own_tool": own, "eligible": e, "other": n}
check("the most each could reach, before any reading",
      X.ceilings([pick("old", False, ["old", "a"], ["old"]), pick("a", False, ["a"], ["old", "b"]), pick("b", True, ["old"], ["c"]), pick(None, False, [], [])],
                 {"old"}), (1, 2, 2))
real = X.FIRST_KEY_SHA256; X.FIRST_KEY_SHA256 = "0" * 64
check("another first key is refused", refused(X.first_packet_ids), True)
X.FIRST_KEY_SHA256 = real

# the build, on made-up cases only (set BEFORE any call: an arm that removes the acceptance check really builds)
mk = lambda q, pr: {"question": q, "main_had": [pr], "corrected_to": "done", "named_prs": [], "folder": "", "commit": "x", "file": "f", "row": "r"}
X.cases = lambda: [mk("a test that passes although the guard it names was removed", "1"), mk("the clone is shallow and the comparison base is missing", "2")]
argv = sys.argv
def run(*extra):
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        sys.argv = ["measure2.py", "build", "--library", library, "--out", tmp + "/o", *extra]
        X.main()
        return Path(tmp, "o/packet.md").read_text("utf-8"), json.loads(Path(tmp, "o/key.json").read_text("utf-8"))
check("build waits for an acceptance link", refused(run), True)
packet, key = run("--accepted", "https://github.com/Sangaa/test")
sys.argv = argv
ids = [c["id"] for q in key for c in q["cards"].values()]
check("the packet names no card id", [i for i in ids if i in packet], [])
check("every keyed card is in the packet once", all(packet.count("<summary>%s</summary>" % l) == 1 for q in key for l in q["cards"]) and len(ids) > 4, True)
check("the packet carries no review word", M.MASK_RE.findall(packet), [])
check("the packet does not say what the engine chose", [w for w in ("engine", "eligible", "rank") if w in packet.split("## Q01")[0].lower()], [])
check("the packet carries the scale of PLAN.md, word for word",
      [all(line in text for line in X.SCALE) for text in (packet, (X.HERE / "PLAN.md").read_text("utf-8"))], [True, True])
print("RESULT=" + ("FAIL" if bad else "PASS"))
sys.exit(bool(bad))
