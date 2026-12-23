import importlib.util, sys
from pathlib import Path
LIB = Path("/home/claude/argo-library"); HERE = Path(sys.argv[0]).resolve().parent
FIX = LIB / "tests" / "fixture_corpus_R01"
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old = load("old", HERE/"old_search.py")
new = load("new", LIB/"tools"/"search.py")
QS = ["the a of is not an",
      "and the of to a in that it is not",
      "the a instead of is not an itself thing",
      "measured a proxy instead of the thing itself",
      "a music composition is not",
      "the المصادقة",
      "المصادقة"]
print("ATTACK 1: does --layers none reproduce the original engine EXACTLY?")
print(f"{'query':45} {'OLD':>18} {'NEW layers=none':>20}  same?")
for q in QS:
    o=[s for s,_ in old.search(q, root=FIX, limit=10)]
    n=[s for s,_ in new.search(q, root=FIX, limit=10, layers=frozenset())]
    print(f"{q[:44]:45} {str(o):>18} {str(n):>20}  {'YES' if o==n else '*** NO ***'}")
