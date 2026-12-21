import ast, shutil, subprocess, sys, tempfile, re
from pathlib import Path
REPO = Path(sys.argv[1])
D = "experience-r05-auto-select"
R, L = D+"/runtime.py", D+"/library_search_receipt.py"
M = [
 ("selection on named (no crash)", L, "search_receipt", 'selected = next((r for r in rows if r["id"]==requested), None)\n        rejected', 'selected = next((r for r in rows if r["id"]==requested), None); considered = []\n        rejected'),
]
def func_of(src, line):
    best=None
    for n in ast.walk(ast.parse(src)):
        if isinstance(n,(ast.FunctionDef,)) and n.lineno<=line<=n.end_lineno:
            if best is None or n.lineno>best.lineno: best=n
    return best.name if best else None
def run(root):
    lay = Path(tempfile.mkdtemp())
    for d in ["experience-r05","experience-r05-receipt-delta",D]:
        shutil.copytree(root/d, lay, dirs_exist_ok=True)
    a = subprocess.run([sys.executable,"-B","-m","unittest","discover"],cwd=lay,capture_output=True,text=True,timeout=600)
    b = subprocess.run([sys.executable,"-I","-B",str(root/"tests/test_e9_auto_select_parity.py")],capture_output=True,text=True,timeout=600)
    ran = re.search(r"Ran (\d+)", a.stderr); last=a.stderr.strip().splitlines()[-1]
    return (ran.group(1) if ran else "?"), last, b.stderr.strip().splitlines()[-1], ("Traceback" in a.stderr and "Error:" in a.stderr)
for name,f,fn,old,new in M:
    root = Path(tempfile.mkdtemp())/"r"
    shutil.copytree(REPO/"experience-r05", root/"experience-r05"); shutil.copytree(REPO/"experience-r05-receipt-delta", root/"experience-r05-receipt-delta")
    shutil.copytree(REPO/D, root/D); shutil.copytree(REPO/"tests", root/"tests")
    p = root/f; s = p.read_text()
    assert s.count(old)==1, (name, s.count(old))
    line = s[:s.index(old)].count("\n")+1
    where = func_of(s,line)
    if fn: assert where==fn, (name, where)
    s2 = s.replace(old,new); assert s2!=s
    if "no crash" in name:
        o2="    if auto:\n        # Only in automatic mode"; assert s2.count(o2)==1; s2=s2.replace(o2,"    if True:\n        # Only in automatic mode")
    p.write_text(s2); compile(s2,str(p),"exec")
    ran,last,par,_ = run(root)
    print(f"{name:38s} in {where:20s} ran={ran} unit={last:28s} parity={par}")

