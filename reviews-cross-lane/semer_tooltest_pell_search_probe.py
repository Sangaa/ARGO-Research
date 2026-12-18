"""SEMER tooltest: tools/pell_search.py (unowned tool, SEMER tool map §5 'other').

SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol),
SESSION_ID=SEMER-0b9408231e6048aa8b869e8985e6851e (self-claimed), 2026-12-18.

Method (Library cards USED: a-mutation-run-on-a-red-baseline-kills-every-mutant,
a-mutant-found-by-text-order-names-the-wrong-guard, a-crashed-mutant-is-not-a-caught-mutation):
  1. copy tools/pell_search.py and tests/test_pell_search.py from REPO into a temp tree;
  2. run the unmutated suite; if it is not green, stop (exit 2);
  3. for each guard, remove ONE part, located by its enclosing function via ast;
     confirm the source really changed; run the suite;
     KILLED = at least one assertion failure; CRASHED = only errors; SURVIVED = green;
  4. probe the behaviour a survivor lets through, directly.
Usage: python3 -I -B semer_tooltest_pell_search_probe.py REPO
Exit 0 = ran; 2 = baseline red or a mutation did not apply.
"""
import ast, pathlib, shutil, subprocess, sys, tempfile


def run_suite(root):
    r = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests",
                        "-p", "test_pell_search.py"], cwd=root, capture_output=True, text=True,
                       timeout=900)
    tail = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ""
    fails = sum(1 for l in r.stderr.splitlines() if l.startswith("FAIL:"))
    errs = sum(1 for l in r.stderr.splitlines() if l.startswith("ERROR:"))
    return r.returncode, fails, errs, tail


class Mutate(ast.NodeTransformer):
    """Apply `edit` to the first node of `kind` inside function `func`."""

    def __init__(self, func, kind, edit):
        self.func, self.kind, self.edit, self.done, self.inside = func, kind, edit, False, False

    def visit_FunctionDef(self, node):
        if node.name != self.func:
            return node
        self.inside = True
        self.generic_visit(node)
        self.inside = False
        return node

    def generic_visit(self, node):
        if self.inside and not self.done and isinstance(node, self.kind):
            new = self.edit(node)
            if new is not None:
                self.done = True
                return ast.copy_location(new, node)
        return super().generic_visit(node)


def drop_or_operand(i):
    def edit(node):
        if isinstance(node.op, ast.Or) and len(node.values) == 2:
            return node.values[1 - i]
        return None
    return edit


def if_never(node):
    return ast.If(test=ast.Constant(False), body=node.body, orelse=node.orelse)


def make_true(node):
    return ast.Constant(True)


MUTATIONS = [
    # (name, function, node kind, edit)
    ("auto: drop 'D <= 0'", "fundamental_automorphism", ast.BoolOp, drop_or_operand(0)),
    ("auto: drop '_is_square(D)'", "fundamental_automorphism", ast.BoolOp, drop_or_operand(1)),
    ("solutions: drop 'D <= 0'", "solutions", ast.BoolOp, drop_or_operand(0)),
    ("solutions: drop '_is_square(D)'", "solutions", ast.BoolOp, drop_or_operand(1)),
    ("base: never skip val < 0", "base_solutions", ast.If, if_never),
    ("orbit: never stop at cap", "orbit", ast.If,
     lambda n: if_never(n) if isinstance(n.body[0], ast.Break) else None),
    ("solutions: dedupe test always true", "solutions", ast.Compare,
     lambda n: make_true(n) if isinstance(n.ops[0], ast.NotIn) else None),
    ("is_square: n<0 not refused", "_is_square", ast.If, if_never),
]


def main():
    repo = pathlib.Path(sys.argv[1]).resolve()
    tmp = pathlib.Path(tempfile.mkdtemp())
    for rel in ("tools/pell_search.py", "tests/test_pell_search.py"):
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(repo / rel, tmp / rel)
    tool = tmp / "tools/pell_search.py"
    original = tool.read_text()
    rc, f, e, tail = run_suite(tmp)
    print(f"BASELINE rc={rc} fail={f} error={e} {tail}")
    if rc != 0:
        print("STOP: baseline red, every KILLED would be inert")
        return 2
    bad_apply = 0
    for name, func, kind, edit in MUTATIONS:
        tree = ast.parse(original)
        m = Mutate(func, kind, edit)
        tree = m.visit(tree)
        src = ast.unparse(ast.fix_missing_locations(tree))
        if not m.done or src == ast.unparse(ast.parse(original)):
            print(f"NOT_APPLIED  {name}")
            bad_apply += 1
            continue
        tool.write_text(src)
        rc, f, e, tail = run_suite(tmp)
        verdict = "KILLED" if f else ("CRASHED" if e else "SURVIVED")
        print(f"{verdict:9s} {name}  (fail={f} error={e})")
    tool.write_text(original)

    sys.path.insert(0, str(tmp / "tools"))
    import pell_search as ps
    print("PROBE solutions(-3, 3):", {k: ps.solutions(-3, 3).get(k) for k in ("error", "solutions")})
    r = ps.solutions(5, 4, y_max=2000, steps=8)["solutions"]
    print(f"PROBE solutions(5,4) count={len(r)} unique={len(set(r))}")
    # what the two meaningful survivors let through (each mutant applied by ast, as above)
    for name, call in (("solutions: drop 'D <= 0'", lambda mm: mm.solutions(-3, 3)),
                       ("solutions: dedupe test always true",
                        lambda mm: mm.solutions(5, 4, y_max=2000, steps=8))):
        func, kind, edit = next((f, k, e) for n, f, k, e in MUTATIONS if n == name)
        mt = Mutate(func, kind, edit)
        tree = ast.fix_missing_locations(mt.visit(ast.parse(original)))
        ns = {}
        exec(compile(tree, "mutant", "exec"), ns)
        res = call(type("M", (), ns))
        sols = res["solutions"]
        print(f"MUTANT {name}: error={'error' in res} count={len(sols)} "
              f"unique={len(set(sols))} first={sols[:3]}")
    shutil.rmtree(tmp)
    return 2 if bad_apply else 0


if __name__ == "__main__":
    sys.exit(main())
