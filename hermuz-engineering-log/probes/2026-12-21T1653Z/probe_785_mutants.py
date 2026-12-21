import ast, shutil, subprocess, sys, tempfile, re
from pathlib import Path
REPO = Path(sys.argv[1])
D = "experience-r05-auto-select"
R, L = D+"/runtime.py", D+"/library_search_receipt.py"
M = [  # (name, file, function, old, new)
 ("neutral", L, "search_receipt", "for r in rows:\n            row_words", "for r in list(rows):\n            row_words"),
 ("auto: drop status", L, "search_receipt", 'if selected is None and r["status"] == ELIGIBLE_STATUS and strength == "MULTI_TOKEN":', 'if selected is None and strength == "MULTI_TOKEN":'),
 ("auto: drop strength", L, "search_receipt", 'if selected is None and r["status"] == ELIGIBLE_STATUS and strength == "MULTI_TOKEN":', 'if selected is None and r["status"] == ELIGIBLE_STATUS:'),
 ("auto: take last", L, "search_receipt", 'if selected is None and r["status"] == ELIGIBLE_STATUS and strength == "MULTI_TOKEN":', 'if r["status"] == ELIGIBLE_STATUS and strength == "MULTI_TOKEN":'),
 ("reason: NO_ELIGIBLE->NO_CANDIDATES", L, "search_receipt", '"NO_CANDIDATES" if not rows else "NO_ELIGIBLE_CANDIDATE"', '"NO_CANDIDATES"'),
 ("tied: drop id!=", L, "search_receipt", 'if selected and c["id"] != selected["id"] and c["score"]', 'if selected and c["score"]'),
 ("tied: drop score==", L, "search_receipt", 'and c["score"] == selected["score"]\n', '\n'),
 ("tied: drop status", L, "search_receipt", 'and c["status"] == ELIGIBLE_STATUS and c["match_strength"] == "MULTI_TOKEN"),', 'and c["match_strength"] == "MULTI_TOKEN"),'),
 ("tied: drop strength", L, "search_receipt", 'and c["status"] == ELIGIBLE_STATUS and c["match_strength"] == "MULTI_TOKEN"),', 'and c["status"] == ELIGIBLE_STATUS),'),
 ("requested_id := selected", L, "search_receipt", '"requested_id":requested,', '"requested_id":(selected["id"] if (auto and selected) else requested),'),
 ("selection on named too", L, "search_receipt", "    if auto:\n        # Only in automatic mode", "    if True:\n        # Only in automatic mode"),
 ("runtime: drop type check", R, "_commit_experience", "(type(requested) is not str or not requested.strip())", "(not requested.strip())"),
 ("runtime: drop strip check", R, "_commit_experience", "(type(requested) is not str or not requested.strip())", "(type(requested) is not str)"),
 ("runtime: blank=auto", R, "_commit_experience", "(requested is not None and (type(requested) is not str or not requested.strip()))", "(bool(requested) and (type(requested) is not str or not requested.strip()))"),
 ("child: drop card key", R, None, "for k in ('experience_query','experience_card') if k in payload", "for k in ('experience_query',) if k in payload"),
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
    s2 = s.replace(old,new); assert s2!=s; p.write_text(s2); compile(s2,str(p),"exec")
    ran,last,par,_ = run(root)
    print(f"{name:38s} in {where:20s} ran={ran} unit={last:28s} parity={par}")
