"""How often is an eligible card relevant when a status line is behind main? Sample, coverage, packet and score (ARGO).

See PLAN.md. The second measure: SEMER named the kind of task (Research #130 8057810936). The engine, the locked
Library, the picks, the masking and the routes are those of ../relevance-measure/measure.py, imported and pinned by blob.
  cases     prints the questions. No card is touched.
  coverage  counts only: no card id and no query result is printed. Run before the freeze.
  build     writes packet.md and key.json (withheld until the reading). Refuses without --accepted <link to HERMUZ's acceptance>.
  score     reads the reader's words and key.json; prints the counts, the route, and how near the next route is.
usage: python3 -I -B experience-r05-e9/relevance-measure-2/measure2.py cases|coverage|build|score [--library <ARGO-Library clone>] ...
"""
import argparse, hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "relevance-measure"))
import measure as M
R = M.R

MEASURE_BLOB = "456efaa3"       # the frozen first measure; a different file is refused
FIRST_KEY = HERE.parent / "relevance-measure/packet/key.json"     # its cards were read by the same reader, and she opened it
FIRST_KEY_SHA256 = "5fe7a87bc7bf0ea07c3358d6534b9491429f50e8faeafa6a12f1ee6825de5e03"
RESEARCH_SHA = "9e5d726db158b1187a6d9b619c0682565a88797e"   # cases are read from this commit's history, never from a working tree
BOARDS = ("RESEARCH_STATUS_BOARD.md", "living-library/README.md", "README.md")   # AGENTS.md section 3 G
QUESTIONS = 16
# MAAT's wording (#880 8063643243). Copied into the packet, so it freezes with it and the reader needs no file that holds counts.
SCALE = (
    "- `RELEVANT`: the card names a mechanism that this line and its correction are consistent with, by which a status line falls behind "
    "main or its repair goes wrong again (for example, reading a stale ref, or writing more than main holds), so that it changes how the "
    "fixer checks or writes the line, beyond copying today's fact from main. Being about the line's subject is not enough.",
    "- `PARTIAL`: it touches such a mechanism without naming it, or it is about the line's subject and would change a word of the repair.",
    "- `NOT_RELEVANT`: neither.")
READER_RE = re.compile(r"\bWASL\b|وَ?صْ?ل(?=\W)")    # the reader's name in the text she would be shown


def git(*a):
    p = subprocess.run(["git", *a], cwd=R.REPO, capture_output=True, text=True)
    if p.returncode:
        raise SystemExit("git %s failed (a complete clone is needed): %s" % (a[0], p.stderr.strip()[:200]))
    return p.stdout


def table_rows(text):
    """{first cell: the other cells}, in file order."""
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if line.startswith("| ") and len(cells) > 1:
            out[cells[0]] = cells[1:]
    return out


def sentences(cells):
    return [s.strip() for c in cells for s in re.split(r"(?<=[.;؛])\s+", c) if s.strip()]


plain = lambda s: re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)          # link text without its target
# "Library #345 `f0ca3f73`, #351": the numbers belong to another repository until something other than a hash or a comma comes
FOREIGN_RE = re.compile(r"\b(?:Library|KOP)`?\s+(?:PRs?\s+)?#\d+(?:(?:[\s,/&`]|and\b|\b[0-9a-f]{7,40}\b)*#\d+)*", re.I)


def prs(cells):
    """This repository's numbers. A number the row gives to another repository is not ours at a later bare mention either."""
    text, num = " ".join(cells), r"#(\d{2,4})\b"
    foreign = {n for m in FOREIGN_RE.finditer(text) for n in re.findall(num, m.group(0))}
    return set(re.findall(num, text)) - foreign


def behind(old, new, merged):
    """One changed row, as a case, or None. `merged(n)`: was PR n already on main when the row was corrected?
    A case: the correction removes a sentence AND cites a PR the old row did not cite and main already held."""
    gone = [s for s in sentences(old) if s not in sentences(new)]
    came = [s for s in sentences(new) if s not in sentences(old)]
    had = {n for n in prs(new) - prs(old) if merged(n)}
    if not gone or not had:
        return None
    return {"question": plain(" ".join(gone)), "main_had": sorted(had, key=int), "corrected_to": plain(" ".join(came))}


