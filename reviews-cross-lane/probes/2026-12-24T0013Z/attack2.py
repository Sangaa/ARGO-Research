import importlib.util, sys
from pathlib import Path
HERE = Path(sys.argv[0]).resolve().parent
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old = load("old", HERE/"old_search.py")
CARD = {
 "the a of is not an": [13,11,9],
 "and the of to a in that it is not": [17,13,10],
 "the a instead of is not an itself thing": [14,11,11],
 "measured a proxy instead of the thing itself": [10,9,8],
 "a music composition is not": [8],
}
corpora = {
  "fixture_corpus_R01 (3)": Path("/home/claude/argo-library/tests/fixture_corpus_R01"),
  "live @b61075c (8)":      HERE/"corpus_b61075c",
  "live @41e726d (5)":      HERE/"corpus_41e726d",
}
print("ATTACK 2: which corpus reproduces the CARD's published numbers?\n")
for name, root in corpora.items():
    print(f"--- {name}")
    for q, want in CARD.items():
        got=[s for s,_ in old.search(q, root=root, limit=10)]
        head = got[:len(want)]
        mark = "MATCH" if head==want else ("top-only MATCH" if want==[8] and got[:1]==[8] else "no")
        print(f"   {q[:44]:45} card={str(want):16} got={str(got[:4]):18} {mark}")
    print()
