#!/usr/bin/env python3
"""ARGO, 2026-12-27 -- author's recheck of the Library card
`a-seat-name-probe-over-a-whole-card-counts-the-extractor-as-a-verifier-20261222`
after CLAUDE's independent check (CLAUDE_REV_ARGO_CARD_SEAT_NAME_PROBE_2026-12-27.md).

Part 1: does any of 500 readings of the card's prose give its four published counts?
        This is a search made AFTER seeing the target numbers, so a hit would be weak evidence.
Part 2: leave one field out of the whole-card probe, with and without the repository name.

Uses the card reader and the pinned seat parser from CLAUDE's script beside this file.
usage: python3 -I <this file> <ARGO-Library clone with full history>
exit 0 ran; anything else: not measured.
"""
import importlib.util, itertools, os, platform, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "claude_probe", os.path.join(HERE, "claude_card_seat_name_probe_20261227.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

if len(sys.argv) != 2:
    raise SystemExit("INPUT_REFUSED: need the Library clone ; NOT MEASURED")
er = P.load_routes(os.path.dirname(HERE), P.ROUTES_BLOB)
cards = P.cards_at(os.path.abspath(sys.argv[1]), P.PIN_DEFAULT)
GROUPS = [[c for c in cards.values() if c["status"] == st and not (c.get("verifier") or "").strip()]
          for st in ("VERIFIED_BOUNDED", "SOURCE_ONLY")]
F4 = ("problem", "failure", "correction", "limits")
ALL = ("mechanisms", "problem", "failure", "correction", "transfer", "limits", "source",
       "status", "extractor", "verifier", "supersedes")
print(platform.python_implementation(), platform.python_version(), "|", platform.system(), platform.machine(),
      "| seat parser blob", P.ROUTES_BLOB)
print("pin", P.PIN_DEFAULT, "| no verifier: VB %d, SO %d" % tuple(map(len, GROUPS)))

S = list(er.SEATS)
seatsets = {"nine": S, "nine+TOTO": S + ["TOTO"], "no ZIRYAB": [s for s in S if s != "ZIRYAB"],
            "no ARGO": [s for s in S if s != "ARGO"],
            "no ZIRYAB, no MAAT": [s for s in S if s not in ("ZIRYAB", "MAAT")]}
w = "|".join(P.WORDS)
words = {"substring, any case": re.compile(w, re.I), "substring, lower case": re.compile(w),
         "word start": re.compile(r"\b(?:" + w + ")", re.I),
         "whole word": re.compile(r"\b(?:" + w + r")\b", re.I),
         "with re-run": re.compile(w.replace("rerun", "re-?run"), re.I)}
seat_match = {
    "word, any case": lambda t, ss: {s for s in ss if re.search(r"\b" + s + r"\b", t, re.I)},
    "word, upper case": lambda t, ss: {s for s in ss if re.search(r"\b" + s + r"\b", t)},
    "substring, any case": lambda t, ss: {s for s in ss if s in t.upper()},
    "substring, upper case": lambda t, ss: {s for s in ss if s in t},
    "word, not next to a hyphen": lambda t, ss: {
        s for s in ss if re.search(r"(?<![\w/-])" + s + r"(?![\w-])", t)}}


def first(a, ss):
    m = [(a.upper().find(s), s) for s in ss if s in a.upper()]
    return {min(m)[1]} if m else set()


author_match = {"parser": lambda a, ss: er.seats(a),
                "substring": lambda a, ss: {s for s in ss if s in a.upper()},
                "word, upper case": lambda a, ss: {s for s in ss if re.search(r"\b" + s + r"\b", a)},
                "first seat only": first}
TARGET = (49, 107, 24, 36)   # all fields VB, SO; four fields VB, SO, as the card published them
rows = []
for sn, wn, mn, an in itertools.product(seatsets, words, seat_match, author_match):
    r = tuple(sum(1 for c in g if words[wn].search(P.text_of(c, F))
                  and seat_match[mn](P.text_of(c, F), seatsets[sn])
                  - author_match[an](c["author"], seatsets[sn]))
              for F in (ALL, F4) for g in GROUPS)
    rows.append((sum(abs(x - y) for x, y in zip(r, TARGET)), r, sn, wn, mn, an))
rows.sort(key=lambda x: x[0])
print("\nPart 1. readings tried:", len(rows), "| target", TARGET)
print("all four counts match:", sum(r[0] == 0 for r in rows))
print("all-fields pair 49/107 matches:", sum(r[1][:2] == TARGET[:2] for r in rows))
print("four-fields pair 24/36 matches:", sum(r[1][2:] == TARGET[2:] for r in rows))
print("closest (sum of absolute differences):", rows[0])

REPO = re.compile(r"(?i)Sangaa/ARGO-\w+")


def fires(c, fields, mask):
    t = P.text_of(c, fields)
    if mask:
        t = REPO.sub(" ", t)
    return any(x in t.lower() for x in P.WORDS) and bool(er.seats(t, raw=True) - er.seats(c["author"]))


print("\nPart 2. leave one field out (VB of %d, SO of %d)" % tuple(map(len, GROUPS)))
print("%-26s %-12s %s" % ("fields", "as written", "repository name blanked"))
arms = [("all fields", ALL)] + [("all but " + k, tuple(f for f in ALL if f != k))
                                for k in ("source", "extractor", "transfer", "mechanisms")]
for name, fields in arms + [("four fields", F4)]:
    print("%-26s %-12s %s" % (name, *("%d / %d" % tuple(sum(fires(c, fields, m) for c in g)
                                                        for g in GROUPS) for m in (False, True))))