def dedupe(cases):
    """In one commit, a case that shares a merged PR with an earlier case is the same correction written twice."""
    out, seen = [], {}
    for c in cases:
        have = seen.setdefault(c["commit"], set())
        if not set(c["main_had"]) & have:
            out.append(c)
        have |= set(c["main_had"])
    return out


def cases():
    """Newest first; inside a commit, BOARDS order and then row order. The first QUESTIONS are the sample.
    A shallow clone loses the oldest cases, and the merges that make a line a case, without an error: refused (HERMUZ, #880 8069258786)."""
    if git("rev-parse", "--is-shallow-repository").strip() != "false":
        raise SystemExit("the repository is shallow, so the sample would be short: git fetch --unshallow")
    out, landed = [], git("log", "--format=%s", RESEARCH_SHA)
    log = git("log", "--no-merges", "--min-parents=1", "--format=%H %ct", RESEARCH_SHA, "--", *BOARDS).split("\n")
    for sha, when in sorted((l.split() for l in log if l), key=lambda x: (-int(x[1]), x[0])):
        subjects = None
        for f in BOARDS:
            names = git("diff", "--name-only", sha + "^", sha, "--", f).split()
            if not names or not git("ls-tree", sha + "^", "--", f):
                continue
            old, new = table_rows(git("show", "%s^:%s" % (sha, f))), table_rows(git("show", "%s:%s" % (sha, f)))
            for row in new:
                if row in old and old[row] != new[row]:
                    if subjects is None:
                        subjects = git("log", "--format=%s", sha + "^")
                    merged = lambda n: is_merged(n, subjects)
                    case = behind(old[row], new[row], merged)
                    if case:
                        link = re.search(r"\]\((?:\.\./)?([^)]+)/[^)/]*\)", " | ".join([row] + old[row]))
                        case["named_prs"] = named_prs(case, landed)
                        case.update(commit=sha[:8], file=f, row=plain(row), folder=link.group(1).split("/")[-1] if link else "")
                        out.append(case)
    sample = dedupe(out)[:QUESTIONS]
    if len(sample) != QUESTIONS:
        raise SystemExit("the sample is %d questions, the plan says %d" % (len(sample), QUESTIONS))
    return sample


def named_prs(case, landed):
    """The merged PRs the line or its correction names. Merged only: #130 is the coordination thread, and most cards cite it."""
    return sorted((n for n in prs([case["question"], case["corrected_to"]]) if is_merged(n, landed)), key=int)


def is_merged(n, subjects):
    return bool(re.search(r"^Merge pull request #%s |\(#%s\)$" % (n, n), subjects, re.M))


def own_re(case):
    """Cards about the case itself: they name the row's folder, or a merged PR named in the line or in its correction."""
    parts = [re.escape(case["folder"]) + r"(?![\w-])"] if len(case["folder"]) > 5 else []
    parts += [r"#%s\b" % n for n in case["named_prs"]]
    return re.compile("|".join(parts) or r"(?!)", re.I)


def picks(engine, case):
    """measure.py's picks with this file's own_re. A card that names the reader in its shown text is passed over as well, before
    the first two are taken, unless it is the engine's own choice (then it is read, and counted in `reader_named`)."""
    selected, strong = engine.query(case["question"])
    own, text = own_re(case), {c: engine.texts[c].decode("utf-8") for c in strong}
    wrote = lambda c: re.search(r"\b%s\b" % M.READER, str(json.loads(text[c]).get("author")))
    named = lambda c: bool(READER_RE.search(M.shown(engine.texts[c])))
    owned = [c for c in strong if own.search(text[c])]
    usable = [c for c in strong if c not in owned and not R.SELFREF_RE.search(text[c].lower()) and not wrote(c)
              and (c == selected or not named(c))]
    elig = [c for c in usable if c in engine.ids][:2]
    other = [c for c in usable if c not in engine.ids][:2]
    if selected and selected not in owned and selected not in elig[:1]:
        raise SystemExit("the engine's selection is not the first eligible pick")
    return {"selected": selected, "selected_is_own_tool": selected in owned, "eligible": elig, "other": other,
            "own_tool": [c for c in owned if not wrote(c) and not named(c)], "reader_named": sum(named(c) for c in elig + other)}


