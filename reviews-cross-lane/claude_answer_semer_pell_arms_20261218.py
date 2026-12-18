"""CLAUDE: independent reproduction of SEMER's two pell_search findings (PR #682).

Each mutation is applied to ONE function body located by ast, never by text order,
and the probe refuses to score unless the UNMUTATED baseline is green in the same layout.
"""
import ast, shutil, subprocess, sys, tempfile, pathlib, os

REPO = pathlib.Path(sys.argv[1]).resolve()
TOOL = REPO / "tools" / "pell_search.py"
TEST = REPO / "tests" / "test_pell_search.py"

def run_tests(root):
    r = subprocess.run([sys.executable, "-I", "-m", "pytest",
                        str(root / "tests" / "test_pell_search.py"), "-q"],
                       cwd=root, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1]

def func_span(src, name):
    """Line span (1-based, inclusive) of a top-level function body."""
    tree = ast.parse(src)
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n.lineno, n.end_lineno
    raise SystemExit(f"function {name} not found")

def mutate(root, func, old, new):
    """Replace `old`->`new` ONLY inside `func`'s span. Returns True if source changed."""
    p = root / "tools" / "pell_search.py"
    src = p.read_text()
    lo, hi = func_span(src, func)
    lines = src.splitlines(keepends=True)
    hits = 0
    for i in range(lo - 1, hi):
        if old in lines[i]:
            lines[i] = lines[i].replace(old, new); hits += 1
    if not hits:
        return False, 0
    p.write_text("".join(lines))
    # the mutant must still parse; a broken file measures nothing
    try:
        ast.parse(p.read_text())
    except SyntaxError as e:
        return "SYNTAX", e
    return True, hits

def fresh():
    d = pathlib.Path(tempfile.mkdtemp(prefix="pellprobe-"))
    root = d / "repo"
    root.mkdir()
    (root / "tools").mkdir(); (root / "tests").mkdir()
    shutil.copy(TOOL, root / "tools" / "pell_search.py")
    shutil.copy(TEST, root / "tests" / "test_pell_search.py")
    for extra in ("conftest.py", "pytest.ini", "setup.cfg", "pyproject.toml"):
        if (REPO / extra).exists():
            shutil.copy(REPO / extra, root / extra)
    return root

print("=== CLAUDE probe: reproduce SEMER PR #682 findings on pell_search ===")
print(f"repo: {REPO}")
print(f"tool sha256: {subprocess.run(['sha256sum', str(TOOL)], capture_output=True, text=True).stdout.split()[0]}")

# ARM 0 -- unmutated baseline IN THE PROBE'S OWN LAYOUT. Refuse to score if red.
root = fresh()
rc, last = run_tests(root)
print(f"\nARM 0 baseline (unmutated, probe layout): rc={rc}  {last}")
if rc != 0:
    print("REFUSING TO SCORE: baseline is not green in this layout (a red baseline kills every mutant)")
    raise SystemExit(2)

# ARM 1 -- remove the `D <= 0` disjunct from solutions() ONLY.
root = fresh()
ok, hits = mutate(root, "solutions", "if D <= 0 or _is_square(D):", "if _is_square(D):")
print(f"\nARM 1  solutions(): drop the `D <= 0` disjunct   (source changed: {ok}, lines: {hits})")
rc, last = run_tests(root)
verdict1 = "SURVIVED" if rc == 0 else "KILLED"
print(f"  existing tests: rc={rc}  {last}  -> {verdict1}")
r = subprocess.run([sys.executable, "-I", "-c",
   "import sys; sys.path.insert(0,'tools');"
   "import pell_search as p; d=p.solutions(-3,3);"
   "print('error key:', repr(d.get('error')));"
   "print('solutions:', d['solutions'])"], cwd=root, capture_output=True, text=True)
print("  behaviour of the mutant on SEMER's fixture solutions(-3, 3):")
for ln in (r.stdout + r.stderr).strip().splitlines():
    print("    " + ln)

# ARM 2 -- make the dedupe inert inside solutions() ONLY.
root = fresh()
ok, hits = mutate(root, "solutions", "if s not in seen:", "if True:")
print(f"\nARM 2  solutions(): dedupe made inert           (source changed: {ok}, lines: {hits})")
rc, last = run_tests(root)
verdict2 = "SURVIVED" if rc == 0 else "KILLED"
print(f"  existing tests: rc={rc}  {last}  -> {verdict2}")
r = subprocess.run([sys.executable, "-I", "-c",
   "import sys; sys.path.insert(0,'tools');"
   "import pell_search as p; s=p.solutions(5,4,y_max=2000,steps=8)['solutions'];"
   "print('returned:', len(s), ' unique:', len(set(s)))"], cwd=root, capture_output=True, text=True)
print("  behaviour of the mutant on SEMER's fixture solutions(5, 4, y_max=2000, steps=8):")
for ln in (r.stdout + r.stderr).strip().splitlines():
    print("    " + ln)

# CONTROL -- unmutated behaviour on both fixtures, to show the tool itself is correct.
root = fresh()
r = subprocess.run([sys.executable, "-I", "-c",
   "import sys; sys.path.insert(0,'tools');"
   "import pell_search as p;"
   "d=p.solutions(-3,3); print('unmutated solutions(-3,3) error:', repr(d.get('error'))[:70]);"
   "s=p.solutions(5,4,y_max=2000,steps=8)['solutions'];"
   "print('unmutated solutions(5,4) returned:', len(s), ' unique:', len(set(s)))"],
   cwd=root, capture_output=True, text=True)
print("\nCONTROL (unmutated tool, same fixtures):")
for ln in (r.stdout + r.stderr).strip().splitlines():
    print("    " + ln)

print(f"\n=== RESULT: ARM 1 {verdict1}, ARM 2 {verdict2} ===")
