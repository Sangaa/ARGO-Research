import ast,shutil,subprocess,sys,tempfile,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]; SRC=(R/"tools/review_scope_delta.py").read_text()
tree=ast.parse(SRC)
def span(fn):
    for n in ast.walk(tree):
        if isinstance(n,ast.FunctionDef) and n.name==fn: return n.lineno,n.end_lineno
    raise KeyError(fn)
M=[
("M01","commit_tree",'    if not isinstance(oid, str) or not OID.fullmatch(oid):\n        raise ValueError("expected a full lowercase commit OID, not a ref or prefix")\n',''),
("M02","commit_tree",'    if git(repo, "cat-file", "-t", oid).strip() != b"commit":\n        raise ValueError("object is not a commit: " + oid)\n',''),
("M03","commit_tree",'        if name in result:\n            raise ValueError("duplicate path: " + name)\n',''),
("M04","compare",'        git(repo, "merge-base", "--is-ancestor", base, head)\n','        pass\n'),
("M05","compare",'    if not reviewed_paths or len(set(reviewed_paths)) != len(reviewed_paths):\n','    if False:\n'),
("M06","compare",'    if len(set(dependencies)) != len(dependencies) or set(reviewed_paths) & set(dependencies):\n','    if False:\n'),
("M07","compare",'entry[0] not in REGULAR or ',''),
("M08","compare",' or entry[1] != "blob"',''),
("M09","compare",'changed_dependencies = sorted(p for p in dependencies if old[p] != new.get(p))','changed_dependencies = []'),
("M10","compare",'outside = sorted(set(candidate_delta) - scope)','outside = []'),
("M11","compare",'if changed_scope or changed_dependencies or outside','if changed_scope or changed_dependencies'),
("M12","delta",'a.get(p) != b.get(p)','(a.get(p) or (0,0,0))[2] != (b.get(p) or (0,0,0))[2]'),
("M13","main",'return 1 if result["status"] == "DELTA_REVIEW_NEEDED" else 0','return 0'),
("M14","git",'"--no-replace-objects", ',''),
("M15","compare",'changed_scope = sorted(p for p in scope if old[p] != new.get(p))','changed_scope = sorted(p for p in scope if old[p][2] != new.get(p, (0,0,0))[2])'),
("M16","compare",'"base_delta_paths": delta(oldbase, newbase)','"base_delta_paths": []'),
]
res=[]
for mid,fn,a,b in M:
    lo,hi=span(fn); lines=SRC.splitlines(keepends=True)
    body="".join(lines[lo-1:hi])
    assert body.count(a)==1,(mid,body.count(a))
    new="".join(lines[:lo-1])+body.replace(a,b)+"".join(lines[hi:])
    assert new!=SRC
    d=Path(tempfile.mkdtemp()); (d/"tools").mkdir(); (d/"tests").mkdir()
    (d/"tools/review_scope_delta.py").write_text(new)
    shutil.copy(R/"tests/test_review_scope_delta.py",d/"tests/")
    took=(d/"tools/review_scope_delta.py").read_text()!=SRC
    p=subprocess.run([sys.executable,"-I","-B",str(d/"tests/test_review_scope_delta.py")],capture_output=True,text=True)
    res.append((mid,fn,took,p.returncode,"CAUGHT" if p.returncode else "SURVIVED"))
    shutil.rmtree(d)
for r in res: print(*r)
