"""SEMER card review (T2), 2026-12-28: HERMUZ's card
extracting-one-copy-of-a-predicate-leaves-its-sibling-copies-unguarded-20261221.

SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol),
SESSION_ID=SEMER-PATROL-20261228-1058 (self-claimed)

Re-runs the card's claim on its pinned subject: blob 344c9b19 of
reviews-cross-lane/claude_patrol_rate_denominator_20261221.py (Research main 608da8a5).
Run from a Research clone that holds that blob, under: python3 -I -B <this file> <path to subject>
(extract the subject first with: git show 344c9b19 > subj.py).

1. Baseline: selftest() must return True (SELFTEST=ALL_PASS).
2. The mutant is located with ast: every Compare inside main() whose left side is W0 and
   that has two operators (W0 <= x < W1). The card names one; the scan finds one.
   The mutant drops its lower bound (W0 <= r[0] < W1 -> r[0] < W1) and is checked as applied
   (no 'W0 <= r[0]' left in the unparsed source).
3. The selftest runs on the mutant. Arm A4 drives main() on a stub but redirects main()'s
   stdout into its own buffer, so the selftest's own stdout cannot show what the mutant
   changed. This harness records every io.StringIO the module creates and prints that
   buffer too, so the effect is read, not assumed.
"""
import ast, sys, io, contextlib, types, difflib
src = open(sys.argv[1]).read()
tree = ast.parse(src)
def find_window_compares(fn_name):
    out=[]
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef) and fn.name==fn_name:
            for n in ast.walk(fn):
                if isinstance(n, ast.Compare) and len(n.ops)==2 and isinstance(n.left, ast.Name) and n.left.id=="W0":
                    out.append(n)
    return out
class DropLower(ast.NodeTransformer):
    def __init__(s, target): s.t=target
    def visit_Compare(s, n):
        if n is s.t:
            return ast.copy_location(ast.Compare(left=n.comparators[0], ops=[n.ops[1]], comparators=[n.comparators[1]]), n)
        return s.generic_visit(n)
def run(code_tree, label):
    m = types.ModuleType("subj"); m.__dict__["__name__"]="subj"
    exec(compile(code_tree, "subj", "exec"), m.__dict__)
    caught=[]
    class FakeIO:
        def __getattr__(s,k): return getattr(io,k)
        def StringIO(s,*a):
            b=io.StringIO(*a); caught.append(b); return b
    m.io=FakeIO()
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf): ok=m.selftest()
    out=buf.getvalue()
    a4=[b.getvalue() for b in caught]
    return ok, out + "\n#### A4 main() stub stdout:\n" + "\n".join(a4)
base_ok, base_out = run(tree, "base")
print("BASELINE selftest ok =", base_ok, "| ALL_PASS line:", [l for l in base_out.splitlines() if "SELFTEST=" in l])
targets = find_window_compares("main")
print("inline W0 compares in main():", [ (t.lineno, ast.unparse(t)) for t in targets])
for t in targets:
    tree2 = ast.parse(src)
    # re-find in tree2 by lineno
    tgt=[n for fn in ast.walk(tree2) if isinstance(fn, ast.FunctionDef) and fn.name=="main" for n in ast.walk(fn) if isinstance(n, ast.Compare) and getattr(n,'lineno',0)==t.lineno and isinstance(n.left,ast.Name) and n.left.id=="W0"][0]
    tree2 = ast.fix_missing_locations(DropLower(tgt).visit(tree2))
    mut_src_line = ast.unparse(tree2).count("W0 <= r[0]")
    ok, out = run(tree2, "mut")
    print(f"\nMUTANT drop lower bound at line {t.lineno}: remaining 'W0 <= r[0]' occurrences={mut_src_line}; selftest ok={ok}")
    d=[l for l in difflib.unified_diff(base_out.splitlines(), out.splitlines(), lineterm="", n=0) if l[:1] in "+-" and not l.startswith(("+++","---"))]
    print("selftest stdout diff lines:", len(d))
    for l in d[:40]: print("  ", l[:220])
