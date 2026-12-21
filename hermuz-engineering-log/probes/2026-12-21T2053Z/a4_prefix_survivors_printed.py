import sys, subprocess, tempfile, os
src = open(sys.argv[1], encoding="utf-8").read()
src = src.replace("out, crash = buf.getvalue(), None", "out, crash = buf.getvalue(), None; sys.stderr.write(out)")
assert src.count("    print()\n    main()") == 1
src = src.replace("    print()\n    main()", "    pass")
M = {"M5": ("KOP #931: {len(pts)}", "KOP #931: {len(pts)*10}", "KOP #931: 10"),
     "M6": ("three repositories: {len(claude)}", "three repositories: {len(claude)*10}", "three repositories: 30"),
     "M7": ("totals[\"Sangaa/ARGO-Research\"])", "totals[\"Sangaa/ARGO-Research\"]*10)", "window total: 20"),
     "M8": ("three repositories together: {tot}", "three repositories together: {tot*10}", "together: 30"),
     "PAIR M5+M6": None}
d = tempfile.mkdtemp()
for k, v in M.items():
    if v is None: continue
    a, b, want = v; assert src.count(a) == 1, k
    p = os.path.join(d, k + ".py"); open(p, "w").write(src.replace(a, b))
    r = subprocess.run([sys.executable, "-I", "-B", p], capture_output=True, text=True, cwd=d)
    print(k, "printed:", want in r.stderr, "| SELFTEST", "ALL_PASS" in r.stdout, "| rc", r.returncode)
