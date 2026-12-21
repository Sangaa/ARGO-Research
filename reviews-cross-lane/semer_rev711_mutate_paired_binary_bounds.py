"""SEMER independent ast-located mutations on paired_binary_bounds (Research #711 head 34157e68)."""
import ast, copy, re, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(sys.argv[1]); TOOL = ROOT/"tools/paired_binary_bounds.py"; TEST = ROOT/"tests/test_paired_binary_bounds.py"
SRC = TOOL.read_text(); TREE = ast.parse(SRC)
def func(t, name):
    for n in ast.walk(t):
        if isinstance(n,(ast.FunctionDef,)) and n.name==name: return n
    raise SystemExit(f"no function {name}")
def mutate(fname, pred, repl):
    t = copy.deepcopy(TREE); f = func(t, fname); hits = 0
    class T(ast.NodeTransformer):
        def generic_visit(self, node):
            node = super().generic_visit(node)
            nonlocal hits
            if pred(node): hits += 1; return repl(node)
            return node
    T().visit(f)
    if hits != 1: raise SystemExit(f"{fname}: {hits} hits")
    out = ast.unparse(ast.fix_missing_locations(t))
    assert out != ast.unparse(TREE)
    return out
src = lambda n: ast.unparse(n)
ARMS = {
 "M1 overlap_min loses max(0,..)": ("marginal_bounds", lambda n: isinstance(n,ast.Call) and src(n)=="max(0, a + b - n)", lambda n: ast.parse("a + b - n",mode="eval").body),
 "M2 listed always count": ("_run_payload", lambda n: isinstance(n,ast.IfExp) and src(n)=="count if listed is not None else 0", lambda n: ast.Name("count")),
 "M3 pair_count loses +1": ("pair_count", lambda n: isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add) and src(n.right)=="1", lambda n: n.left),
 "M4 denominator guard off": ("marginal_bounds", lambda n: isinstance(n,ast.Compare) and src(n)=="n_a != n_b", lambda n: ast.Constant(False)),
 "M5 label guard off": ("marginal_bounds", lambda n: isinstance(n,ast.Compare) and src(n)=="id_a != id_b", lambda n: ast.Constant(False)),
 "M6 id-set guard off": ("paired_counts", lambda n: isinstance(n,ast.Compare) and src(n)=="set(a_by_id) != set(b_by_id)", lambda n: ast.Constant(False)),
 "M7 empty guard off": ("paired_counts", lambda n: isinstance(n,ast.UnaryOp) and src(n)=="not a_by_id", lambda n: ast.Constant(False)),
 "M8 binary range part off": ("paired_counts", lambda n: isinstance(n,ast.Compare) and src(n)=="value not in (0, 1)", lambda n: ast.Constant(False)),
 "M9 binary type part off": ("paired_counts", lambda n: isinstance(n,ast.Compare) and src(n)=="type(value) is not int", lambda n: ast.Constant(False)),
 "M10 int type part off": ("_require_int", lambda n: isinstance(n,ast.Compare) and src(n)=="type(value) is not int", lambda n: ast.Constant(False)),
 "M11 int minimum part off": ("_require_int", lambda n: isinstance(n,ast.Compare) and src(n)=="value < minimum", lambda n: ast.Constant(False)),
 "C0 control: unchanged unparse": None,
}
FAILED = re.compile(r"^(?:FAIL|ERROR): (test_\w+) ", re.M); RAN = re.compile(r"^Ran (\d+) tests?", re.M)
def run(text):
    d = Path(tempfile.mkdtemp()); (d/"tools").mkdir(); (d/"tests").mkdir()
    (d/"tools/paired_binary_bounds.py").write_text(text); shutil.copy(TEST, d/"tests/")
    p = subprocess.run([sys.executable,"-I","-B","-m","unittest","discover","-s","tests","-p","test_paired_binary_bounds.py"],cwd=d,capture_output=True,text=True,timeout=600)
    shutil.rmtree(d); r = RAN.search(p.stderr)
    return p.returncode, int(r.group(1)) if r else None, sorted(set(FAILED.findall(p.stderr)))
bad = 0
for label, spec in ARMS.items():
    text = ast.unparse(TREE) if spec is None else mutate(*spec)
    rc, ran, failed = run(text)
    v = "GREEN" if rc==0 and ran==20 and not failed else ("KILLED" if rc!=0 and ran==20 and failed else "CRASH")
    want = "GREEN" if spec is None else "KILLED"
    bad += v != want
    print(f"{label}: rc={rc} ran={ran} {v} failed={failed}")
print("RESULT", "ALL_AS_EXPECTED" if not bad else f"SURVIVORS={bad}")
sys.exit(1 if bad else 0)
