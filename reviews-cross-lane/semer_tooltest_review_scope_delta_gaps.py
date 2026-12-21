import subprocess,sys,tempfile,json,os
from pathlib import Path
R=Path(__file__).resolve().parents[1]; SRC=(R/"tools/review_scope_delta.py").read_text()
def tool(src):
    d=Path(tempfile.mkdtemp()); f=d/"t.py"; f.write_text(src); return f
orig=tool(SRC)
m02=tool(SRC.replace('    if git(repo, "cat-file", "-t", oid).strip() != b"commit":\n        raise ValueError("object is not a commit: " + oid)\n',''))
m07=tool(SRC.replace('entry[0] not in REGULAR or ',''))
m12=tool(SRC.replace('a.get(p) != b.get(p)','(a.get(p) or (0,0,0))[2] != (b.get(p) or (0,0,0))[2]'))
r=Path(tempfile.mkdtemp())
def g(*a): return subprocess.check_output(["git","-C",str(r),*a],text=True).strip()
g("init","-q"); g("config","user.email","t@e.invalid"); g("config","user.name","t"); g("config","commit.gpgsign","false")
def commit(files):
    for k,v in files.items(): (r/k).write_text(v)
    g("add","-A"); g("commit","-qm","x"); return g("rev-parse","HEAD")
base=commit({"claim.py":"old\n","other.sh":"x\n"})
os.symlink("claim.py",r/"link"); g("add","-A"); g("commit","-qm","l")
rev=commit({"claim.py":"rev\n"})
def run(t,rh,rb,ch,cb,scope):
    a=[sys.executable,"-I","-B",str(t),"--repo",str(r),"--reviewed-head",rh,"--reviewed-base",rb,"--candidate-head",ch,"--candidate-base",cb,"--no-known-dependencies"]
    for s in scope: a+=["--reviewed-path",s]
    p=subprocess.run(a,capture_output=True,text=True); return p.returncode,json.loads(p.stdout)["status"]
tree=g("rev-parse",rev+"^{tree}")
print("tree-as-head orig",run(orig,tree,base,rev,base,["claim.py"]),"m02",run(m02,tree,base,rev,base,["claim.py"]))
print("symlink scope orig",run(orig,rev,base,rev,base,["link"]),"m07",run(m07,rev,base,rev,base,["link"]))
g("update-index","--chmod=+x","other.sh"); g("commit","-qm","mode outside"); mo=g("rev-parse","HEAD")
print("mode-outside orig",run(orig,rev,base,mo,rev,["claim.py"]),"m12",run(m12,rev,base,mo,rev,["claim.py"]))
