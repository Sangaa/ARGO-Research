"""HERMUZ: ast-located single-part mutants of ARGO's E9 gate (run_e9.py blob bce69797). Writes _hm_<name>.py next to it."""
import ast, sys
p = sys.argv[1]; src = open(p).read(); t = ast.parse(src); lines = src.split('\n')
def fn(name): return next(n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == name)
muts = {}
h = fn('harness')
ifs = [n for n in ast.walk(h) if isinstance(n, ast.If) and isinstance(n.test, ast.UnaryOp) and getattr(n.test.operand, 'id', '') == 'ok']
assert len(ifs) == 1; r = [s for s in ifs[0].body if isinstance(s, ast.Raise)]; assert len(r) == 1
L = lines[:]; ln = r[0].lineno - 1; L[ln] = L[ln][:len(L[ln]) - len(L[ln].lstrip())] + 'pass  # M1'; muts['M1_exit_removed'] = L
g = fn('gate_admits'); ret = max((n for n in ast.walk(g) if isinstance(n, ast.Return)), key=lambda n: n.lineno)
b = ret.value.elts[0]; assert isinstance(b, ast.BoolOp) and len(b.values) == 3
for i, v in enumerate(b.values):
    seg = ast.get_source_segment(src, v); L = lines[:]; ln = ret.lineno - 1; assert L[ln].count(seg) == 1
    L[ln] = L[ln].replace(seg, 'True'); muts['M%d_%s_true' % (i + 2, seg.split()[0])] = L
for k, L in muts.items():
    s = '\n'.join(L); ast.parse(s); assert s != src
    open(p.replace('run_e9.py', '_hm_%s.py' % k), 'w').write(s); print('wrote', k)
