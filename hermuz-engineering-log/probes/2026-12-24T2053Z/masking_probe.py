import sys, re, json, tempfile
from pathlib import Path
here=sys.argv[1]; lib=sys.argv[2]
sys.path.insert(0, here); sys.argv=[sys.argv[0]]
import measure as M, run_e9 as R
rows=M.sample((R.REPO/R.TABLE).read_text("utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    eng=M.Engine(Path(lib).resolve(), Path(tmp))
    got=[M.picks(eng,t,q) for t,q in rows]
    texts=eng.texts; ids=eng.ids
sample=[]; 
for p in got:
    sample += [(c,"E") for c in p["eligible"]] + [(c,"N") for c in p["other"]]
own=[p["own_tool"][0] for p in got if p["own_tool"]][:4]
print("sample cards", len(sample), "+own", len(own))
PAT=re.compile(r"verif\w*|review\w*|ACCEPT\w*|CONFIRM\w*|\bT2\b|eligib\w*|VERDICT|SOURCE_ONLY|UNRESOLVED|BOUNDED|status|independent\w*|witness\w*|مراجع\w*|متحقق\w*|اتراجع", re.I)
from collections import Counter
for grp in ("E","N"):
    cs=[c for c,g in sample if g==grp]; hit=Counter(); ncards=0
    for c in cs:
        s=M.shown(texts[c]); f=PAT.findall(s)
        if f: ncards+=1
        hit.update(w.lower() for w in f)
    print(grp, len(cs), "cards with review-ish words:", ncards, hit.most_common(15))
# WASL author variants among all cards
au=Counter(str(json.loads(texts[c]).get("author"))[:40] for c in texts if re.search(r"wasl|وصل|وَصْل|codex|chatgpt", str(json.loads(texts[c]).get("author")), re.I))
print("WASL-like authors:", au)
# any sample card mentioning WASL in transfer/extractor
print("sample cards whose shown text names WASL/وصل:", sum(bool(re.search(r"WASL|وَصْل|وصل",M.shown(texts[c]))) for c,_ in sample))
print("sample cards whose shown text names any seat:", sum(bool(re.search(r"\b(ARGO|SEMER|MAAT|HORUS|THOTH|HERMUZ|CLAUDE)\b",M.shown(texts[c]))) for c,_ in sample))
# context snippets of masked-leftover in E vs N (no ids)
for c,g in sample:
    s=M.shown(texts[c])
    for m in re.finditer(r".{0,50}(verif\w*|review\w*|CONFIRM\w*|\bT2\b|eligib\w*).{0,40}", s, re.I):
        print(g, "::", m.group(0).replace("\n"," ")[:130])
