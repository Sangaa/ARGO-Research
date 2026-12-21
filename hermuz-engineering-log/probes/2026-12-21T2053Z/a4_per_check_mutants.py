import sys, subprocess, re, os, ast, tempfile
src = open(sys.argv[1], encoding="utf-8").read()
# offline: drop the live main() that runs after the selftest
assert src.count("    print()\n    main()") == 1
src = src.replace("    print()\n    main()", "    pass")
P = "print(f\"      {c['created_at']}  id={c['id']}  {classify(c['body'])}\")"
M = {
 "M1 body appended to marker line": (P, P[:-2] + " {c['body']}\")"),
 "M2 #931 scan lower bound dropped": ("           if in_window(c)]", "           if c[\"created_at\"] < W1]"),
 "M3 CLAUDE scan lower bound dropped": ("if in_window(c) and \"TASK_ID=CLAUDE-\"", "if c[\"created_at\"] < W1 and \"TASK_ID=CLAUDE-\""),
 "M4 class dropped from marker line": (P, P.replace("{classify(c['body'])}", "-")),
 "M5 #931 count printed x10": ("KOP #931: {len(pts)}", "KOP #931: {len(pts)*10}"),
 "M6 CLAUDE count printed x10": ("three repositories: {len(claude)}", "three repositories: {len(claude)*10}"),
 "M7 window total printed x10": ("print(\"   window total:\", totals[\"Sangaa/ARGO-Research\"])", "print(\"   window total:\", totals[\"Sangaa/ARGO-Research\"]*10)"),
 "M8 numerator printed x10": ("three repositories together: {tot}", "three repositories together: {tot*10}"),
}
d = tempfile.mkdtemp()
def run(code, name):
    p = os.path.join(d, name); open(p, "w", encoding="utf-8").write(code)
    r = subprocess.run([sys.executable, "-I", "-B", p], capture_output=True, text=True, cwd=d, timeout=60)
    out = r.stdout
    line = next((l for l in out.splitlines() if "A4 main()" in l), "")
    sel = re.search(r"SELFTEST=(\w+)", out)
    dic = ast.literal_eval(line[line.index("{"):line.rindex("}")+1]) if "{" in line else {}
    return r.returncode, (sel.group(1) if sel else "NONE"), dic
rc, sel, base = run(src, "base.py")
print("BASE", sel, all(base.values()), len(base))
for k, (a, b) in M.items():
    n = src.count(a)
    if n != 1: print(k, "NOT_APPLIED count", n); continue
    rc, sel, dic = run(src.replace(a, b), re.sub(r"\W", "_", k) + ".py")
    flipped = [c for c, v in dic.items() if not v]
    print(f"{k:38s} SELFTEST={sel:9s} flipped={flipped}")
