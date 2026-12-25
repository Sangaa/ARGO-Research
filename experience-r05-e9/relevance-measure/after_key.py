"""Descriptions made AFTER the key was opened (ARGO). They change no count and no route of PLAN.md.
  1. words by kind of card, and where each RELEVANT card stands in the engine's ranking (window or not, eligible or not)
  2. the blindness check on the whole locked Library: which marks appear in the shown text of eligible and other cards
usage: python3 -I -B experience-r05-e9/relevance-measure/after_key.py --library <ARGO-Library clone holding LIB_SHA>
"""
import argparse, json, re, sys, tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure as M

MARKS = (("[masked]", r"\[masked\]"),
         ("review word", r"\b(review(ed|er)?|verified|verdict|accepted|confirmed)\b|راجع|مراجع|حكم"),
         ("edit note", r"\b(corrected|amended|correction note|edited)\b|تصحيح|اتصحح"),
         ("reader's name", r"\bWASL\b|وَصْل"))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--library", required=True)
    lib = Path(ap.parse_args().library).resolve()
    key = json.loads((HERE / "packet/key.json").read_text("utf-8"))
    words = M.parse_words((HERE / "packet/words.txt").read_text("utf-8"))
    M.scoring(key, words)  # refuses a reading that does not cover the key
    cards = [(l, q, c) for q in key for l, c in q["cards"].items()]
    print("WORDS BY KIND")
    for kind in ("E1", "E2", "N1", "N2", "OWN"):
        n = Counter(words[l] for l, _, c in cards if c["kind"] == kind)
        print("  %-3s %s" % (kind, " ".join("%s=%d" % (w, n[w]) for w in M.WORDS)))
    n = Counter(words[l] for l, q, c in cards if c["kind"] == "E1" and q["engine_selected_e1"])
    print("  the engine's own choice: %s" % " ".join("%s=%d" % (w, n[w]) for w in M.WORDS))
    with tempfile.TemporaryDirectory() as tmp:
        eng = M.Engine(lib, Path(tmp))
        print("RELEVANT CARDS (window = first %d)" % eng.L.LIMIT)
        for l, q, c in cards:
            if words[l] != "RELEVANT":
                continue
            rows = eng.search.search(q["query"], root=eng.corpus, limit=len(eng.texts),
                                     layers=sorted(eng.search.DEFAULT_LAYERS), with_concepts=True)
            rank = [r[1]["id"] for r in rows].index(c["id"]) + 1
            print("  %s %-3s rank %2d %s, %s, the engine %s" % (
                l, c["kind"], rank, "in window" if rank <= eng.L.LIMIT else "outside  ",
                "eligible" if c["id"] in eng.ids else "NOT eligible", "chose another card" if q["engine_selected"] else "chose nothing"))
        e = [t for i, t in eng.texts.items() if i in eng.ids]
        o = [t for i, t in eng.texts.items() if i not in eng.ids]
    print("MARKS IN THE SHOWN TEXT: eligible of %d | other of %d" % (len(e), len(o)))
    for name, rx in MARKS:
        print("  %-14s %3d | %3d" % (name, *(sum(bool(re.search(rx, M.shown(t), re.I)) for t in g) for g in (e, o))))
    print("  %-14s %3d | %3d" % ("empty field", *(sum(any(not json.loads(t).get(k) for k in M.SHOWN) for t in g) for g in (e, o))))


if __name__ == "__main__":
    main()
