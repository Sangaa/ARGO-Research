"""Checks of measure.py on made-up rows and readings. It never runs a query of the sample.
usage: python3 -I -B experience-r05-e9/relevance-measure/test_measure.py --library <ARGO-Library clone holding LIB_SHA>
"""
import argparse, contextlib, io, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure as M

bad = []
def check(name, got, want):
    ok = got == want
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  got %r want %r" % (got, want)))
    if not ok:
        bad.append(name)
def refused(fn):
    try:
        fn()
    except SystemExit:
        return True
    return False

HEAD = "x\n## 1. t\n| a | b | c | d | e | f |\n|---|---|---|---|---|---|\n"
row = lambda tool, verdict, gap: "| %s | O | T | %s | %s | r |\n" % (tool, verdict, gap)
table = (HEAD + row("`kept_tool`", "IMPROVE", "gap one") + row("↳ follow up", "WORKS", "gap") + row("`session_decision`", "IMPROVE", "gap")
         + row("`works_tool`", "WORKS", "—") + row("`untested`", "لم يُختبر", "gap") + row("`kept_two`", "IMPROVE", "gap two")
         + "## 2. u\n| `other_section` | O | T | IMPROVE | gap | r |\n")
check("sample rule", M.sample(table), [("`kept_tool`", "gap one"), ("`kept_two`", "gap two")])

card = json.dumps({"id": "the-id", "title": "t", "problem": "p VERDICT=CONFIRMED_BOUNDED q", "failure": "was SOURCE_ONLY", "author": "SEATNAME",
                   "status": "VERIFIED_BOUNDED", "verifier": "VERDICT=X", "limits": "AUTHOR-VERIFIED ONLY"})
text = M.shown(card)
check("review fields are not shown", [w for w in ("the-id", "SEATNAME", "VERDICT", "BOUNDED", "SOURCE_ONLY", "limits", "verifier") if w in text], [])
check("own tool pattern", (bool(M.own_re("`tools/kept_tool.py`").search("uses KEPT_TOOL here")), bool(M.own_re("`kept_tool`").search("another"))), (True, False))

def key_of(n, engine_first=True):
    return [{"q": "Q%02d" % i, "engine_selected_e1": engine_first, "cards": {
        "Q%02d-%s" % (i, l): {"kind": k, "id": k} for l, k in zip("ABCDE", ("E1", "E2", "N1", "N2", "OWN"))}} for i in range(1, n + 1)]
def words(key, **hits):
    return {l: "RELEVANT" if int(l[1:3]) <= hits.get(c["kind"], 0) else "PARTIAL" for q in key for l, c in q["cards"].items()}
K = key_of(16)
for name, key, hits, want in (
        ("five engine choices", K, {"E1": 5}, ["A_SAME_RULE"]),
        ("four engine choices", K, {"E1": 4}, ["D_NOT_THERE"]),
        ("engine chose nothing, eligible relevant", key_of(16, False), {"E1": 5}, ["C_WINDOW"]),
        ("second eligible only", K, {"E2": 5}, ["C_WINDOW"]),
        ("not-eligible only", K, {"N2": 5}, ["B_ELIGIBILITY"]),
        ("both", K, {"E2": 5, "N1": 6}, ["B_ELIGIBILITY", "C_WINDOW"]),
        ("own-tool cards count for nothing", K, {"OWN": 16}, ["D_NOT_THERE"])):
    check("route: " + name, M.scoring(key, words(key, **hits))["routes"], want)
one_short = words(K); one_short.pop("Q03-B")
check("a missing word is refused", refused(lambda: M.scoring(K, one_short)), True)
check("an unknown word is refused", refused(lambda: M.scoring(K, dict(words(K), **{"Q03-B": "MAYBE"}))), True)
check("two words for one card are refused", refused(lambda: M.parse_words("Q01-A PARTIAL\nQ01-A RELEVANT\n")), True)
check("the reader's lines are read", M.parse_words("- `Q01-A` NOT_RELEVANT: why\n| Q02-B | RELEVANT | y |\n"), {"Q01-A": "NOT_RELEVANT", "Q02-B": "RELEVANT"})

ap = argparse.ArgumentParser(); ap.add_argument("--library", required=True)
library = ap.parse_args().library
argv = sys.argv
# Made-up questions BEFORE any build: with the acceptance check removed (an arm does that) this call really builds.
M.sample = lambda _: [("`made_up_tool`", "a test that passes although the guard it names was removed"),
                      ("`made_up_two`", "the clone is shallow and the comparison base is missing")]
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["measure.py", "build", "--library", library, "--out", tmp + "/o"]
    waits = refused(M.main)
check("build waits for an acceptance link", waits, True)
with tempfile.TemporaryDirectory() as tmp:
    sys.argv = ["measure.py", "build", "--library", library, "--out", tmp + "/o", "--accepted", "https://github.com/Sangaa/test"]
    with contextlib.redirect_stdout(io.StringIO()):
        M.main()
    packet, key = Path(tmp, "o/packet.md").read_text("utf-8"), json.loads(Path(tmp, "o/key.json").read_text("utf-8"))
sys.argv = argv
ids = [c["id"] for q in key for c in q["cards"].values()]
check("the packet names no card id", [i for i in ids if i in packet], [])
check("every keyed card is in the packet once", all(packet.count("<summary>%s</summary>" % l) == 1 for q in key for l in q["cards"]) and len(ids) > 4, True)
check("the packet carries no review word", M.MASK_RE.findall(packet), [])
print("RESULT=" + ("FAIL" if bad else "PASS"))
sys.exit(bool(bad))
