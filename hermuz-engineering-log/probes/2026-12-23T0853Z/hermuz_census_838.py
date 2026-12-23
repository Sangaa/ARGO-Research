"""Delete each entry of the subject's `checks` dict alone (entry = from its key line to the next key or the
closing brace, located inside the function that defines `checks` by ast) and run CLAUDE's harness once."""
import ast,sys,subprocess,re

def parse(stdout):
    """Codex P2 on #839: read RESULT and the tally, count SURVIVED and NOT CAUGHT alike, and refuse a run
    that is UNVERIFIED, has inert mutants, or whose listed uncaught lines disagree with its tally."""
    import re
    res = next((l.strip() for l in stdout.splitlines() if l.startswith("RESULT=")), "RESULT=(none)")
    m = next((re.search(r"(\d+) caught, (\d+) not caught, (\d+) inert, of (\d+)", l) for l in stdout.splitlines()
              if " caught," in l), None)
    unc = [l.split()[0] for l in stdout.splitlines() if "-> SURVIVED" in l or "-> NOT CAUGHT" in l]
    ok = res in ("RESULT=ALL_CAUGHT", "RESULT=GAP") and m is not None and int(m[3]) == 0 and int(m[2]) == len(unc) \
        and int(m[1]) + int(m[2]) == int(m[4])
    tally = m[0] if m else "(no tally)"
    return ok, res, tally, unc
w=sys.argv[1]; p=w+"/reviews-cross-lane/claude_patrol_rate_denominator_20261221.py"
H=w+"/reviews-cross-lane/claude_patrol_rate_denominator_selftest_mutations_20261221.py"
t=open(p).read(); L=t.splitlines(keepends=True)
tree=ast.parse(t)
d=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=="checks" for x in n.targets) and isinstance(n.value,ast.Dict)]
assert len(d)==1, len(d)
D=d[0].value
spans=[]
for k,(key,val) in enumerate(zip(D.keys,D.values)):
    a=key.lineno-1; b=(D.keys[k+1].lineno-1) if k+1<len(D.keys) else val.end_lineno
    spans.append((key.value,a,b))
base=subprocess.run([sys.executable,"-I",H],capture_output=True,text=True,cwd=w)
bok,bres,btal,bunc=parse(base.stdout); print("control", bres, btal, bunc, "VALID" if bok else "INVALID")
if not bok or bres!="RESULT=ALL_CAUGHT": print("CONTROL NOT GREEN; NOT MEASURED"); sys.exit(2)
bad=0
for name,a,b in spans:
    cut="".join(L[:a]+L[b:]); assert cut!=t; compile(cut,p,"exec"); open(p,"w").write(cut)
    r=subprocess.run([sys.executable,"-I",H],capture_output=True,text=True,cwd=w)
    ok,res,tal,unc=parse(r.stdout); bad+=not ok
    print(f"{name[:52]:52s} lines {b-a:2d} | {res} {tal} uncaught {unc} {'VALID' if ok else 'INVALID'}")
    open(p,"w").write(t)
print("restored", open(p).read()==t)
print("INVALID_RUNS", bad); sys.exit(1 if bad else 0)
