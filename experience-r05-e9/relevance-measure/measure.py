"""How often is an ELIGIBLE card relevant to a real finding? Sample builder, coverage counter and scorer (ARGO).

See PLAN.md. Nothing here lowers a gate, runs an E9 task or writes to GitHub.
  coverage  counts only: no card id and no query result is printed. Run before the freeze.
  build     writes packet.md (for the reader) and key.json (withheld; only its sha256 is published before the reading).
            Refuses to run without --accepted <link to HERMUZ's acceptance>.
  score     reads the reader's words (lines "Q01-A RELEVANT") and key.json, prints the counts and the routes of PLAN.md.
usage: python3 -I -B experience-r05-e9/relevance-measure/measure.py coverage --library <ARGO-Library clone holding LIB_SHA>
"""
import argparse, hashlib, json, re, shutil, sys, tempfile, types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run_e9 as R

TABLE_BLOB = "99e9f7b0b6370978477765280aa22ac616dfbabf"
READER = "WASL"
SHOWN = ("title", "mechanisms", "problem", "failure", "correction", "transfer")  # no id, author, status, source, limits, verifier
MASK_RE = re.compile(r"VERDICT\s*=\s*\S+|VERIFIED_BOUNDED|SOURCE_ONLY|CONFIRMED_BOUNDED|AUTHOR[- ]VERIFIED(?: ONLY)?", re.I)
WORDS = ("RELEVANT", "PARTIAL", "NOT_RELEVANT")
# Rows already used as a task or subject of attempts 1 to 4: their answers are known.
USED = ("`session_decision`", "`session_cycle_guard`", "`session_experience_applicability`", "`state_projection_audit`")
NEED = 5            # a route needs this many queries (PLAN.md, "Routes")
MAX_CONTROLS = 4    # cards about the query's own tool, read to see that the reader does use the word RELEVANT


def sample(table_text):
    """[(tool cell, query)] by rule: section 1, not a follow-up row, a stated gap, not a row of attempts 1 to 4."""
    section = table_text.split("## 1.")[1].split("## 2.")[0]
    out = []
    for line in [l for l in section.splitlines() if l.startswith("| ")][1:]:
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        tool, verdict, gap = cells[0], cells[3], cells[4]
        if tool.startswith("↳") or tool.startswith(USED) or gap.startswith("—") or verdict.startswith("لم يُختبر"):
            continue
        out.append((tool, gap))
    return out


def own_re(tool):
    """Cards naming the row's own tool: the finding itself, or its neighbour, not experience from elsewhere."""
    names = [Path(n).stem.lstrip("_") for n in re.findall(r"`([^`]+)`", tool)]
    names = [n for n in names if len(n) > 5] or ["library_search_receipt", "corpus_scope", "experience-r05"]
    return re.compile("|".join(re.escape(n) for n in names), re.I)


class Engine:
    """The attempt-4 engine files on the locked corpus, plus the whole ranking the engine's window is cut from."""
    def __init__(self, library, tmp):
        self.texts = R.card_texts(library)
        self.ids = R.eligible_ids(self.texts)
        self.corpus = tmp / "witness/thoth_full_search_witness"
        (self.corpus / "tools").mkdir(parents=True)
        (self.corpus / "cards").mkdir()
        shutil.copyfile(R.WITNESS, self.corpus / "tools/search.py")
        for cid, raw in self.texts.items():
            (self.corpus / "cards" / (cid + ".json")).write_bytes(raw)
        for name, (src, _) in R.engine_files().items():
            shutil.copyfile(src, tmp / name)
        sys.path.insert(0, str(tmp))
        import library_search_receipt as L
        L.CARD_BLOBS = {c: R.git_blob(raw) for c, raw in self.texts.items()}
        L.ELIGIBLE_IDS = self.ids
        self.L = L
        raw = (self.corpus / "tools/search.py").read_bytes()
        if R.git_blob(raw) != R.SEARCH_BLOB:
            raise SystemExit("witness search.py blob mismatch")
        self.search = types.ModuleType("exact_library_search")
        self.search.__file__ = str(self.corpus / "tools/search.py")
        exec(compile(raw, self.search.__file__, "exec"), self.search.__dict__)

    def query(self, q):
        """(engine's selected id or None, [card ids matching at least two query words, in rank order])"""
        receipt = self.L.search_receipt(q, None)
        layers = sorted(self.search.DEFAULT_LAYERS)
        rows = self.search.search(q, root=self.corpus, limit=len(self.texts), layers=layers, with_concepts=True)
        if [c["id"] for _, c, _ in rows[:self.L.LIMIT]] != [r["id"] for r in receipt["results"]]:
            raise SystemExit("the whole ranking does not start with the engine's window")
        strong = [c["id"] for _, c, m in rows
                  if len(self.L.matched_query_words(q, m, self.search.tokens, layers)) >= self.L.MIN_MATCH_TOKENS]
        return receipt["selection"]["selected_id"], strong


