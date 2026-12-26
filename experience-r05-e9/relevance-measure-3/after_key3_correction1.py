"""Descriptions made AFTER the key was opened (ARGO). They change no count and no route of PLAN.md.
  1. words by kind of card, and where each RELEVANT card stands in the engine's ranking
  2. the replay PLAN.md asks for: what the same rule would choose on these 16 if more cards were eligible, or if the window were wider
Correction 1: after_key3.py replaced a card the plan passes over with the next one. Here such a choice is counted as "passed over". Nothing else changed,
except that each replay row also names its RELEVANT questions. See RESULT_CORRECTION_1.md.
usage: python3 -I -B experience-r05-e9/relevance-measure-3/after_key3_correction1.py --library <ARGO-Library clone holding LIB_SHA>
"""
import argparse, json, re, sys, tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure3 as X
M = X.M


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--library", required=True)
    lib = Path(ap.parse_args().library).resolve()
    key = json.loads((HERE / "packet/key.json").read_text("utf-8"))
    words, same = X.parse_reading((HERE / "packet/words.txt").read_text("utf-8"))
    M.scoring(key, words)  # refuses a reading that does not cover the key
    words = {l: "NOT_RELEVANT" if l in same else w for l, w in words.items()}
    causes, cases = X.parse_causes((HERE / "causes.txt").read_text("utf-8")), X.load_cases()
    line = lambda ws: " ".join("%s=%d" % (w, Counter(ws)[w]) for w in M.WORDS)
    cards = [(l, q, c) for q in key for l, c in q["cards"].items()]
    print("WORDS BY KIND (a SAME_INCIDENT card counts as NOT_RELEVANT)")
    for kind in ("E1", "E2", "N1", "N2", "OWN"):
        print("  %-3s %s" % (kind, line([words[l] for l, _, c in cards if c["kind"] == kind])))
    print("  the engine's own counted choice: %s" % line([words[l] for l, q, c in cards if c["kind"] == "E1" and q["engine_selected_e1"]]))
    with tempfile.TemporaryDirectory() as tmp:
        eng = M.Engine(lib, Path(tmp)); limit = eng.L.LIMIT
        relevant = {c["id"] for l, _, c in cards if words[l] == "RELEVANT" and c["kind"] in ("N1", "N2")}
        plans = (("the 27 eligible, window 5 (today)", eng.ids, limit), ("the 27 eligible, no window", eng.ids, 10 ** 6),
                 ("27 + the RELEVANT not-eligible cards (hindsight), window 5", eng.ids | relevant, limit), ("every card eligible, window 5", set(eng.texts), limit))
        tally = {name: [] for name, _, _ in plans}
        print("RELEVANT CARDS (window = first %d)" % limit)
        for i, (q, case) in enumerate(zip(key, cases), 1):
            selected, strong = eng.query(causes[i])
            if selected != q["engine_selected"]:
                raise SystemExit("the engine does not choose what the key says")
            layers = sorted(eng.search.DEFAULT_LAYERS)
            rows = eng.search.search(causes[i], root=eng.corpus, limit=len(eng.texts), layers=layers, with_concepts=True)
            rank = {r[1]["id"]: n for n, r in enumerate(rows, 1)}
            text, own = {c: eng.texts[c].decode("utf-8") for c in strong}, X.own_re(case)
            out = {c for c in strong if own.search(text[c]) or M.R.SELFREF_RE.search(text[c].lower())
                   or re.search(r"\b(%s|%s)\b" % (X.WRITER, X.READER), str(json.loads(text[c]).get("author"))) or X.READER_RE.search(M.shown(eng.texts[c]))}
            word = {c["id"]: words[l] for l, c in q["cards"].items()}
            for name, ids, lim in plans:
                # PLAN.md line 15: a choice of a card the plan passes over does not count. It is not replaced by the next card.
                got = next((c for c in strong if rank[c] <= lim and c in ids), None)
                tally[name].append("nothing" if got is None else "passed over" if got in out else word.get(got, "not read"))
            for l, c in q["cards"].items():
                if words[l] == "RELEVANT":
                    print("  %s %-3s rank %2d, %s, %s" % (l, c["kind"], rank[c["id"]], "eligible" if c["id"] in eng.ids else "NOT eligible",
                          "the engine chose it" if q["engine_selected_e1"] and c["id"] == selected else "the engine chose another card" if selected else "the engine chose nothing"))
    print("REPLAY ON THESE 16 (route A needs RELEVANT in %d)" % M.NEED)
    for name, _, _ in plans:
        n = Counter(tally[name])
        print("  %-60s %s" % (name, " ".join("%s=%d" % (w, n[w]) for w in M.WORDS + ("not read", "passed over", "nothing"))))
        print("  %-60s RELEVANT in %s" % ("", " ".join("Q%02d" % i for i, w in enumerate(tally[name], 1) if w == "RELEVANT")))


if __name__ == "__main__":
    main()
