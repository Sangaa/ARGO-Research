import sys, re, json, tempfile
from pathlib import Path
here=sys.argv[1]; lib=sys.argv[2]
sys.path.insert(0, here); sys.argv=[sys.argv[0]]
import measure as M, run_e9 as R
rows=M.sample((R.REPO/R.TABLE).read_text("utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    eng=M.Engine(Path(lib).resolve(), Path(tmp))
    got=[M.picks(eng,t,q) for t,q in rows]
sample=[(c,"E") for p in got for c in p["eligible"]]+[(c,"N") for p in got for c in p["other"]]
own=[p["own_tool"][0] for p in got if p["own_tool"]][:4]
allc=[c for c,_ in sample]+own
print("distinct", len(set(allc)), "of", len(allc))
print("author has Codex/Assistant/ChatGPT:", sum(bool(re.search(r"codex|assistant|chatgpt",str(json.loads(eng.texts[c]).get("author")),re.I)) for c in set(allc)))
P=re.compile(r"unreviewed|not reviewed|author-verified|this card (?:is|was|stays)|promoted|T2 |second review|two reviews", re.I)
for g in "EN":
    cs=[c for c,x in sample if x==g]
    print(g, "self-status phrases in shown text:", sum(bool(P.search(M.shown(eng.texts[c]))) for c in cs), "/", len(cs))
for c,g in sample:
    for m in P.finditer(M.shown(eng.texts[c])):
        s=M.shown(eng.texts[c]); i=m.start(); print(g,"::",s[max(0,i-60):i+60].replace("\n"," "))
# duplicates across questions: same card shown twice? E vs N counts
from collections import Counter
print("cards repeated across questions:", sum(v>1 for v in Counter(allc).values()))
# s ceiling check: selected == E1
print("selected==E1 count", sum(1 for p in got if p["selected"] and p["eligible"] and p["selected"]==p["eligible"][0]))
for c in set(allc):
    a=str(json.loads(eng.texts[c]).get("author"))
    if re.search(r"codex|assistant|chatgpt",a,re.I): print("AUTHOR::", a[:200])
