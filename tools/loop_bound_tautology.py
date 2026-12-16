#!/usr/bin/env python3
"""Find assertions that cannot fail because their own loop bounds decide them.

`unfailable_assertions.py` bounds six classes in which the CONDITION folds to a
constant on its own. This finds a seventh, which none of those six can see,
because its condition contains only variables and folds to nothing:

    for r in range(1, 10):
        assert a - y + r > a - y        # r >= 1 by the loop bound; never false

The condition is a real comparison of real variables. It is still decided before
it runs, by the `range()` the loop iterates. Found in the wild: TOTO R35's probe
carries one, evaluated 486 times with no iteration able to falsify it, beside a
load-bearing guard on the next line.

    python3 -I loop_bound_tautology.py <root> [<root> ...]

Classes, each reported with the exact line:

  L1  a conjunction (or disjunction) holding one proposition written twice:
          assert x > y and y < x
      Purely syntactic: the second comparison is the first with its operands
      swapped and its operator mirrored, so the `and` tests one thing while
      appearing to test two. Decided without any range reasoning.

  L2  an assertion true at EVERY point of its enclosing literal `range()` loops.
      Decided by exhausting the loop space, not by folding. Only integer-literal
      `range()` bounds and a linear integer fragment are decidable here; a site
      outside that fragment is reported NOT-DECIDED, never clean.

What this does NOT do, stated because silence about unscanned input is the
defect these tools exist for: it does not reason about `while`, comprehensions,
data-dependent bounds, mutated loop variables, or any non-integer type, and a
site whose loop space exceeds --cap is NOT-DECIDED rather than clean. An
assertion can also be perfectly failable and still assert the wrong thing; that
is semantic and is outside every class here.

Exit 0 CLEAN  /  1 flagged  /  2 UNVERIFIED (nothing was scanned, a file would
not parse, or a named root contributed no file).
"""
import ast
import os
import sys

ASSERT_CALLS = {"assert_", "assertTrue", "assertIs", "assertEqual", "check",
                "assert_true", "expect", "require", "verify"}

MIRROR = {"Lt": "Gt", "Gt": "Lt", "LtE": "GtE", "GtE": "LtE",
          "Eq": "Eq", "NotEq": "NotEq"}

DEFAULT_CAP = 200_000


# ----------------------------------------------------------------- L1
def _norm(node):
    """Structural key for an expression, ignoring position."""
    return ast.dump(node, annotate_fields=True, include_attributes=False)


def _mirrored(c1, c2):
    """True if c1 and c2 are the same proposition, possibly written mirrored."""
    if not (isinstance(c1, ast.Compare) and isinstance(c2, ast.Compare)):
        return False
    if len(c1.ops) != 1 or len(c2.ops) != 1:
        return False
    o1, o2 = type(c1.ops[0]).__name__, type(c2.ops[0]).__name__
    l1, r1 = _norm(c1.left), _norm(c1.comparators[0])
    l2, r2 = _norm(c2.left), _norm(c2.comparators[0])
    if o1 == o2 and l1 == l2 and r1 == r2:
        return True                                   # written identically
    if MIRROR.get(o1) == o2 and l1 == r2 and r1 == l2:
        return True                                   # operands swapped
    return False


def find_l1(cond):
    out = []
    if isinstance(cond, ast.BoolOp):
        vals = cond.values
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                if _mirrored(vals[i], vals[j]):
                    out.append((ast.unparse(vals[i]), ast.unparse(vals[j])))
    return out


# ----------------------------------------------------------------- L2
class NotDecidable(Exception):
    pass


def _int_literal(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int) \
            and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        inner = _int_literal(node.operand)
        if inner is None:
            return None
        return -inner
    return None


def is_range_call(call):
    """A range() call with positional args only -- bounds may be expressions."""
    return (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
            and call.func.id == "range" and not call.keywords
            and 1 <= len(call.args) <= 3)


def range_bounds(call, env=None):
    """(lo, hi, step) for a range() whose arguments evaluate to integers in `env`.

    With env=None only integer literals are accepted. With an env supplied, a
    bound that is an expression in already-bound loop variables is evaluated too
    -- `for y in range(a + 1)` inside `for a in range(1, 10)`. Without this the
    class had no reach at all: over 444 files and 2,063 assertion sites, L2
    decided exactly zero, because real probes nest their bounds."""
    if not is_range_call(call):
        return None
    args = []
    for a in call.args:
        v = _int_literal(a)
        if v is None and env is not None:
            try:
                v = evaluate(a, env)
            except NotDecidable:
                return None
        if v is None:
            return None
        args.append(v)
    if len(args) == 1:
        return (0, args[0], 1)
    if len(args) == 2:
        return (args[0], args[1], 1)
    if len(args) == 3 and args[2] != 0:
        return tuple(args)
    return None


