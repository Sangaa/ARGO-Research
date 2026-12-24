import sys, re, json, tempfile, hashlib
from pathlib import Path
here=sys.argv[1]; lib=sys.argv[2]
sys.path.insert(0, here); sys.argv=[sys.argv[0]]
import measure as M, run_e9 as R
rows=M.sample((R.REPO/R.TABLE).read_text("utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    eng=M.Engine(Path(lib).resolve(), Path(tmp))
    base=[M.picks(eng,t,q) for t,q in rows]
    def variant(name):
        orig_re=M.READER; orig_self=R.SELFREF_RE; orig_own=M.own_re
        if name=="H1": M.READER="NO_SUCH_SEAT_XYZ"
        if name=="H2": R.SELFREF_RE=re.compile(r"(?!x)x")
        if name=="H3": M.own_re=lambda t: re.compile(r"(?!x)x")
        try: return [M.picks(eng,t,q) for t,q in rows]
        except SystemExit as e: return "SystemExit: %s"%e
        finally: M.READER=orig_re; R.SELFREF_RE=orig_self; M.own_re=orig_own
    d=lambda x: hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()[:12]
    for n in ("H1","H2","H3"):
        v=variant(n)
        if isinstance(v,str): print(n, v); continue
        ch=sum(1 for a,b in zip(base,v) if (a["eligible"],a["other"])!=(b["eligible"],b["other"]))
        print(n, "questions whose picks change:", ch)
    cards={c for p in base for c in p["eligible"]+p["other"]}|{p["own_tool"][0] for p in base if p["own_tool"]}
    plain=lambda s: len(re.findall(r"(?<!VERDICT=)CONFIRMED_BOUNDED", s))
    print("H5 unprefixed CONFIRMED_BOUNDED in shown raw text (before mask):", sum(plain(json.dumps({k:json.loads(eng.texts[c]).get(k) for k in M.SHOWN},ensure_ascii=False)) for c in cards))
    print("H6 questions with own-tool card:", sum(bool(p["own_tool"]) for p in base))
    # H4: position of E1 under hash order vs insertion order
    pos=[]
    for (t,q),p in zip(rows,base):
        cs=[("E%d"%(j+1),c) for j,c in enumerate(p["eligible"])]+[("N%d"%(j+1),c) for j,c in enumerate(p["other"])]
        if not cs: continue
        cs2=sorted(cs,key=lambda kc: hashlib.sha256((q+"\n"+kc[1]).encode()).hexdigest())
        pos.append([k for k,_ in cs2].index(cs[0][0]) if cs[0][0].startswith("E") else -1)
    print("H4 under hash order, slot of E1 per question (A=0):", sorted(pos))
