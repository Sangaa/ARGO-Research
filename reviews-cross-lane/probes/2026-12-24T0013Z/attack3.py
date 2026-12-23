import importlib.util, sys, itertools
from pathlib import Path
HERE = Path(sys.argv[0]).resolve().parent
LIB = Path("/home/claude/argo-library")
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
new = load("new", LIB/"tools"/"search.py")
old = load("old", HERE/"old_search.py")
TARGET = {
 "the a of is not an": [13,11,9],
 "and the of to a in that it is not": [17,13,10],
 "the a instead of is not an itself thing": [14,11,11],
 "measured a proxy instead of the thing itself": [10,9,8],
}
roots = {"fixture": LIB/"tests"/"fixture_corpus_R01",
         "live_b61075c": HERE/"corpus_b61075c",
         "live_41e726d": HERE/"corpus_41e726d"}
ALL=("norm","article","stop","content","alias")
print("ATTACK 3: can ANY layer subset x corpus reproduce the card's four triples?")
hits=0; tried=0
for rname, root in roots.items():
    for r in range(len(ALL)+1):
        for combo in itertools.combinations(ALL, r):
            tried+=1
            ok=True
            for q,want in TARGET.items():
                got=[s for s,_ in new.search(q, root=root, limit=10, layers=frozenset(combo))]
                if got[:len(want)]!=want: ok=False; break
            if ok:
                hits+=1; print(f"  REPRODUCES: corpus={rname} layers={combo}")
print(f"  combinations tried: {tried}; exact reproductions: {hits}")
# how far off, per query, on the fixture with layers=none
print("\n  per-query delta, fixture + layers=none (= the original engine):")
for q,want in TARGET.items():
    got=[s for s,_ in old.search(q, root=roots['fixture'], limit=10)]
    print(f"   card={str(want):14} measured={str(got):14} delta={[g-w for g,w in zip(got,want)]}  {q[:40]!r}")