def evaluate(node, env):
    """Tiny evaluator over a linear integer fragment. Raises NotDecidable
    for anything outside it -- it never calls eval() and never imports."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, int):
            raise NotDecidable("non-integer constant")
        return node.value
    if isinstance(node, ast.Name):
        if node.id not in env:
            raise NotDecidable("free variable " + node.id)
        return env[node.id]
    if isinstance(node, ast.UnaryOp):
        v = evaluate(node.operand, env)
        if isinstance(node.op, ast.USub):
            return -v
        if isinstance(node.op, ast.UAdd):
            return v
        raise NotDecidable("unary op")
    if isinstance(node, ast.BinOp):
        a, b = evaluate(node.left, env), evaluate(node.right, env)
        if isinstance(node.op, ast.Add):
            return a + b
        if isinstance(node.op, ast.Sub):
            return a - b
        if isinstance(node.op, ast.Mult):
            return a * b
        raise NotDecidable("binary op")
    raise NotDecidable(type(node).__name__)


def truth(node, env):
    """Truth value of a condition over the decidable fragment. Handles the
    boolean operators too, so a compound assertion is decided rather than
    skipped -- the first version only accepted a bare comparison, and so could
    not decide the very shape that prompted this tool."""
    if isinstance(node, ast.BoolOp):
        vals = [truth(v, env) for v in node.values]
        return all(vals) if isinstance(node.op, ast.And) else any(vals)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not truth(node.operand, env)
    if isinstance(node, ast.Compare):
        if len(node.ops) != 1:
            # chained comparison: a < b < c
            vals = []
            left = node.left
            for op, comp in zip(node.ops, node.comparators):
                vals.append(_cmp(type(op).__name__, evaluate(left, env),
                                 evaluate(comp, env)))
                left = comp
            return all(vals)
        return _cmp(type(node.ops[0]).__name__, evaluate(node.left, env),
                    evaluate(node.comparators[0], env))
    raise NotDecidable(type(node).__name__)


def _cmp(op, a, b):
    if op == "Lt":
        return a < b
    if op == "Gt":
        return a > b
    if op == "LtE":
        return a <= b
    if op == "GtE":
        return a >= b
    if op == "Eq":
        return a == b
    if op == "NotEq":
        return a != b
    raise NotDecidable("comparison " + op)


def holds_everywhere(cond, loops, cap):
    """Exhaust the loop space by NESTED enumeration, so an inner range may depend
    on an outer loop variable. Returns (decided, always_true, points_visited).

    `loops` is a list of (name, range_call_ast) outermost-first.
    """
    if not loops:
        return (False, False, 0)
    state = {"pts": 0, "failed": False, "undecidable": False, "overcap": False,
             "empty": False}

    def walk(i, env):
        if state["undecidable"] or state["overcap"] or state["failed"]:
            return
        if i == len(loops):
            state["pts"] += 1
            try:
                if not truth(cond, env):
                    state["failed"] = True
            except NotDecidable:
                state["undecidable"] = True
            return
        name, call = loops[i]
        b = range_bounds(call, env)
        if b is None:
            state["undecidable"] = True
            return
        space = range(*b)
        if len(space) == 0:
            state["empty"] = True       # an unentered loop decides nothing
            return
        for v in space:
            if state["pts"] > cap:
                state["overcap"] = True
                return
            env[name] = v
            walk(i + 1, env)
            if state["undecidable"] or state["overcap"] or state["failed"]:
                return
        env.pop(name, None)

    walk(0, {})
    pts = state["pts"]
    if state["undecidable"] or state["overcap"] or state["empty"] or pts == 0:
        return (False, False, pts)
    if state["failed"]:
        return (True, False, pts)       # decided: it CAN fail. clean.
    return (True, True, pts)


# ----------------------------------------------------------------- walk
class Walker(ast.NodeVisitor):
    def __init__(self, path, cap):
        self.path, self.cap = path, cap
        self.loops = []
        self.flags = []
        self.undecided = []
        self.asserts = 0

    def visit_For(self, node):
        trackable = (isinstance(node.target, ast.Name)
                     and is_range_call(node.iter))
        if trackable:
            self.loops.append((node.target.id, node.iter))
            self.generic_visit(node)
            self.loops.pop()
        else:
            # an untracked loop shadows nothing, but its body's sites are only
            # decidable if the tracked loops alone decide them
            self.generic_visit(node)

    def _condition(self, cond, lineno):
        self.asserts += 1
        for a, b in find_l1(cond):
            self.flags.append((self.path, lineno, "L1",
                               f"`{a}` and `{b}` are one proposition written twice"))
        decided, always, pts = holds_everywhere(cond, list(self.loops), self.cap)
        if decided and always:
            loopdesc = ", ".join(f"{n} in {ast.unparse(c)}" for n, c in self.loops)
            self.flags.append((self.path, lineno, "L2",
                               f"true at all {pts} points of [{loopdesc}]"))
        elif not decided and self.loops:
            self.undecided.append((self.path, lineno, pts))

    def visit_Assert(self, node):
        self._condition(node.test, node.lineno)
        self.generic_visit(node)

    def visit_Call(self, node):
        name = node.func.id if isinstance(node.func, ast.Name) else (
            node.func.attr if isinstance(node.func, ast.Attribute) else None)
        if name in ASSERT_CALLS and node.args:
            arg = node.args[0]
            if not (isinstance(arg, ast.Constant) and isinstance(arg.value, str)):
                self._condition(arg, node.lineno)
        self.generic_visit(node)


def main(argv):
    cap = DEFAULT_CAP
    roots = []
    i = 1
    while i < len(argv):
        if argv[i] == "--cap":
            cap = int(argv[i + 1]); i += 2
        else:
            roots.append(argv[i]); i += 1
    if not roots:
        print("UNVERIFIED: no root given")
        print("usage: python3 -I loop_bound_tautology.py <root> [<root> ...]")
        return 2

    files, empty_roots, unparsed = [], [], []
    for root in roots:
        got = 0
        if os.path.isfile(root) and root.endswith(".py"):
            files.append(root); got = 1
        else:
            for d, _subdirs, names in os.walk(root):
                for n in sorted(names):
                    if n.endswith(".py"):
                        files.append(os.path.join(d, n)); got += 1
        if got == 0:
            empty_roots.append(root)

    if empty_roots:
        for r in empty_roots:
            print(f"UNVERIFIED: root contributed no .py file: {r}")
        return 2
    if not files:
        print("UNVERIFIED: nothing to scan")
        return 2

    flags, undecided, asserts = [], [], 0
    for p in sorted(set(files)):
        try:
            src = open(p, "r", encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            unparsed.append((p, f"{e.__class__.__name__}: {e}")); continue
        try:
            tree = ast.parse(src, filename=p)
        except SyntaxError as e:
            unparsed.append((p, f"SyntaxError: {e.msg} line {e.lineno}")); continue
        w = Walker(p, cap)
        w.visit(tree)
        flags.extend(w.flags); undecided.extend(w.undecided); asserts += w.asserts

    if unparsed:
        for p, why in unparsed:
            print(f"UNVERIFIED: would not parse: {p} -- {why}")
        print(f"UNVERIFIED: {len(unparsed)} of {len(set(files))} file(s) could not be "
              "read; a verdict needs something to have been read")
        return 2

    for p, line, cls, detail in sorted(flags):
        print(f"{cls}  {p}:{line}  {detail}")
    if undecided:
        print()
        for p, line, pts in sorted(undecided)[:20]:
            print(f"NOT-DECIDED  {p}:{line}  loop space {pts} point(s) or outside "
                  "the linear integer fragment")
        if len(undecided) > 20:
            print(f"NOT-DECIDED  ... and {len(undecided) - 20} more")

    print(f"\nSCANNED {len(set(files))} file(s) in {len(roots)} root(s); "
          f"{asserts} assertion site(s); flagged {len(flags)}; "
          f"NOT-DECIDED {len(undecided)}")
    if flags:
        print("RESULT=FLAGGED")
        return 1
    print("RESULT=CLEAN over the sites DECIDED above. NOT-DECIDED sites are not "
          "a pass. This bounds L1 and L2 only, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
