"""Pairs of the five checks whose single deletion left no survivor (hermuz_census_838.log): delete both
(ast spans in the subject's `checks` dict) and run CLAUDE's harness once. Arg: worktree at a5160e2."""
import ast,sys,subprocess,itertools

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
D=[n for n in ast.walk(ast.parse(t)) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Dict) and any(isinstance(x,ast.Name) and x.id=="checks" for x in n.targets)][0].value
sp={}
for k,(key,val) in enumerate(zip(D.keys,D.values)):
    sp[key.value]=(key.lineno-1,(D.keys[k+1].lineno-1) if k+1<len(D.keys) else val.end_lineno)
base=subprocess.run([sys.executable,"-I",H],capture_output=True,text=True,cwd=w)
bok,bres,btal,bunc=parse(base.stdout); print("control", bres, btal, bunc, "VALID" if bok else "INVALID")
if not bok or bres!="RESULT=ALL_CAUGHT": print("CONTROL NOT GREEN; NOT MEASURED"); sys.exit(2)
bad=0
free=["no comment body in the log","edited-in #931 comment not counted","the numerator is window- and prefix-bound","the rate divides that bound numerator","the window total and its first merge are bound"]
for x,y in itertools.combinations(free,2):
    drop=set(range(*sp[x]))|set(range(*sp[y])); cut="".join(l for i,l in enumerate(L) if i not in drop)
    assert cut!=t; compile(cut,p,"exec"); open(p,"w").write(cut)
    r=subprocess.run([sys.executable,"-I",H],capture_output=True,text=True,cwd=w)
    ok,res,tal,unc=parse(r.stdout); bad+=not ok
    print(f"{x[:28]:28s} + {y[:28]:28s} -> {res} uncaught {unc} {'VALID' if ok else 'INVALID'}")
    open(p,"w").write(t)
print("restored", open(p).read()==t)
print("INVALID_RUNS", bad); sys.exit(1 if bad else 0)