def picks(engine, tool, q):
    """The first two eligible and the first two not-eligible cards, plus the own-tool cards that were passed over."""
    selected, strong = engine.query(q)
    own, low = own_re(tool), {c: engine.texts[c].decode("utf-8") for c in strong}
    authors = {c: str(json.loads(low[c]).get("author")) for c in strong}
    owned = [c for c in strong if own.search(low[c])]
    usable = [c for c in strong if c not in owned and not R.SELFREF_RE.search(low[c].lower())
              and not re.search(r"\b%s\b" % READER, authors[c])]
    elig = [c for c in usable if c in engine.ids][:2]
    other = [c for c in usable if c not in engine.ids][:2]
    if selected and selected not in owned and selected not in elig[:1]:
        raise SystemExit("the engine's selection is not the first eligible pick")
    return {"selected": selected, "selected_is_own_tool": selected in owned, "eligible": elig, "other": other,
            "own_tool": [c for c in owned if not re.search(r"\b%s\b" % READER, authors[c])]}


def shown(raw):
    card = json.loads(raw)
    text = json.dumps({k: card.get(k) for k in SHOWN}, ensure_ascii=False, indent=1)
    return MASK_RE.sub("[masked]", text)


def scoring(key, words):
    """Counts of PLAN.md. `key`: the build's list; `words`: {label: word}. Every label must have exactly one word."""
    labels = [l for q in key for l in q["cards"]]
    if sorted(words) != sorted(labels) or any(w not in WORDS for w in words.values()):
        raise SystemExit("the reading does not cover the packet one word per card")
    yes = lambda q, kinds: any(words[l] == "RELEVANT" for l, c in q["cards"].items() if c["kind"] in kinds)
    s = sum(yes(q, ("E1",)) for q in key if q["engine_selected_e1"])
    e = sum(yes(q, ("E1", "E2")) for q in key)
    n = sum(yes(q, ("N1", "N2")) for q in key)
    c = [words[l] for q in key for l, x in q["cards"].items() if x["kind"] == "OWN"]
    if s >= NEED:
        routes = ["A_SAME_RULE"]
    else:
        routes = [name for name, count in (("B_ELIGIBILITY", n), ("C_WINDOW", e)) if count >= NEED] or ["D_NOT_THERE"]
    return {"queries": len(key), "s_engine_choice_relevant": s, "e_eligible_relevant": e, "n_not_eligible_relevant": n,
            "own_tool_controls": len(c), "own_tool_controls_relevant": c.count("RELEVANT"), "routes": routes}