def nearness(key, words, counts):
    """How far the route is from moving: words short of a route, and how many questions could supply one by a PARTIAL turning
    RELEVANT (Library a-route-fixed-by-thresholds-should-report-how-many-labels-would-move-it-20261225, MAAT)."""
    out = {}
    for name, count, kinds in (("A", "s_engine_choice_relevant", ("E1",)), ("B", "n_not_eligible_relevant", ("N1", "N2")),
                               ("C", "e_eligible_relevant", ("E1", "E2"))):
        qs = [q for q in key if name != "A" or q["engine_selected_e1"]]
        got = [[words[l] for l, c in q["cards"].items() if c["kind"] in kinds] for q in qs]
        near = sum("RELEVANT" not in g and "PARTIAL" in g for g in got)
        out[name] = {"short_by": max(0, M.NEED - counts[count]), "questions_one_partial_away": near}
    return out


def first_packet_ids():
    raw = FIRST_KEY.read_bytes()
    if R.sha(raw) != FIRST_KEY_SHA256:
        raise SystemExit("the first measure's key is not the published one")
    return {c["id"] for q in json.loads(raw) for c in q["cards"].values()}


def without_seen(key, words, seen):
    """s, e and n when no card of the first packet can count, and the most each could then reach (SEMER's condition,
    Research #130 8061699141). A line for the limits; it sets no route."""
    old = {l for q in key for l, c in q["cards"].items() if c["id"] in seen}
    count = lambda w: {k[0]: v for k, v in M.scoring(key, {l: "NOT_RELEVANT" if l in old else w(l) for l in words}).items()
                       if k in ("s_engine_choice_relevant", "e_eligible_relevant", "n_not_eligible_relevant")}
    return {"counts": count(words.get), "at_most": count(lambda l: "RELEVANT")}


def score(key, words, seen):
    counts = M.scoring(key, words)
    cards = lambda kinds, qs: len({c["id"] for q in qs for l, c in q["cards"].items() if words[l] == "RELEVANT" and c["kind"] in kinds})
    counts["distinct_cards_behind"] = {"s": cards(("E1",), [q for q in key if q["engine_selected_e1"]]),
                                       "e": cards(("E1", "E2"), key), "n": cards(("N1", "N2"), key)}
    counts["nearness"] = nearness(key, words, counts)
    counts["without_first_packet_cards"] = without_seen(key, words, seen)
    return counts


def packet(engine, sample, got):
    key, controls = [], 0
    parts = ["# Packet for the relevance reader (%s), second measure" % M.READER, "",
             "Each question is a status line that was behind main, word for word, and under it what main already held. One word for every "
             "card, with the meanings below. One line for each, like `Q01-A PARTIAL`, plus a short reason. Please do not open `key.json` "
             "or `PLAN.md`, run `measure2.py` or look a card up before all the words are posted.", "", *SCALE, ""]
    for i, (case, p) in enumerate(zip(sample, got), 1):
        cards = [("E%d" % j, c) for j, c in enumerate(p["eligible"], 1)] + [("N%d" % j, c) for j, c in enumerate(p["other"], 1)]
        if p["own_tool"] and controls < M.MAX_CONTROLS:
            cards.append(("OWN", p["own_tool"][0])); controls += 1
        cards.sort(key=lambda kc: hashlib.sha256((case["question"] + "\n" + kc[1]).encode("utf-8")).hexdigest())
        entry = {"q": "Q%02d" % i, "case": case, "engine_selected": p["selected"],
                 "engine_selected_e1": bool(p["selected"]) and not p["selected_is_own_tool"], "cards": {}}
        parts += ["## Q%02d" % i, "", "The line said:", "```", case["question"], "```",
                  "Main already held %s. The line was corrected to:" % ", ".join("#" + n for n in case["main_had"]),
                  "```", case["corrected_to"], "```", ""]
        for letter, (kind, cid) in zip("ABCDE", cards):
            label = "Q%02d-%s" % (i, letter)
            entry["cards"][label] = {"kind": kind, "id": cid}
            parts += ["<details><summary>%s</summary>" % label, "", "```json", M.shown(engine.texts[cid]), "```", "", "</details>", ""]
        key.append(entry)
    return "\n".join(parts), key


