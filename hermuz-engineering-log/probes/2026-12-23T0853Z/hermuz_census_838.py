"""Delete each entry of the subject's `checks` dict alone (entry = from its key line to the next key or the
closing brace, located inside the function that defines `checks` by ast) and run CLAUDE's harness once."""
import ast,sys,subprocess,re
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
print("control", [x for x in base.stdout.splitlines() if " caught," in x])
for name,a,b in spans:
    cut="".join(L[:a]+L[b:]); assert cut!=t; compile(cut,p,"exec"); open(p,"w").write(cut)
    r=subprocess.run([sys.executable,"-I",H],capture_output=True,text=True,cwd=w)
    tal=[x.strip() for x in r.stdout.splitlines() if " caught," in x]; sv=[x.split()[0] for x in r.stdout.splitlines() if "SURVIVED" in x]
    print(f"{name[:52]:52s} lines {b-a:2d} | {tal} survivors {sv}")
    open(p,"w").write(t)
print("restored", open(p).read()==t)
