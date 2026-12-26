"""If the question is written as a cause, does the engine choose a relevant card? Cases, gate, packet and score (ARGO).

See PLAN.md. The third and last measure of this shape (SEMER, Research #130 8079597177). The engine, the locked Library,
the masking, the scale's three words and the routes are those of ../relevance-measure/measure.py, pinned by blob.
  select    writes cases.json from saved API pages of inline review comments and of pull requests (PLAN.md). Run once, before the freeze.
  show      prints the 16 findings for the seat that writes the causes (cases.md). No card is touched.
  proxy     counts only: the gate's numbers with the FINDING'S OWN WORDS as the question. A comparison line, never the gate.
  gate      counts only: how many of the 16 causes make the engine choose a card. Under 5 prints STOP and nobody reads anything.
  build     writes packet.md and key.json (withheld). Refuses without --accepted, and refuses when the gate says STOP.
  score     reads the reader's words and key.json; prints the counts and the route.
No mode prints a card id or a query result before the reading.
usage: python3 -I -B experience-r05-e9/relevance-measure-3/measure3.py select|show|proxy|gate|build|score [--library <ARGO-Library clone>] ...
"""
import argparse, hashlib, json, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "relevance-measure"))
import measure as M
R = M.R

MEASURE_BLOB = "456efaa3"                       # the frozen first measure; a different file is refused
SINCE, UNTIL = "2026-12-18T00:00:00Z", "2026-12-26T00:00:00Z"
QUESTIONS = 16
CASES_SHA256 = "4790bb5c21d97b505c753808a638efa9a9ad39c76b67a32b98519c3c35b415bb"
WRITER, READER = "THOTH", "WASL"                # who writes the causes, who reads; cards by either are passed over
ENGINE_RE = re.compile(r"r05|e9|eligibility|runner", re.I)       # paths of work on this engine itself
MARKS = {"SAME_INCIDENT": r"same[\W_]*incident", "KNEW_CARD": r"knew[\W_]*card"}     # a mark, and how a hand may write it elsewhere
EARLIER_KEYS = ("relevance-measure", "relevance-measure-2")
READER_RE = re.compile(r"\bWASL\b|وَ?صْ?ل(?=\W)")
SCALE = (
    "- `RELEVANT`: the card names a mechanism that this finding and the repair it calls for are consistent with, by which the fault arises or "
    "its repair goes wrong again, so that it changes how the fixer checks or writes the repair, beyond what the finding already says. Being about the "
    "same tool or subject is not enough.",
    "- `PARTIAL`: it touches such a mechanism without naming it, or it is about the finding's subject and would change a word of the repair.",
    "- `NOT_RELEVANT`: neither.")


def finding(body):
    """(title, text) of one inline finding, without its badge and its footer; None if the comment is not a finding."""
    first, _, rest = body.partition("\n")
    title = re.sub(r"<[^>]+>|!\[[^\]]*\]\([^)]*\)|\*\*", "", first).strip()
    if "codex-code-review-finding" not in body or not title:
        return None
    return title, re.split(r"\n\s*(?:Useful\? React|<!--)", rest)[0].strip()


def choose(comments, prs):
    """The sample, by rule: newest first, one a PR. A case: an inline finding of the outside reviewer on a script, on a PR main merged,
    which a seat answered in the finding's own thread. `prs`: {number: {"merged", "ref"}}."""
    replies = {}
    for c in comments:
        if c.get("in_reply_to_id") and not c["user"]["login"].startswith("chatgpt-codex"):
            replies.setdefault(c["in_reply_to_id"], []).append(c["body"])
    out, used = [], set()
    for c in sorted(comments, key=lambda c: (c["created_at"], c["id"]), reverse=True):
        pr = c["pull_request_url"].rsplit("/", 1)[-1]
        got = finding(c["body"])
        if (not got or not c["user"]["login"].startswith("chatgpt-codex") or not SINCE <= c["created_at"] < UNTIL
                or not c["path"].endswith((".py", ".sh")) or ENGINE_RE.search(c["path"]) or pr in used or c["id"] not in replies
                or not prs.get(pr, {}).get("merged") or prs[pr]["ref"].split("/")[0].upper() in (WRITER, READER)):
            continue
        used.add(pr)
        named = {n for r in replies[c["id"]] for n in re.findall(r"#(\d{2,4})\b", r) if prs.get(n, {}).get("merged")}
        out.append({"comment": c["id"], "created_at": c["created_at"], "pr": pr, "own_prs": sorted(named | {pr}, key=int),
                    "path": c["path"], "title": got[0], "finding": got[1]})
    if len(out) < QUESTIONS:
        raise SystemExit("the rule finds %d cases, the plan needs %d" % (len(out), QUESTIONS))
    return out[:QUESTIONS]


