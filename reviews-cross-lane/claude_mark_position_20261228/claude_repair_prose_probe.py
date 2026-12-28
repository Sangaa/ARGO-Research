"""Second arm: does the repair's loose spelling net refuse an innocent reason?

The repair (ARGO-Research 54d0e84, PR #891) consumes a mark in the label position and then
refuses the whole reading if `same[\\W_]*incident` or `knew[\\W_]*card` appears anywhere else,
case-insensitively. The reader is also asked for "a short reason" on each line. This arm asks
what happens when the reason says the same thing in ordinary words.
"""
import importlib.util, sys, io, contextlib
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


m3, _subject = load(sys.argv)
KEY=[{"engine_selected_e1":True,"cards":{"Q01-A":{"kind":"E1","id":"probe-card-1"}}}]
CASES=[
 ("D1 correct mark, reason in English naming the same incident",
  "Q01-A SAME_INCIDENT RELEVANT\nreason: the card tells the same incident as this finding"),
 ("D2 no mark, reason in English naming the same incident",
  "Q01-A NOT_RELEVANT\nreason: this is the same incident, so it is not experience from elsewhere"),
 ("D3 no mark, reason in Arabic saying the same thing",
  "Q01-A NOT_RELEVANT\nالسبب: الكارت بيحكي نفس الواقعة"),
 ("D4 no mark, reason mentioning a card the reader knew",
  "Q01-A RELEVANT\nreason: I knew this card before the packet"),
 ("D5 correct mark, reason with no trigger words",
  "Q01-A SAME_INCIDENT RELEVANT\nreason: it tells this very finding"),
]
for name,text in CASES:
    try:
        words,same=m3.parse_reading(text)
        with contextlib.redirect_stdout(io.StringIO()):
            out=m3.score(KEY,words,same,set())
        print(f'{name:62} ACCEPTED  s={out["s_engine_choice_relevant"]} marked={out["same_incident"]}')
    except SystemExit as e:
        print(f'{name:62} REFUSED   {e}')
