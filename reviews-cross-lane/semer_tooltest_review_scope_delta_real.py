import json,subprocess,sys
import os; R=os.environ.get("RESEARCH_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T=R+"/tools/review_scope_delta.py"
def g(*a): return subprocess.run(["git","-C",R,*a],check=True,capture_output=True,text=True).stdout
def tree(c):
    out={}
    for e in g("ls-tree","-r","--full-tree",c).splitlines():
        meta,p=e.split("\t",1); m,k,b=meta.split(); out[p]=(m,k,b)
    return out
rows=[]
merges=[l.split() for l in g("log","--merges","--format=%H %P","-25","origin/main").splitlines()]
for M,P1,P2 in merges:
    mb=g("merge-base",P1,P2).strip()
    tP2,tM,tP1,tmb=tree(P2),tree(M),tree(P1),tree(mb)
    for label,rh in (("final",P2),("stale",None)):
        if label=="stale":
            par=g("rev-parse",P2+"^").strip()
            if subprocess.run(["git","-C",R,"merge-base","--is-ancestor",mb,par]).returncode or par==mb: continue
            rh=par
        trh=tree(rh)
        scope=sorted(p for p in set(trh)|set(tmb) if trh.get(p)!=tmb.get(p) and p in trh and trh[p][0] in("100644","100755"))
        if not scope: continue
        cand=sorted(p for p in set(tM)|set(tP1) if tM.get(p)!=tP1.get(p))
        exp="SCOPED_IDENTITY_ONLY" if (set(cand)<=set(scope) and all(trh[p]==tM.get(p) for p in scope)) else "DELTA_REVIEW_NEEDED"
        args=[sys.executable,"-I","-B",T,"--repo",R,"--reviewed-head",rh,"--reviewed-base",mb,"--candidate-head",M,"--candidate-base",P1,"--no-known-dependencies"]
        for p in scope: args+=["--reviewed-path",p]
        pr=subprocess.run(args,capture_output=True,text=True)
        out=json.loads(pr.stdout); rc=pr.returncode
        ok=(out["status"]==exp and rc=={"SCOPED_IDENTITY_ONLY":0,"DELTA_REVIEW_NEEDED":1}[exp])
        rows.append(dict(merge=M[:10],case=label,scope=len(scope),expected=exp,got=out["status"],rc=rc,agree=ok,
            changed=out.get("changed_reviewed_paths"),outside=out.get("candidate_delta_outside_review_scope")))
for r in rows: print(json.dumps(r,ensure_ascii=False))
print("TOTAL",len(rows),"AGREE",sum(r["agree"] for r in rows))
