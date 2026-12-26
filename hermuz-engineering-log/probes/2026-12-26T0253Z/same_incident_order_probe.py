"""HERMUZ probe on Research #891 head 0db56aab: where the reader puts SAME_INCIDENT, and what the score does with it.
Expectation frozen before the run: every variant either keeps the mark or is refused; none counts as RELEVANT silently.
usage: python3 -I -B same_incident_order_probe.py <Research checkout at the PR head>"""
import sys
sys.argv, root = ["x"], sys.argv[1]
sys.path.insert(0, root + "/experience-r05-e9/relevance-measure-3")
import measure3 as m
key = [{"q": "Q01", "engine_selected_e1": True, "cards": {"Q01-A": {"kind": "E1", "id": "x"}}}]
bad = 0
for t in ["Q01-A SAME_INCIDENT RELEVANT", "Q01-A RELEVANT SAME_INCIDENT", "Q01-A RELEVANT (SAME_INCIDENT)",
          "Q01-A same_incident RELEVANT", "Q01-A SAME-INCIDENT RELEVANT"]:
    try:
        words, same = m.parse_reading(t)
        s = m.score(key, words, same, set())["s_engine_choice_relevant"]
        silent = "SAME" in t.upper().replace("-", "_") and not same and s == 1
        bad += silent
        print("%-36s same=%-9s s=%d %s" % (t, sorted(same), s, "SILENT: mark lost, counted RELEVANT" if silent else "ok"))
    except SystemExit as e:
        print("%-36s REFUSED (%s)" % (t, e))
print("RESULT=%s" % ("MARK_LOST_%d" % bad if bad else "MARK_KEPT_OR_REFUSED"))
