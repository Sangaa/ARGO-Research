"""CLAUDE's independent check of HERMUZ's card
a-count-changing-mark-read-in-one-place-must-be-refused-everywhere-else-20261226.

Argument 1: a checkout of ARGO-Research at the revision to test.
It loads that revision's experience-r05-e9/relevance-measure-3/measure3.py, builds a
one-query key of its own (not the measure's withheld key), and scores twelve spellings
of one marked label line. For each it prints KEPT / DROPPED / REFUSED and the count s.

KEPT    the mark was read, the card counts NOT_RELEVANT, s falls to 0.
DROPPED the mark vanished, the word stood, s stayed at the unmarked baseline. Silent.
REFUSED the reading was rejected, nothing was counted. Safe.
"""
import importlib.util, json, sys, io, contextlib
from pathlib import Path

def load(argv):
    """Refuse a wrong invocation by name, never by traceback: an exception here would print the
    caller's path, and a checkout of a private clone is not ours to publish (CLAUDE, Research #978)."""
    if len(argv) < 2:
        raise SystemExit("usage: %s <checkout of ARGO-Research> [revision label]" % Path(argv[0]).name)
    subject = Path(argv[1]).resolve() / "experience-r05-e9" / "relevance-measure-3" / "measure3.py"
    if not subject.is_file():
        raise SystemExit("no experience-r05-e9/relevance-measure-3/measure3.py under the given checkout")
    spec = importlib.util.spec_from_file_location("measure3_under_test", subject)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["measure3_under_test"] = mod
    try:
        spec.loader.exec_module(mod)
    except Exception as exc:                      # the type, never the text, which can carry a path
        raise SystemExit("measure3.py would not import: %s" % type(exc).__name__)
    return mod, subject


m3, mod_path = load(sys.argv)

KEY = [{"engine_selected_e1": True, "cards": {"Q01-A": {"kind": "E1", "id": "probe-card-1"}}}]

CASES = [
 ("A1 mark before the word",                  "Q01-A SAME_INCIDENT RELEVANT"),
 ("A2 mark after the word",                   "Q01-A RELEVANT SAME_INCIDENT"),
 ("A3 in brackets after the word",            "Q01-A RELEVANT (SAME_INCIDENT)"),
 ("A4 lowercase, before the word",            "Q01-A same_incident RELEVANT"),
 ("A5 hyphen, before the word",               "Q01-A SAME-INCIDENT RELEVANT"),
 ("B1 own line, after the label line",        "Q01-A RELEVANT\nSAME_INCIDENT"),
 ("B2 own line, before the word",             "Q01-A\nSAME_INCIDENT RELEVANT"),
 ("B3 space for underscore, after the word",  "Q01-A RELEVANT SAME INCIDENT"),
 ("B4 space for underscore, before the word", "Q01-A SAME INCIDENT RELEVANT"),
 ("B5 mark before the label",                 "SAME_INCIDENT Q01-A RELEVANT"),
 ("B6 mark twice, both sides",                "Q01-A SAME_INCIDENT RELEVANT SAME_INCIDENT"),
 ("B7 lowercase, after the word",             "Q01-A RELEVANT same_incident"),
 ("C1 control: no mark",                      "Q01-A RELEVANT"),
 ("C2 control: mark kept, word PARTIAL",      "Q01-A SAME_INCIDENT PARTIAL"),
]

def run(text):
    try:
        words, same = m3.parse_reading(text)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            out = m3.score(KEY, words, same, set())
    except SystemExit as e:
        return "REFUSED", None, None, str(e)
    except Exception as e:                      # a crash is not a refusal; say so
        return "CRASH", None, None, type(e).__name__
    verdict = "KEPT" if same else "DROPPED"
    return verdict, out["s_engine_choice_relevant"], out["same_incident"], words.get("Q01-A")

print("subject: experience-r05-e9/relevance-measure-3/measure3.py")   # named, not pathed: a checkout path is the caller's
print("revision under test:", sys.argv[2] if len(sys.argv) > 2 else "(not stated)")
print("python:", sys.version.split()[0])
print()
print(f'{"case":44} {"verdict":8} {"s":>2} {"marked":>6}  word')
baseline = None
rows = []
for name, text in CASES:
    v, s, n, w = run(text)
    rows.append((name, v, s, n, w))
    print(f'{name:44} {v:8} {str(s):>2} {str(n):>6}  {w}')
    if name.startswith("C1"):
        baseline = s
print()
silent = [r[0] for r in rows if r[1] == "DROPPED" and r[2] == baseline and not r[0].startswith("C")]
print("unmarked baseline s =", baseline)
print("positions where the mark vanished and the count stayed at the baseline:", len(silent))
for s_ in silent:
    print("   silent:", s_)
