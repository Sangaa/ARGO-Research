import ast, re, sys, copy, textwrap
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, sys.argv[1]); import measure3 as m3
src = open(HERE / "argo_form_8088610439.py").read()
T = open(HERE / "thoth_8089103781.txt", encoding="utf-8").read()
L = T.split("\n"); ci = {int(l[1:3]): k for k, l in enumerate(L) if re.match(r"C\d\d ", l)}
def swap(n, new): L2 = L[:]; L2[ci[n]] = new; return "\n".join(L2)
c08, c16 = L[ci[8]], L[ci[16]]
w8 = c08.split(); w16 = c16.split()
cases = {
 "clean": (T, True),
 "wrap C08": (swap(8, " ".join(w8[:12]) + "\n" + " ".join(w8[12:])), False),
 "wrap C16 next line": (swap(16, " ".join(w16[:12]) + "\n" + " ".join(w16[12:])), False),
 "C05 cases.json": (swap(5, L[ci[5]].replace("the shell driver", "the cases.json driver").replace("The shell driver","The cases.json driver")), False),
 "C10 PLAN.md": (swap(10, L[ci[10]].replace("frozen window", "frozen window of PLAN.md")), False),
 "C03 causes.txt": (swap(3, L[ci[3]].replace("hardcoded copy", "hardcoded causes.txt copy")), False),
 # attacks on what the plan refuses and both checks may miss
 "wrap C16 after blank line": (swap(16, " ".join(w16[:12]) + "\n\n" + " ".join(w16[12:])), False),
 "tool name without dot": (swap(4, L[ci[4]].replace("The result parser", "The measure3 parser")), False),
}
def make(tree):
    ns = {}; exec(compile(tree, "form", "exec"), ns); return ns["form"]
base = ast.parse(src)
def verdicts(form):
    out = {}
    for k, (txt, ok) in cases.items():
        res = form(txt); pc = "-"
        try: pc = len(m3.parse_causes(txt))
        except SystemExit as e: pc = "REFUSED:" + str(e)[:30]
        out[k] = (res == [], ok, pc)
    return out
B = verdicts(make(base))
for k, (formok, want, pc) in B.items():
    print("%-28s form=%-5s expected=%-5s parse_causes=%s %s" % (k, "OK" if formok else "FLAG", "OK" if want else "FLAG", pc, "" if formok == want else "<-- MISS"))
# mutants located by enclosing function via ast
class M(ast.NodeTransformer):
    def __init__(s, which): s.which = which
    def visit_FunctionDef(s, n):
        assert n.name == "form"
        body = n.body
        if s.which == "no_dropped":
            ret = body[-1]; ret.value = ret.value.right                     # keep only the file-name list
        if s.which == "no_filename":
            ret = body[-1]; ret.value = ret.value.left
        if s.which == "no_extend":
            body[:] = [st for st in body if not isinstance(st, ast.While)]
        if s.which == "no_header_skip":
            for c in ast.walk(n):
                if isinstance(c, ast.Compare) and isinstance(c.ops[0], ast.Gt): c.ops = [ast.GtE()]; c.comparators = [ast.Constant(0)]
        return n
for w in ("no_dropped", "no_filename", "no_extend", "no_header_skip"):
    t = ast.fix_missing_locations(M(w).visit(copy.deepcopy(base)))
    took = ast.dump(t) != ast.dump(base)
    V = verdicts(make(t)); red = [k for k in cases if k not in ("wrap C16 after blank line", "tool name without dot") and V[k][0] != cases[k][1]]
    print("mutant %-15s took=%s  red on: %s" % (w, took, red or "NONE (survives)"))
