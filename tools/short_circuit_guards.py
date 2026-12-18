#!/usr/bin/env python3
"""short_circuit_guards.py -- find guards that run without ever comparing anything.

The defect class.  A guard written

    assert key not in table or table[key] == value

is the house idiom for "no two inputs may disagree".  It is sound.  But when every
input carries a fresh key, the left operand is true every time, the right operand is
never evaluated, and the guard reports a pass having compared nothing.  The loop count
then reads as a count of comparisons when it is a count of iterations.  Measured on
TOTO R22 on 2026-12-16: 252 iterations, 40 comparisons.

This is NOT what the existing two guards see.  `unfailable_assertions.py` asks whether an
assertion CAN fail; this one can.  `check_probes_can_fail.py` asks whether a failing exit
path EXISTS; it does.  Both answer yes and are right.  The question here is whether the
check ever reached the operand that does the work -- a runtime property, so this tool
runs the file rather than reading it.

Verdict, and the house rule it follows: a verdict needs something to have been read.
  exit 0  every `or`-guard that executed also reached its last operand at least once
  exit 1  some `or`-guard executed only ever deciding on an earlier operand
  exit 2  UNVERIFIED -- nothing parsed, nothing ran, or no `or`-guard was executed.
          Silence about unexercised input is never reported as a pass.
"""
import argparse, ast, os, sys, traceback

REGISTRY = {}           # guard id -> {"line":int, "src":str, "n":int, "by":[counts], "all_false":int}

def _record(gid, idx, nops):
    g = REGISTRY[gid]
    g["n"] += 1
    if idx is None: g["all_false"] += 1
    else: g["by"][idx] += 1

def _sc(gid, thunks, msg=None):
    """Evaluate an `or` chain in order, recording which operand decided it."""
    for i, t in enumerate(thunks):
        if t():
            _record(gid, i, len(thunks)); return
    _record(gid, None, len(thunks))
    raise AssertionError(msg if msg is not None else "short_circuit_guards: all operands false")

class Rewrite(ast.NodeTransformer):
    """assert A or B [, msg]  ->  __sc_(<id>, [lambda: A, lambda: B], msg)"""
    def __init__(self, path, src_lines):
        self.path = path; self.lines = src_lines; self.n = 0
    def visit_Assert(self, node):
        self.generic_visit(node)
        if not (isinstance(node.test, ast.BoolOp) and isinstance(node.test.op, ast.Or)):
            return node
        self.n += 1
        gid = f"{self.path}:{node.lineno}:{self.n}"
        line = self.lines[node.lineno-1].strip() if 0 < node.lineno <= len(self.lines) else ""
        REGISTRY[gid] = {"line": node.lineno, "src": line[:110],
                         "n": 0, "by": [0]*len(node.test.values), "all_false": 0}
        thunks = ast.List(elts=[ast.Lambda(
                    args=ast.arguments(posonlyargs=[], args=[], kwonlyargs=[],
                                       kw_defaults=[], defaults=[]), body=v)
                  for v in node.test.values], ctx=ast.Load())
        call = ast.Call(func=ast.Name(id="__sc_", ctx=ast.Load()),
                        args=[ast.Constant(gid), thunks,
                              node.msg if node.msg is not None else ast.Constant(None)],
                        keywords=[])
        return ast.copy_location(ast.Expr(value=call), node)

def analyse(path):
    """Returns (status, detail).  status in {'ok','no_guards','parse_error','run_error'}"""
    try:
        src = open(path, encoding="utf-8").read()
    except OSError as e:
        return "parse_error", f"unreadable: {e}"
    try:
        tree = ast.parse(src, filename=path)
    except SyntaxError as e:
        return "parse_error", f"will not parse: {e}"
    rw = Rewrite(path, src.splitlines())
    tree = rw.visit(tree); ast.fix_missing_locations(tree)
    if rw.n == 0:
        return "no_guards", "no `assert A or B` guard in this file"
    g = {"__name__": "__main__", "__file__": os.path.abspath(path), "__sc_": _sc}
    cwd = os.getcwd()
    try:
        os.chdir(os.path.dirname(os.path.abspath(path)) or ".")
        exec(compile(tree, path, "exec"), g)
    except SystemExit as e:
        if e.code not in (0, None): return "run_error", f"exited {e.code}"
    except Exception:
        return "run_error", traceback.format_exc(limit=2).strip().splitlines()[-1]
    finally:
        os.chdir(cwd)
    return "ok", ""

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="python files to execute and measure")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    files = [p for p in a.paths if p.endswith(".py")]
    if not files:
        print("UNVERIFIED: no .py path given; nothing was measured"); return 2

    REGISTRY.clear()
    ran = []; skipped = []
    for p in files:
        before = set(REGISTRY)
        st, detail = analyse(p)
        if st == "ok": ran.append(p)
        else:
            skipped.append((p, st, detail))
            for gid in set(REGISTRY) - before: REGISTRY.pop(gid, None)

    executed = {k: v for k, v in REGISTRY.items() if v["n"] > 0}
    blind = {k: v for k, v in executed.items() if v["by"][-1] == 0 and v["all_false"] == 0}

    if not a.quiet:
        print(f"files given {len(files)}; executed {len(ran)}; not measured {len(skipped)}")
        for p, st, d in skipped: print(f"   NOT MEASURED  {p}: {st} -- {d}")
        print(f"`or`-guards found {len(REGISTRY)}; of those executed {len(executed)}")
        for gid, v in sorted(executed.items(), key=lambda kv: kv[1]["line"]):
            reached = v["by"][-1]
            tag = "NEVER COMPARED" if gid in blind else "ok"
            print(f"   [{tag}] {gid.rsplit(':',2)[0]}:{v['line']}: ran {v['n']}x, "
                  f"decided by operand {[i+1 for i,c in enumerate(v['by']) if c]} "
                  f"(last operand reached {reached}x)")
            print(f"        {v['src']}")

    # One reachable UNVERIFIED path per reason. An earlier draft also tested `not REGISTRY`
    # separately; ablating that branch left the validator green, because a file with no
    # `or`-guard never reaches exec and so can never be `executed` -- the branch was dead
    # code. A guard that cannot be made to matter is removed, not kept for appearances.
    if not executed:
        if skipped:
            print(f"\nUNVERIFIED: {len(skipped)} file(s) given, none executed with an "
                  f"`assert A or B` guard, so nothing was measured")
        else:
            print("\nUNVERIFIED: every guard found was never reached at run time")
        return 2
    if blind:
        print(f"\nSHORT_CIRCUIT_GUARDS=FAIL ({len(blind)})")
        print("  Each of these passed without ever evaluating the operand that does the")
        print("  comparing. Its iteration count is not a count of comparisons. Either feed")
        print("  it an input that collides, or report the two numbers separately.")
        return 1
    print(f"\nSHORT_CIRCUIT_GUARDS=CLEAN over {len(executed)} executed guard(s) "
          f"in {len(ran)} file(s).")
    print("SCOPE: whether the last operand was ever REACHED. Not whether the comparison it")
    print("  makes is the right one, and not anything about files that were not executed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
