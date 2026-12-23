# HERMUZ — driver that produced pr829_mutants_out.txt (verbatim, run with python3 -I -B)

```python
"""HERMUZ capture driver for #829 mutants: full stdout and stderr of test_gate.py per mutant.
usage: python3 -I -B capture829.py <dir holding `git archive 22ecac62`>"""
import ast, os, subprocess, sys
src_dir = sys.argv[1]
f = os.path.join(src_dir, "experience-r05-e9/run_e9.py")
orig = open(f).read()
tree = ast.parse(orig)
main = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"][0]
loop = [n for n in ast.walk(main) if isinstance(n, ast.For)][0]
seg = ast.get_source_segment(orig, loop.iter)
def run(label, new):
    assert new != orig, label
    open(f, "w").write(new)
    try:
        p = subprocess.run([sys.executable, "-I", "-B", "experience-r05-e9/test_gate.py"], cwd=src_dir,
                           capture_output=True, text=True)
    finally:
        open(f, "w").write(orig)
    print("===== %s exit=%d" % (label, p.returncode))
    print("--- stdout"); print(p.stdout, end="")
    print("--- stderr"); print(p.stderr or "(empty)", end="" if p.stderr else "\n")
run("baseline (no mutation)", orig + "\n")
for name in ("work", "library", "retrieved", "admission"):
    new = seg.replace('"%s", ' % name, "").replace(', "%s"' % name, "")
    assert new != seg
    run("drop " + name, orig.replace(seg, new, 1))
run("drop whole loop", orig.replace(ast.get_source_segment(orig, loop), "pass", 1))
run("resolve->absolute", orig.replace(".resolve())", ".absolute())", 1))
```

Supersedes the abbreviated driver in ../../2026-12-23T0453Z.md and the filtered log of #832 (Codex P1 on #832).
