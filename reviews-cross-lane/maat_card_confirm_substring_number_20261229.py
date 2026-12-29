import ast, sys, subprocess, os
src = open("subj.py").read(); tree = ast.parse(src)
def find_print(prefix):
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print":
            seg = ast.get_source_segment(src, n)
            if prefix in seg: return n, seg
    raise SystemExit("not found " + prefix)
muts = {}
n, seg = find_print("three repositories together:")
muts["M_tot10"] = (seg, seg.replace("{tot}", "{tot*10}"))
n, seg = find_print('"   window total:"')
muts["M_win10"] = (seg, seg.replace('totals["Sangaa/ARGO-Research"])', 'totals["Sangaa/ARGO-Research"]*10)'))
muts["M_win_plus1"] = (seg, seg.replace('totals["Sangaa/ARGO-Research"])', 'totals["Sangaa/ARGO-Research"]+1)'))
def run(code, name):
    open(f"{name}.py", "w").write(code)
    p = subprocess.run([sys.executable, "-I", "-B", "-c", f"import sys; sys.path.insert(0,'.'); import {name} as m; sys.exit(0 if m.selftest() else 1)"], capture_output=True, text=True)
    last = [l for l in p.stdout.splitlines() if "SELFTEST=" in l]
    return p.returncode, last, p.stdout
rc, last, _ = run(src, "base"); print("base", rc, last)
for k, (a, b) in muts.items():
    assert a != b and src.count(a) == 1
    m = src.replace(a, b); ast.parse(m)
    rc, last, out = run(m, k.lower())
    shows = [l.strip() for l in out.splitlines() if "window total" in l or "together" in l]
    print(k, "parses=1 changed=1", rc, last, shows[:2])