def load_cases():
    raw = (HERE / "cases.json").read_bytes()
    if R.sha(raw) != CASES_SHA256:
        raise SystemExit("cases.json is not the frozen one")
    return json.loads(raw)


def parse_causes(text):
    """{number: cause}. One line a case, `C01 <sentence>`: 8 to 30 English words, no name of a file, tool, PR or card."""
    out = {}
    for num, cause in re.findall(r"^C(\d\d)[ \t]+(.+?)[ \t]*$", text, re.M):
        bad = [w for w, rx in (("not 8 to 30 words", None), ("a name or number", r"[`#_/]|\.py\b|\.sh\b|\d{3,}"), ("not English", r"[^\x00-\x7f]"))
               if (rx is None and not 8 <= len(cause.split()) <= 30) or (rx and re.search(rx, cause))]
        if bad or int(num) in out:
            raise SystemExit("C%s: %s" % (num, ", ".join(bad) or "two causes"))
        out[int(num)] = cause
    if sorted(out) != list(range(1, QUESTIONS + 1)):
        raise SystemExit("%d causes, %d are needed" % (len(out), QUESTIONS))
    return out


def own_re(case):
    """Cards about the case itself: they name its file, its PR, or a merged PR named in the seat's answer (usually the repair)."""
    return re.compile("|".join([re.escape(Path(case["path"]).stem)] + [r"#%s\b" % n for n in case["own_prs"]]), re.I)


def picks(engine, case, question):
    """The first two eligible and first two not-eligible cards. The engine's choice counts only if it is not passed over."""
    selected, strong = engine.query(question)
    text = {c: engine.texts[c].decode("utf-8") for c in strong}
    own = own_re(case)
    owned = [c for c in strong if own.search(text[c])]
    author = lambda c: str(json.loads(text[c]).get("author"))
    passed = {c for c in strong if c in owned or R.SELFREF_RE.search(text[c].lower()) or re.search(r"\b(%s|%s)\b" % (WRITER, READER), author(c))
              or READER_RE.search(M.shown(engine.texts[c]))}
    usable = [c for c in strong if c not in passed]
    elig = [c for c in usable if c in engine.ids][:2]
    counts = bool(selected) and selected not in passed
    if counts and selected != elig[0]:
        raise SystemExit("the engine's selection is not the first eligible pick")
    return {"selected": selected, "counts": counts, "eligible": elig, "other": [c for c in usable if c not in engine.ids][:2],
            "own_tool": [c for c in owned if not re.search(r"\b%s\b" % READER, author(c)) and not READER_RE.search(M.shown(engine.texts[c]))]}


def gate(got):
    """Counts only. The most s can be is the number of questions where the engine's own choice counts."""
    most = sum(p["counts"] for p in got)
    return most >= M.NEED, [
        "library %s | questions %d" % (R.LIB_SHA[:8], len(got)),
        "the engine chose a card in %d | of these, passed over by the plan: %d" % (sum(bool(p["selected"]) for p in got), sum(bool(p["selected"]) and not p["counts"] for p in got)),
        "the most s can be: %d (a route A needs %d) | distinct cards behind it: %d" % (most, M.NEED, len({p["selected"] for p in got if p["counts"]})),
        "questions with 2 eligible / 2 not-eligible picks: %d / %d" % tuple(sum(len(p[k]) == 2 for p in got) for k in ("eligible", "other"))]