def parse_words(text):
    out = {}
    for label, word in re.findall(r"^\W*(Q\d\d-[A-Z])\W+([A-Z_]+)\b", text, re.M):
        if label in out:
            raise SystemExit("two words for " + label)
        out[label] = word
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("coverage", "build", "score"))
    ap.add_argument("--library"); ap.add_argument("--out"); ap.add_argument("--accepted")
    ap.add_argument("--reading"); ap.add_argument("--key")
    a = ap.parse_args()
    if a.mode == "score":
        print(json.dumps(scoring(json.loads(Path(a.key).read_text("utf-8")), parse_words(Path(a.reading).read_text("utf-8"))), indent=1))
        return
    if a.mode == "build" and not (a.accepted or "").startswith("https://github.com/Sangaa/"):
        raise SystemExit("build waits for HERMUZ's acceptance: --accepted <link>")
    raw = (R.REPO / R.TABLE).read_bytes()
    if R.git_blob(raw) != TABLE_BLOB:
        raise SystemExit("the findings table is not the pinned one")
    rows = sample(raw.decode("utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        eng = Engine(Path(a.library).resolve(), Path(tmp))
        got = [picks(eng, t, q) for t, q in rows]
        if a.mode == "coverage":
            print("library %s | cards %d | eligible %d | table %s" % (R.LIB_SHA[:8], len(eng.texts), len(eng.ids), TABLE_BLOB[:8]))
            print("queries %d" % len(rows))
            print("engine selected a card %d | of these, the query's own tool %d" % (
                sum(bool(p["selected"]) for p in got), sum(p["selected_is_own_tool"] for p in got)))
            print("queries with 1+ / 2 eligible picks: %d / %d" % (sum(bool(p["eligible"]) for p in got), sum(len(p["eligible"]) == 2 for p in got)))
            print("queries with 1+ / 2 not-eligible picks: %d / %d" % (sum(bool(p["other"]) for p in got), sum(len(p["other"]) == 2 for p in got)))
            print("queries with an own-tool card: %d" % sum(bool(p["own_tool"]) for p in got))
            print("cards to read: %d" % (sum(len(p["eligible"]) + len(p["other"]) for p in got) + min(MAX_CONTROLS, sum(bool(p["own_tool"]) for p in got))))
            print("distinct eligible cards among the picks: %d" % len({c for p in got for c in p["eligible"]}))
            return
        out = Path(a.out); out.mkdir(parents=True)
        key, controls = [], 0
        parts = ["# Packet for the relevance reader (%s)" % READER, "",
                 "One word for every card, against its own question: `RELEVANT`, `PARTIAL` or `NOT_RELEVANT` (meanings in PLAN.md). "
                 "Write one line for each, like `Q01-A PARTIAL`, plus a short reason. Please do not open `key.json`, run `measure.py` or look a card up "
                 "before all the words are posted.", ""]
        for i, ((tool, q), p) in enumerate(zip(rows, got), 1):
            cards = [("E%d" % (j + 1), c) for j, c in enumerate(p["eligible"])] + [("N%d" % (j + 1), c) for j, c in enumerate(p["other"])]
            if p["own_tool"] and controls < MAX_CONTROLS:
                cards.append(("OWN", p["own_tool"][0])); controls += 1
            cards.sort(key=lambda kc: hashlib.sha256((q + "\n" + kc[1]).encode("utf-8")).hexdigest())  # order says nothing about rank
            entry = {"q": "Q%02d" % i, "tool": tool, "query": q, "engine_selected": p["selected"],
                     "engine_selected_e1": bool(p["selected"]) and not p["selected_is_own_tool"], "cards": {}}
            parts += ["## Q%02d" % i, "", "```", q, "```", ""]
            for letter, (kind, cid) in zip("ABCDE", cards):
                label = "Q%02d-%s" % (i, letter)
                entry["cards"][label] = {"kind": kind, "id": cid}
                parts += ["<details><summary>%s</summary>" % label, "", "```json", shown(eng.texts[cid]), "```", "", "</details>", ""]
            key.append(entry)
    (out / "packet.md").write_text("\n".join(parts), encoding="utf-8")
    raw_key = json.dumps(key, ensure_ascii=False, indent=1).encode("utf-8")
    (out / "key.json").write_bytes(raw_key)
    print("packet blob %s | key sha256 %s | cards %d" % (R.git_blob((out / "packet.md").read_bytes()), R.sha(raw_key), sum(len(q["cards"]) for q in key)))


if __name__ == "__main__":
    main()
