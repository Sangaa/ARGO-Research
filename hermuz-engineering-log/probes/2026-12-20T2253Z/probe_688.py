"""HERMUZ probe for Research #688 head d284caad (HORUS matching candidate).
Seat: HERMUZ. Executor: Claude Opus (Claude Code cloud, scheduled cycle).
Usage: python3 -I -B probe_688.py <dir containing matching.py and test_matching.py>
Mutations are located by enclosing function (ast), each confirmed to change the unparsed source.
For each mutant: run the AUTHOR test (subprocess, timeout) and HERMUZ extended checks.
"""
import ast, copy, itertools, os, random, subprocess, sys, tempfile, shutil
from pathlib import Path

SRC_DIR = Path(sys.argv[1]).resolve()
SRC = (SRC_DIR / "matching.py").read_text()
TEST = (SRC_DIR / "test_matching.py").read_text()

EXT = r'''
import sys, itertools, random
sys.path.insert(0, sys.argv[1])
from matching import fixed
def brute(edges):
    best = 0
    for k in range(1, 6):
        if any(len({a for a,b in s}) == len({b for a,b in s}) == k for s in itertools.combinations(edges, k)):
            best = k
        else:
            break
    return best
def kuhn(edges):  # independent DFS Kuhn, different code path
    adj = {}
    for a, b in edges: adj.setdefault(a, []).append(b)
    own = {}
    def tryk(a, vis):
        for b in adj[a]:
            if b in vis: continue
            vis.add(b)
            if b not in own or tryk(own[b], vis):
                own[b] = a; return True
        return False
    return sum(tryk(a, set()) for a in adj)
fails = []
# E1 right-side None must be ignored, like left-side None
if fixed(iter([(0, 0), (1, None)])) != 1: fails.append("E1 right None counted")
if fixed(iter([(0, None), (1, None)])) != 0: fails.append("E1b right None counted")
# E2 exhaustive 4x3 (4096 graphs) vs brute oracle
U = [(a, b) for a in range(4) for b in range(3)]
for m in range(1 << len(U)):
    e = [x for i, x in enumerate(U) if m >> i & 1]
    if fixed(iter(e)) != brute(e): fails.append("E2 mask %d" % m); break
# E3 random 9x9 graphs vs independent Kuhn, shuffled order, string ids mixed
rng = random.Random(20261221)
for t in range(3000):
    n = rng.randint(1, 9)
    e = [(a, "r%d" % b) for a in range(n) for b in range(n) if rng.random() < 0.3]
    rng.shuffle(e)
    if fixed(iter(e)) != kuhn(e): fails.append("E3 trial %d" % t); break
# E4 invalid message is the identifier refusal, not some other ValueError
try:
    fixed(iter([(0, 0), (True, 1)]))
    fails.append("E4 True accepted")
except ValueError as ex:
    if str(ex) != "invalid identifier": fails.append("E4 msg " + repr(str(ex)))
print("EXT_FAILS", fails)
sys.exit(1 if fails else 0)
'''

def fn(tree, name):
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n
    raise LookupError(name)

def m_drop_bool_operand(func, idx):
    def f(tree):
        for n in ast.walk(fn(tree, func)):
            if isinstance(n, ast.If) and isinstance(n.test, ast.BoolOp):
                vals = n.test.values
                rest = [v for i, v in enumerate(vals) if i != idx]
                n.test = rest[0] if len(rest) == 1 else ast.BoolOp(op=n.test.op, values=rest)
                return
        raise LookupError
    return f

def m_drop_if_containing(func, needle_src):
    def f(tree):
        for parent in ast.walk(fn(tree, func)):
            for field in ("body", "orelse"):
                body = getattr(parent, field, None)
                if not isinstance(body, list): continue
                for i, st in enumerate(body):
                    if isinstance(st, ast.If) and ast.unparse(st.test) == needle_src:
                        body[i:i + 1] = st.body if needle_src != "b in seen" else [ast.Pass()]
                        return
        raise LookupError(needle_src)
    return f

