"""Descriptions made AFTER the key was opened (ARGO). They change no count and no route of PLAN.md.
  1. words by kind of card; where each RELEVANT card stands in the engine's ranking; the cards the reader recognised
  2. how many RELEVANT words hold up each question behind n (route B stands on exactly the needed number)
  3. does route B lead to route A? What the same rule would choose on these 16 if more cards were eligible
  4. the blindness check on the whole locked Library: which marks appear in the shown text of eligible and other cards
usage: python3 -I -B experience-r05-e9/relevance-measure-2/after_key2.py --library <ARGO-Library clone holding LIB_SHA>
"""
import argparse, json, re, sys, tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "relevance-measure"))
import measure as M
import after_key as A1
import measure2 as M2

# WASL wrote RECOGNIZED_INCIDENT before the word on these lines (KOP #959 8074732927)
RECOGNISED = "Q02-E Q03-A Q03-B Q04-A Q04-D Q08-A Q08-B Q10-D Q13-A".split()


def choice(strong, rank, ids, limit, passed_over):
    """The engine's rule: the first eligible card in its window that matches two query words. Cards the plan passes over stay out."""
    return next((c for c in strong if rank[c] <= limit and c in ids and c not in passed_over), None)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--library", required=True)
    lib = Path(ap.parse_args().library).resolve()
    key = json.loads((HERE / "packet/key.json").read_text("utf-8"))
    words = M.parse_words((HERE / "packet/words.txt").read_text("utf-8"))
    M.scoring(key, words)  # refuses a reading that does not cover the key
    seen = M2.first_packet_ids()
    cards = [(l, q, c) for q in key for l, c in q["cards"].items()]
    line = lambda ws: " ".join("%s=%d" % (w, Counter(ws)[w]) for w in M.WORDS)
    print("WORDS BY KIND")
    for kind in ("E1", "E2", "N1", "N2", "OWN"):
        print("  %-3s %s" % (kind, line([words[l] for l, _, c in cards if c["kind"] == kind])))
    print("  the engine's own choice: %s" % line([words[l] for l, q, c in cards if c["kind"] == "E1" and q["engine_selected_e1"]]))
    print("  recognised by the reader: %s" % line([words[l] for l in RECOGNISED]))
    with tempfile.TemporaryDirectory() as tmp:
        eng = M.Engine(lib, Path(tmp)); limit = eng.L.LIMIT
        relevant = {c["id"] for l, _, c in cards if words[l] == "RELEVANT" and c["kind"] in ("N1", "N2")}
        tally = {"today": [], "all": [], "four": []}
        print("RELEVANT CARDS (window = first %d)" % limit)
        for q in key:
            text = q["case"]["question"]
            selected, strong = eng.query(text)
            if selected != q["engine_selected"]:
                raise SystemExit("the engine does not choose what the key says")
            rows = eng.search.search(text, root=eng.corpus, limit=len(eng.texts), layers=sorted(eng.search.DEFAULT_LAYERS), with_concepts=True)
            rank = {r[1]["id"]: i for i, r in enumerate(rows, 1)}
            own = M2.own_re(q["case"])
            out = {c for c in strong if own.search(eng.texts[c].decode("utf-8")) or M.R.SELFREF_RE.search(eng.texts[c].decode("utf-8").lower())
                   or re.search(r"\b%s\b" % M.READER, str(json.loads(eng.texts[c]).get("author"))) or M2.READER_RE.search(M.shown(eng.texts[c]))}
            word = {c["id"]: words[l] for l, c in q["cards"].items()}
            for name, ids in (("today", eng.ids), ("all", set(eng.texts)), ("four", eng.ids | relevant)):
                got = choice(strong, rank, ids, limit, out)
                tally[name].append("nothing" if got is None else word.get(got, "not read"))
            for l, c in q["cards"].items():
                if words[l] == "RELEVANT":
                    print("  %s %-3s rank %2d %s, %s, %s, the engine chose %s" % (
                        l, c["kind"], rank[c["id"]], "in window" if rank[c["id"]] <= limit else "outside  ",
                        "eligible" if c["id"] in eng.ids else "NOT eligible",
                        "in the first packet" if c["id"] in seen else "new to the reader", "another card" if selected else "nothing"))
        e = [t for i, t in eng.texts.items() if i in eng.ids]
        o = [t for i, t in eng.texts.items() if i not in eng.ids]
    print("BEHIND n: question, how many RELEVANT not-eligible words hold it")
    for q in key:
        k = sum(words[l] == "RELEVANT" and c["kind"] in ("N1", "N2") for l, c in q["cards"].items())
        if k:
            print("  %s %d" % (q["q"], k))
    print("WHAT THE SAME RULE WOULD CHOOSE ON THESE 16 (route A needs RELEVANT in %d)" % M.NEED)
    for name, label in (("today", "the 27 eligible of today"), ("four", "27 + the RELEVANT not-eligible cards (hindsight)"), ("all", "every card eligible")):
        n = Counter(tally[name])
        print("  %-50s %s" % (label, " ".join("%s=%d" % (w, n[w]) for w in M.WORDS + ("not read", "nothing"))))
    print("MARKS IN THE SHOWN TEXT: eligible of %d | other of %d" % (len(e), len(o)))
    for name, rx in A1.MARKS:
        print("  %-14s %3d | %3d" % (name, *(sum(bool(re.search(rx, M.shown(t), re.I)) for t in g) for g in (e, o))))
    print("  %-14s %3d | %3d" % ("empty field", *(sum(any(not json.loads(t).get(k) for k in M.SHOWN) for t in g) for g in (e, o))))


if __name__ == "__main__":
    main()