def packet(engine, sample, causes, got):
    key, controls = [], 0
    parts = ["# Packet for the relevance reader (%s), third measure" % READER, "",
             "Each question is a review finding, word for word, written before its repair. One word for every card, with the meanings below. One "
             "line for each, like `Q01-A PARTIAL`, plus a short reason. If a card tells the story of this very finding, write `SAME_INCIDENT` before "
             "the word, like `Q01-A SAME_INCIDENT RELEVANT`. If you knew a card before this packet, write `KNEW_CARD` in the same place and still "
             "give your word. Use the two marks nowhere else in your comment: anywhere else they are refused. A mark counts only in these English letters and in that place; "
             "words in a reason, in any language, are not a mark. Please do not open the finding's PR or its thread, `key.json`, `PLAN.md` or `causes.txt`, run "
             "`measure3.py` or look a card up before all the words are posted.", "", *SCALE, ""]
    for i, (case, p) in enumerate(zip(sample, got), 1):
        cards = [("E%d" % j, c) for j, c in enumerate(p["eligible"], 1)] + [("N%d" % j, c) for j, c in enumerate(p["other"], 1)]
        if p["own_tool"] and controls < M.MAX_CONTROLS:
            cards.append(("OWN", p["own_tool"][0])); controls += 1
        cards.sort(key=lambda kc: hashlib.sha256((case["finding"] + "\n" + kc[1]).encode("utf-8")).hexdigest())
        entry = {"q": "Q%02d" % i, "comment": case["comment"], "cause": causes[i], "engine_selected": p["selected"],
                 "engine_selected_e1": p["counts"], "cards": {}}
        parts += ["## Q%02d" % i, "", "**%s**" % case["title"], "", "```", case["finding"], "```", ""]
        for letter, (kind, cid) in zip("ABCDE", cards):
            label = "Q%02d-%s" % (i, letter)
            entry["cards"][label] = {"kind": kind, "id": cid}
            parts += ["<details><summary>%s</summary>" % label, "", "```json", M.shown(engine.texts[cid]), "```", "", "</details>", ""]
        key.append(entry)
    return "\n".join(parts), key


def read_marks(text):
    """(the text without its marks, {mark: labels}). A mark stands between the label and the word. Anywhere else, in any spelling, the whole
    reading is refused: a mark that is lost would let a card count (HERMUZ, Research #891 8082955452)."""
    found = {m: set() for m in MARKS}
    def take(m):
        for mark in re.findall("|".join(MARKS), m[3]):
            found[mark].add(m[2])
        return m[1]
    rest = re.sub(r"^(\W*(Q\d\d-[A-Z])\W+)((?:(?:%s)\b\W+)+)" % "|".join(MARKS), take, text, flags=re.M)
    for mark, loose in MARKS.items():
        if re.search(loose, rest, re.I):
            raise SystemExit("%s stands somewhere else than between a label and its word" % mark)
    return rest, found


def parse_reading(text):
    """({label: word}, {labels the reader marked SAME_INCIDENT})."""
    rest, found = read_marks(text)
    return M.parse_words(rest), found["SAME_INCIDENT"]