def m_valid_isinstance(tree):
    f = fn(tree, "valid")
    for n in ast.walk(f):
        if isinstance(n, ast.Compare) and ast.unparse(n) == "type(x) is int":
            n.left = ast.Call(func=ast.Name("isinstance", ast.Load()), args=[ast.Name("x", ast.Load()), ast.Name("int", ast.Load())], keywords=[])
            n.ops = [ast.Eq()]; n.comparators = [ast.Constant(True)]
            return
    raise LookupError

def m_valid_nostrip(tree):
    f = fn(tree, "valid")
    for n in ast.walk(f):
        if isinstance(n, ast.Call) and ast.unparse(n) == "bool(x.strip())":
            n.args = [ast.Name("x", ast.Load())]
            return
    raise LookupError

def m_checked_noraise(tree):
    f = fn(tree, "checked")
    for n in ast.walk(f):
        if isinstance(n, ast.If) and isinstance(n.body[0], ast.Raise):
            n.body = [ast.Pass()]; return
    raise LookupError

def m_no_path_flip(tree):
    f = fn(tree, "improved")
    for n in ast.walk(f):
        if isinstance(n, ast.While) and isinstance(n.test, ast.Constant) and n.test.value is True:
            n.body = n.body[:1] + [ast.Break()]; return
    raise LookupError

MUTANTS = {
    "M1 improved: drop 'a is not None'": m_drop_bool_operand("improved", 0),
    "M2 improved: drop 'b is not None'": m_drop_bool_operand("improved", 1),
    "M3 improved: drop 'if b in seen: continue'": m_drop_if_containing("improved", "b in seen"),
    "M4 improved: drop 'if c not in prev' guard": m_drop_if_containing("improved", "c not in prev"),
    "M5 valid: type(x) is int -> isinstance": m_valid_isinstance,
    "M6 valid: bool(x.strip()) -> bool(x)": m_valid_nostrip,
    "M7 checked: drop 'x is not None' exemption": m_drop_bool_operand("checked", 0),
    "M8 checked: drop raise": m_checked_noraise,
    "M9 improved: no path flip (only last edge)": m_no_path_flip,
}

def run(src, label):
    d = Path(tempfile.mkdtemp(prefix="p688_"))
    try:
        (d / "matching.py").write_text(src); (d / "test_matching.py").write_text(TEST); (d / "ext.py").write_text(EXT)
        def go(args):
            try:
                r = subprocess.run([sys.executable, "-I", "-B"] + args, cwd=d, capture_output=True, text=True, timeout=60)
                return "RED" if r.returncode else "GREEN", (r.stdout + r.stderr).strip().splitlines()[-1:]
            except subprocess.TimeoutExpired:
                return "RED(timeout)", []
        a = go([str(d / "test_matching.py")]); e = go([str(d / "ext.py"), str(d)])
        print(f"{label:48s} author={a[0]:12s} hermuz_ext={e[0]:12s} {e[1]}")
        return a[0], e[0]
    finally:
        shutil.rmtree(d)

base = ast.unparse(ast.parse(SRC))
run(SRC, "BASELINE (unmutated)")
for label, mut in MUTANTS.items():
    t = ast.parse(SRC); mut(t); s = ast.unparse(t)
    assert s != base, "mutation had no effect: " + label
    run(s, label)
# pair: M1+M2 (both None filters)
t = ast.parse(SRC)
for n in ast.walk(fn(t, "improved")):
    if isinstance(n, ast.If) and isinstance(n.test, ast.BoolOp): n.test = ast.Constant(True); break
s = ast.unparse(t); assert s != base; run(s, "M1+M2 pair: no None filter")
# pair: M3+M4 (seen guard and prev guard together)
t = ast.parse(SRC); m_drop_if_containing("improved", "b in seen")(t); m_drop_if_containing("improved", "c not in prev")(t)
s = ast.unparse(t); assert s != base; run(s, "M3+M4 pair: no seen, no prev guard")
