"""HERMUZ probe on Research #891 head 54d0e843: can a mark in its place reach a card it was not written for, or vanish?
Expectation frozen before the run: every variant either gives the mark to the card on its own line or is refused.
usage: python3 -I -B mark_line_probe.py <Research checkout at the PR head>"""
import sys
sys.argv, root = ["x"], sys.argv[1]
sys.path.insert(0, root + "/experience-r05-e9/relevance-measure-3")
import measure3 as m
key = [{"q": "Q01", "engine_selected_e1": True, "cards": {"Q01-A": {"kind": "E1", "id": "x"}, "Q01-B": {"kind": "E2", "id": "y"}}}]
cases = [  # (text, expected SAME_INCIDENT set or "REFUSED")
 ("Q01-A SAME_INCIDENT RELEVANT\nQ01-B RELEVANT", {"Q01-A"}),
 ("Q01-A SAME_INCIDENT\nQ01-B RELEVANT", "REFUSED"),                 # mark with no word: must not reach Q01-B
 ("Q01-A SAME_INCIDENT\n\nRELEVANT\nQ01-B RELEVANT", "REFUSED_OR_A"),
 ("Q01-A RELEVANT\nQ01-B SAME_INCIDENT KNEW_CARD RELEVANT", {"Q01-B"}),
 ("Q01-A SAME_INCIDENT RELEVANT\nQ01-A RELEVANT\nQ01-B RELEVANT", "REFUSED"),   # same label twice
 ("| Q01-A | SAME_INCIDENT | RELEVANT |\n| Q01-B | | RELEVANT |", {"Q01-A"}),
 ("Q01-A, Q01-B SAME_INCIDENT RELEVANT", "REFUSED"),                  # one mark, two labels
 ("Q01-A SAME_INCIDENT RELEVANT — reason: SAMEINCIDENT", "REFUSED"),
 ("Q01-A RELEVANT\nQ01-B RELEVANT\n\nP.S. nothing was the same incident", "REFUSED"),  # prose: refused whole reading (cost, not leak)
]
bad = 0
for t, want in cases:
    try:
        words, same = m.parse_reading(t)
        r = m.score(key, words, same, set())
        got = same
    except SystemExit as e:
        got = "REFUSED"
    ok = got == want or (want == "REFUSED_OR_A" and got in ("REFUSED", {"Q01-A"}))
    bad += not ok
    print("%-62r got=%-10s want=%-12s %s" % (t, sorted(got) if isinstance(got, set) else got, sorted(want) if isinstance(want, set) else want, "ok" if ok else "MISMATCH"))
print("RESULT=%s" % ("MISMATCH_%d" % bad if bad else "ALL_AS_FROZEN"))