def score(key, words, same, seen, known=()):
    """M.scoring, the distinct cards behind each count, and the counts with every card of the two earlier packets left out,
    and with every card the reader marked KNEW_CARD left out (SEMER, Research #130 8083024062). Neither line changes the route.
    A card marked SAME_INCIDENT tells this very finding, not experience from elsewhere: it counts as NOT_RELEVANT."""
    M.scoring(key, words)       # refuses a reading that does not cover the key
    words = {l: "NOT_RELEVANT" if l in same else w for l, w in words.items()}
    out = M.scoring(key, words)
    kinds = {"s": ("E1",), "e": ("E1", "E2"), "n": ("N1", "N2")}
    pool = lambda k: [(l, c) for q in key if k != "s" or q["engine_selected_e1"] for l, c in q["cards"].items() if c["kind"] in kinds[k]]
    out["distinct_cards_behind"] = {k: len({c["id"] for l, c in pool(k) if words[l] == "RELEVANT"}) for k in kinds}
    out["same_incident"] = len(same)
    old = {l for q in key for l, c in q["cards"].items() if c["id"] in seen}
    out["knew_card"] = len(known)
    for name, left in (("without_earlier_packets", old), ("without_known_cards", known)):
        fresh = M.scoring(key, {l: "NOT_RELEVANT" if l in left else w for l, w in words.items()})
        out[name] = {k[0]: fresh[k] for k in ("s_engine_choice_relevant", "e_eligible_relevant", "n_not_eligible_relevant")}
    return out


def seen_before():
    return {c["id"] for d in EARLIER_KEYS for q in json.loads((HERE.parent / d / "packet/key.json").read_text("utf-8")) for c in q["cards"].values()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("select", "show", "proxy", "gate", "build", "score"))
    ap.add_argument("--pages", nargs="+"); ap.add_argument("--prs", nargs="+")
    for a in ("--library", "--out", "--accepted", "--reading", "--key", "--causes"):
        ap.add_argument(a)
    a = ap.parse_args()
    if not R.git_blob(Path(M.__file__).read_bytes()).startswith(MEASURE_BLOB):
        raise SystemExit("measure.py is not the frozen one")
    if a.mode == "select":
        load = lambda files: [x for f in files for x in json.loads(Path(f).read_text("utf-8"))]
        comments = load(a.pages)
        prs = {str(p["number"]): {"merged": bool(p["merged_at"]), "ref": p["head"]["ref"]} for p in load(a.prs)}
        if min(c["created_at"] for c in comments) > SINCE:
            raise SystemExit("the saved pages do not reach back to " + SINCE)
        sample = choose(comments, prs)
        Path(a.out).write_text(json.dumps(sample, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return
    if a.mode == "score":
        reading = Path(a.reading).read_text("utf-8")
        print(json.dumps(score(json.loads(Path(a.key).read_text("utf-8")), *parse_reading(reading), seen_before(), read_marks(reading)[1]["KNEW_CARD"]), indent=1))
        return
    if a.mode == "build" and not (a.accepted or "").startswith("https://github.com/Sangaa/"):
        raise SystemExit("build waits for HERMUZ's acceptance: --accepted <link>")
    sample = load_cases()
    if a.mode == "show":
        for i, c in enumerate(sample, 1):
            print("## C%02d\n\n**%s**\n\n`%s`\n\n%s\n" % (i, c["title"], c["path"], c["finding"]))
        return
    if a.mode == "proxy":
        causes = {i: c["title"] + ". " + c["finding"] for i, c in enumerate(sample, 1)}
    else:
        causes = parse_causes(Path(a.causes).read_text("utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        engine = M.Engine(Path(a.library).resolve(), Path(tmp))
        got = [picks(engine, c, causes[i]) for i, c in enumerate(sample, 1)]
        ok, lines = gate(got)
        if a.mode != "build":
            print("\n".join(lines))
        if a.mode == "gate":
            print("GO: the packet may be built" if ok else "STOP__A_UNREACHABLE: e and n are not measured, and nobody reads a card")
        if a.mode != "build":
            return
        if not ok:
            raise SystemExit("the gate says STOP: no packet")
        text, key = packet(engine, sample, causes, got)
        out = Path(a.out); out.mkdir(parents=True)
        (out / "packet.md").write_text(text, encoding="utf-8")
        raw = json.dumps(key, ensure_ascii=False, indent=1).encode("utf-8")
        (out / "key.json").write_bytes(raw)
        print("packet blob %s | key sha256 %s | cards %d" % (R.git_blob(text.encode("utf-8")), R.sha(raw), sum(len(q["cards"]) for q in key)))


if __name__ == "__main__":
    main()
