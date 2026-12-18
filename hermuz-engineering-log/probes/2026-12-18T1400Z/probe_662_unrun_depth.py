"""HERMUZ break-probe of CLAUDE's #662 (unrun_checkers depth fix), main 14b690b.
Each guard part of the depth change is removed alone, located inside main() by ast,
confirmed applied, then CLAUDE's own validator is run. Survivors are re-tested on the
real tree and as pairs. Run: python3 -I -B probe_662_unrun_depth.py <research root>"""
import ast, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(sys.argv[1]).resolve()
SRC = (ROOT / "tools/unrun_checkers.py").read_text()
def in_main(src, old, new):
    fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "main"][0]
    L = src.splitlines(True); a, b = fn.lineno - 1, fn.end_lineno
    body = "".join(L[a:b]); assert body.count(old) == 1, (old, body.count(old))
    out = "".join(L[:a]) + body.replace(old, new) + "".join(L[b:]); assert out != src; return out
MUTS = {
 "B boundary (tools/ prefix) removed": [('rel.split("/")[0] == "tools" and ', '')],
 "D depth reverted to exactly one level": [('rel.count("/") >= 1', 'rel.count("/") == 1')],
 "D2 depth count guard removed": [('rel.count("/") >= 1\n            and ', '')],
 "C basename-clash refusal disabled": [('    if clashes:\n', '    if False:\n')],
 "S self-exclusion back to tools/<name>": [('self_rel = cand_path[c]', 'self_rel = os.path.join("tools", c)')],
 "P orphan printed at tools/<name>": [('% cand_path[c])', '% ("tools/" + c))')],
}
def validate(src):
    with tempfile.TemporaryDirectory() as t:
        for f in ("unrun_checkers.py", "unrun_checkers_validate.py"):
            shutil.copy2(ROOT / "tools" / f, Path(t) / f)
        (Path(t) / "unrun_checkers.py").write_text(src)
        p = subprocess.run([sys.executable, "-I", "-B", str(Path(t) / "unrun_checkers_validate.py")],
                           capture_output=True, text=True, timeout=600)
        miss = [l.strip() for l in p.stdout.splitlines() if l.startswith("NOT AS PREDICTED")]
        return p.returncode, miss
def census_real(src):
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "unrun_checkers.py"; f.write_text(src)
        p = subprocess.run([sys.executable, "-I", "-B", str(f), str(ROOT)], capture_output=True, text=True, timeout=600)
        return [l for l in p.stdout.splitlines() if l.startswith("RESULT")]
print("clean:", validate(SRC)[0], census_real(SRC))
for name, edits in MUTS.items():
    s = SRC
    for o, n in edits: s = in_main(s, o, n)
    rc, miss = validate(s)
    print("%-42s validator rc=%d %s | real tree: %s" % (name, rc, "CAUGHT by " + miss[0][:90] if miss else "SURVIVED", census_real(s)))
