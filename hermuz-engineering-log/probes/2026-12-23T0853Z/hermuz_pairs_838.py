"""Pairs of the five checks whose single deletion left no survivor (hermuz_census_838.log): delete both
(ast spans in the subject's `checks` dict) and run CLAUDE's harness once. Arg: worktree at a5160e2."""
import ast,sys,subprocess,itertools
w=sys.argv[1]; p=w+"/reviews-cross-lane/claude_patrol_rate_denominator_20261221.py"
H=w+"/reviews-cross-lane/claude_patrol_rate_denominator_selftest_mutations_20261221.py"
t=open(p).read(); L=t.splitlines(keepends=True)
D=[n for n in ast.walk(ast.parse(t)) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Dict) and any(isinstance(x,ast.Name) and x.id=="checks" for x in n.targets)][0].value
sp={}
for k,(key,val) in enumerate(zip(D.keys,D.values)):
    sp[key.value]=(key.lineno-1,(D.keys[k+1].lineno-1) if k+1<len(D.keys) else val.end_lineno)
free=["no comment body in the log","edited-in #931 comment not counted","the numerator is window- and prefix-bound","the rate divides that bound numerator","the window total and its first merge are bound"]
for x,y in itertools.combinations(free,2):
    drop=set(range(*sp[x]))|set(range(*sp[y])); cut="".join(l for i,l in enumerate(L) if i not in drop)
    assert cut!=t; compile(cut,p,"exec"); open(p,"w").write(cut)
    r=subprocess.run([sys.executable,"-I",H],capture_output=True,text=True,cwd=w)
    sv=[s.split()[0] for s in r.stdout.splitlines() if "SURVIVED" in s]
    print(f"{x[:28]:28s} + {y[:28]:28s} -> survivors {sv}")
    open(p,"w").write(t)
print("restored", open(p).read()==t)
