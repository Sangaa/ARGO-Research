"""HERMUZ probe of CLAUDE's claude_rev_a4_perseat_deleted_20261223.py (Research main fb9935d).
Fixtures: F0 pinned worktree a5160e2 unchanged; F1 same with the check
'edited-in CLAUDE marker not counted' pre-deleted from the subject (its ast span in the
`checks` dict; hermuz_census_838.log shows the baseline goes red, M1 survives); F2 same with the per-seat check re-indented (still works, pattern absent).
Guard parts G1..G5 edited one at a time in a copy of the driver; each edit confirmed to change
the text; the copy is run against each fixture (fresh worktree each run).
Then the combined edits in COMBOS (Codex P1 on #839: the G3+G5 row must come from this file), on a fresh F0."""
import ast, os, shutil, subprocess, sys
REPO, DRIVER, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PIN = "a5160e2d068c"
SUBJ = "reviews-cross-lane/claude_patrol_rate_denominator_20261221.py"
src = open(DRIVER, encoding="utf-8").read()
ast.parse(src)
NUM = ('        "the numerator is window- and prefix-bound":\n'
       '            "three repositories together: 3" in out,\n')
SEAT = ('        "the per-seat row counts the non-hermuz merge":\n'
        '            any(ln.split() == ["claude", "1"] for ln in out.splitlines()),\n')
SEAT2 = SEAT.replace('            any(', '              any(')
FIX = {"F0": None, "F1": "span:edited-in CLAUDE marker not counted", "F2": (SEAT, SEAT2)}
G = {"G0 none": None,
     "G1 control-before refusal": ("if 'ALL_CAUGHT' not in before[0]:", "if False:"),
     "G2 pattern-unique refusal": ("if count != 1:", "if False:"),
     "G3 ok: control-after term": ("ok = ('ALL_CAUGHT' in after[0] and 'GAP' in cutrun[0]", "ok = (True and 'GAP' in cutrun[0]"),
     "G4 ok: one-survivor term": ("and len(cutrun[2]) == 1)", "and True)"),
     "G5 restore in finally": ("    SUBJECT.write_bytes(original)\n\nprint()", "    pass\n\nprint()")}
def tree(name, fx):
    w = os.path.join(OUT, "wt_" + name)
    subprocess.run(["git", "-C", REPO, "worktree", "remove", "--force", w], capture_output=True)
    subprocess.run(["git", "-C", REPO, "worktree", "add", "-q", "--detach", w, PIN], check=True)
    if isinstance(fx, str):
        p = os.path.join(w, SUBJ); t = open(p).read(); L = t.splitlines(keepends=True)
        D = [n for n in ast.walk(ast.parse(t)) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Dict)
             and any(isinstance(x, ast.Name) and x.id == "checks" for x in n.targets)][0].value
        k = [i for i, key in enumerate(D.keys) if key.value == fx[5:]][0]
        a, b = D.keys[k].lineno - 1, D.keys[k + 1].lineno - 1
        open(p, "w").write("".join(L[:a] + L[b:]))
    elif fx:
        p = os.path.join(w, SUBJ); t = open(p).read()
        assert t.count(fx[0]) == 1, name
        open(p, "w").write(t.replace(fx[0], fx[1], 1))
    return w
for g, edit in G.items():
    s = src
    if edit:
        assert src.count(edit[0]) == 1, g
        s = src.replace(edit[0], edit[1], 1)
        assert s != src
    d = os.path.join(OUT, "drv.py"); open(d, "w").write(s)
    row = []
    for f, fx in FIX.items():
        w = tree(f, fx)
        before = open(os.path.join(w, SUBJ), "rb").read()
        p = subprocess.run([sys.executable, "-I", "-B", d, w], capture_output=True, text=True, cwd=OUT)
        res = next((l.split()[0] for l in p.stdout.splitlines() if l.startswith("RESULT=")), "-")
        ctl = next((l.split()[1] for l in p.stdout.splitlines() if l.startswith("control-before")), "-")
        left = "dirty" if open(os.path.join(w, SUBJ), "rb").read() != before else "clean"
        row.append(f"{f}: exit {p.returncode} {res} ctl={ctl} tree={left}")
    print(f"{g:28s} | " + " | ".join(row), flush=True)

COMBOS = [("G3 ok: control-after term", "G5 restore in finally")]
for combo in COMBOS:
    s = src
    for g in combo:
        o, n = G[g]
        assert s.count(o) == 1, g
        s = s.replace(o, n, 1)
    assert s != src
    d = os.path.join(OUT, "drv.py"); open(d, "w").write(s)
    w = tree("F0", None)
    before = open(os.path.join(w, SUBJ), "rb").read()
    p = subprocess.run([sys.executable, "-I", "-B", d, w], capture_output=True, text=True, cwd=OUT)
    res = next((l.split()[0] for l in p.stdout.splitlines() if l.startswith("RESULT=")), "-")
    rest = next((l.strip() for l in p.stdout.splitlines() if l.startswith("bytes restored")), "-")
    ca = next((l.split()[1] for l in p.stdout.splitlines() if l.startswith("control-after")), "-")
    left = "dirty" if open(os.path.join(w, SUBJ), "rb").read() != before else "clean"
    print(f"{' + '.join(g.split()[0] for g in combo):28s} | F0: exit {p.returncode} {res} {rest} control-after={ca} tree={left}", flush=True)