def ceilings(got, seen):
    """The most s, e and n could reach if no card of the first packet counted. Known before any reading (HERMUZ, #880 8064055221)."""
    fresh = lambda cards: any(c not in seen for c in cards)
    return (sum(fresh([p["selected"]]) for p in got if p["selected"] and not p["selected_is_own_tool"]),
            sum(fresh(p["eligible"]) for p in got), sum(fresh(p["other"]) for p in got))


def coverage(engine, got, seen):
    some = lambda k, n: sum(len(p[k]) >= n for p in got)
    return ["library %s | cards %d | eligible %d | cases from Research %s" % (R.LIB_SHA[:8], len(engine.texts), len(engine.ids), RESEARCH_SHA[:8]),
            "questions %d" % len(got),
            "engine selected a card %d | of these, about the case itself %d" % (sum(bool(p["selected"]) for p in got), sum(p["selected_is_own_tool"] for p in got)),
            "questions with 1+ / 2 eligible picks: %d / %d" % (some("eligible", 1), some("eligible", 2)),
            "questions with 1+ / 2 not-eligible picks: %d / %d" % (some("other", 1), some("other", 2)),
            "questions with a card about the case itself: %d" % some("own_tool", 1),
            "cards to read: %d" % (sum(len(p["eligible"]) + len(p["other"]) for p in got) + min(M.MAX_CONTROLS, some("own_tool", 1))),
            "distinct eligible / not-eligible cards among the picks: %d / %d" % tuple(len({c for p in got for c in p[k]}) for k in ("eligible", "other")),
            "distinct cards the engine chose: %d" % len({p["selected"] for p in got if p["selected"] and not p["selected_is_own_tool"]}),
            "picks that name the reader: %d" % sum(p["reader_named"] for p in got),
            "without the first packet's cards, the most s / e / n could reach: %d / %d / %d" % ceilings(got, seen)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("cases", "coverage", "build", "score"))
    for a in ("--library", "--out", "--accepted", "--reading", "--key"):
        ap.add_argument(a)
    a = ap.parse_args()
    if not R.git_blob(Path(M.__file__).read_bytes()).startswith(MEASURE_BLOB):
        raise SystemExit("measure.py is not the frozen one")
    if a.mode == "score":
        print(json.dumps(score(json.loads(Path(a.key).read_text("utf-8")), M.parse_words(Path(a.reading).read_text("utf-8")),
                               first_packet_ids()), indent=1))
        return
    if a.mode == "build" and not (a.accepted or "").startswith("https://github.com/Sangaa/"):
        raise SystemExit("build waits for HERMUZ's acceptance: --accepted <link>")
    sample = cases()
    if a.mode == "cases":
        for i, c in enumerate(sample, 1):
            print("Q%02d %s %s | %s | main had %s\n    %s" % (i, c["commit"], c["file"], c["folder"], " ".join("#" + n for n in c["main_had"]), c["question"]))
        return
    with tempfile.TemporaryDirectory() as tmp:
        engine = M.Engine(Path(a.library).resolve(), Path(tmp))
        got = [picks(engine, c) for c in sample]
        if a.mode == "coverage":
            print("\n".join(coverage(engine, got, first_packet_ids())))
            return
        text, key = packet(engine, sample, got)
        out = Path(a.out); out.mkdir(parents=True)
        (out / "packet.md").write_text(text, encoding="utf-8")
        raw = json.dumps(key, ensure_ascii=False, indent=1).encode("utf-8")
        (out / "key.json").write_bytes(raw)
        print("packet blob %s | key sha256 %s | cards %d" % (R.git_blob(text.encode("utf-8")), R.sha(raw), sum(len(q["cards"]) for q in key)))


if __name__ == "__main__":
    main()
