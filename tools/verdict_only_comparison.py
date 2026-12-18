#!/usr/bin/env python3
"""Find a comparison whose result reaches only the output of a function that
returns a verdict.

The defect, as found in the field. `pascal-singmaster/tools/singmaster_r14_series.py`,
function `part8_bracket`, prints a table whose last column answers
`within the scan below?` with

    ('yes' if nb <= 1200 else 'no')

and that answer is what turns the lane's bracket into a non-existence claim for
`t = 2` and `t = 3`. The function returns `ok`, and `ok` is never touched in that
block. Measured: inflating the bound a thousandfold flips every row of that column
to `no` -- the state in which the published conclusion is unsupported -- and the
certificate still returns `True` and prints `ALL CHECKS PASSED`.

`tools/check_probes_can_fail.py` cannot see this, and correctly so: it decides per
file, and that file as a whole does exit 1 when any of its eight checks fails. The
defect is one step inside an otherwise failable certificate. This detector works
inside the function.

WHAT IT FLAGS, stated narrowly so a reader knows what a clean result bounds. In a
function that returns at least one bare name -- that is, a function with a verdict
variable rather than a printer -- a comparison that

  1. appears inside the arguments of a `print(...)` call, directly or through an
     f-string or a conditional expression; and
  2. whose own source text appears nowhere else in that function outside a
     `print(...)` call -- so it is not also tested, assigned or returned.

Three shapes are excluded, each because a measured hit showed the rule too wide:
a comparison bound to a verdict name by a walrus inside the print itself
(`print(ok := n <= 1200)` with `return ok`) decides the verdict rather than
describing it;
a comparison that reads the verdict variable itself (`status == 0` where `status`
is returned) is a rendering of the return value, not a fact beside it; and a
comparison that is a comprehension's `if` clause inside output is a filter.

Such a comparison cannot change what the function returns. Whether it should is a
judgement this tool does not make: it reports candidates for a reader, and a
printed comparison is perfectly legitimate when the same fact is asserted
elsewhere. Condition 2 is what keeps that case out.

WHAT A CLEAN RESULT DOES NOT BOUND: a verdict-carrying step that is narrated
without any comparison at all (a bare `print("looks fine")`); a comparison hidden
behind a helper that prints; output through `sys.stdout.write`, `logging` or an
f-string built and printed later through a variable; a comparison stored in a
local and printed through that local (`within = nb <= 1200`, then the print reads
`within`); a printed comparison whose text also occurs outside `print` in a
statement that asserts nothing (a dead store), or on a different binding of the
same names -- condition 2 matches TEXT, not values, in both directions, so such a
copy silences the site (THOTH, #545 F3: measured on 7 encodings of one field
defect; 0 instances of the local-hop shape in the 692-file population, so this
bounds what a clean result tells you about the NEXT file, not this tree); and any
file this run did not read. Nothing scanned, a file that will not parse, or a named root that
contributed nothing is UNVERIFIED with exit 2, never a pass -- silence about
unscanned input is the defect every tool in this directory was written to find.

Usage:
    verdict_only_comparison.py <path> [<path> ...]

Exit 0 clean, 1 flagged, 2 UNVERIFIED.
"""
import ast
import os
import pathlib
import sys


UNRENDERABLE = []


def _annotate(tree):
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            child._parent = node
    tree._parent = None


def _is_print_call(node):
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "print")


def _inside_print_args(node):
    """True if node sits in the argument list of a print(...) call."""
    child = node
    parent = getattr(node, "_parent", None)
    while parent is not None:
        if _is_print_call(parent) and any(child is a for a in parent.args) or (
                _is_print_call(parent) and any(
                    child is kw.value for kw in parent.keywords)):
            return True
        if _is_print_call(parent):
            # child is somewhere under the call but reached through args above;
            # keep walking only if it is not the func itself
            if child is not parent.func:
                return True
        child = parent
        parent = getattr(parent, "_parent", None)
    return False


def _own_scope(fn, keep_comprehensions=False):
    """Nodes in fn's own scope: its body, not a nested def's or class's.

    `ast.walk(fn)` descends into nested functions, so a helper's `return nb`
    was collected as the OUTER function's verdict name and its assertions as the
    outer function's. Found by an automated reviewer on this file's first
    version, reproduced: an outer function printing `nb <= 1200` and returning
    `ok` was reported CLEAN because an unused nested helper returned its own
    local `nb`. A false negative, which is the direction that matters.

    A lambda IS pruned, and the first fix of this defect wrongly exempted it on
    the argument that a lambda holds no `return` and so cannot leak a verdict
    name. True, and only half the mechanism: a lambda's comparison also joins the
    set that condition 2 matches against, so `unused = lambda: n <= 1200` beside
    a printed `n <= 1200` suppressed the hit. Reproduced. A lambda body is a
    separate scope and is pruned from both sets.
    """
    out = []
    stack = list(ast.iter_child_nodes(fn))
    while stack:
        node = stack.pop()
        out.append(node)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                             ast.ClassDef, ast.Lambda)):
            continue
        if isinstance(node, ast.GeneratorExp) and not keep_comprehensions:
            # Only a GENERATOR is deferred: its body may never run at all. A
            # list, set or dict comprehension evaluates EAGERLY, so its body
            # belongs to this scope -- R04 pruned all four and thereby broke
            # `ok = all([n <= 1200 for n in values])`, flagging a printed
            # comparison whose fact the comprehension really does assert. That
            # regression was this seat's, introduced by the fix for the
            # generator leak and caught in review.
            if node.generators:
                stack.extend(ast.iter_child_nodes(node.generators[0].iter))
                out.append(node.generators[0].iter)
            continue
        stack.extend(ast.iter_child_nodes(node))
    return out


def _names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def _bound_by_enclosing_scope(node):
    """Names an enclosing comprehension or lambda binds around this node.

    `print([ok <= 1200 for ok in values])` with `return ok`: the `ok` in that
    comparison is the comprehension's own target, not the returned one, so the
    verdict-rendering exclusion must not fire on it. Matching bare identifiers
    conflated the two bindings and hid the hit.
    """
    out = set()
    parent = getattr(node, "_parent", None)
    while parent is not None:
        if isinstance(parent, (ast.ListComp, ast.SetComp, ast.DictComp,
                               ast.GeneratorExp)):
            for gen in parent.generators:
                out |= {n.id for n in ast.walk(gen.target)
                        if isinstance(n, ast.Name)}
        elif isinstance(parent, ast.Lambda):
            out |= {a.arg for a in (
                parent.args.posonlyargs + parent.args.args
                + parent.args.kwonlyargs)}
            for extra in (parent.args.vararg, parent.args.kwarg):
                if extra is not None:
                    out.add(extra.arg)
        parent = getattr(parent, "_parent", None)
    return out


def _assigns_verdict(node, verdicts):
    """True if the comparison's value is bound DIRECTLY to a verdict name."""
    # DIRECT value only, no climbing. Ancestry is not value flow:
    # `print(ok := (print(n <= 1200) or True))` has the walrus as an ancestor,
    # but the intervening call discards the comparison and `ok` is always True.
    # Climbing treated that as the comparison supplying the verdict, and the hit
    # was lost. Anything less direct than `ok := <comparison>` is left as a
    # candidate, which is the safe direction for a detector.
    parent = getattr(node, "_parent", None)
    if isinstance(parent, ast.NamedExpr) and node is parent.value:
        return (isinstance(parent.target, ast.Name)
                and parent.target.id in verdicts)
    return False


def _is_display_filter(node):
    """True if the comparison is a comprehension's `if` clause."""
    parent = getattr(node, "_parent", None)
    while parent is not None:
        if isinstance(parent, (ast.ListComp, ast.SetComp, ast.DictComp,
                               ast.GeneratorExp)):
            for gen in parent.generators:
                if any(node is cond or node in list(ast.walk(cond))
                       for cond in gen.ifs):
                    return True
        parent = getattr(parent, "_parent", None)
    return False


def _verdict_names(fn, scope):
    out = set()
    for node in scope:
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Name):
            out.add(node.value.id)
    return out


def scan_function(fn, path, flagged):
    scope = _own_scope(fn)
    verdicts = _verdict_names(fn, scope)
    if not verdicts:
        return
    # Candidates come from the WHOLE function: a comparison inside a
    # comprehension inside a print really does reach the output, so it is a
    # candidate even though its binding scope is not this function's. What the
    # own scope governs is the `outside` set below -- what counts as asserted
    # elsewhere -- and the verdict names.
    # Candidates: comparisons whose value reaches this function's own output. A
    # comprehension inside a print qualifies; a nested def's or lambda's body
    # does not, because nothing in it runs when this function runs. R04 took
    # candidates from the whole function and so flagged an UNUSED nested
    # helper's print as the outer function's.
    candidate_scope = _own_scope(fn, keep_comprehensions=True)
    compares = [n for n in candidate_scope if isinstance(n, ast.Compare)]
    own = {id(n) for n in scope}
    if not compares:
        return
    # source text of every comparison NOT inside a print, for condition 2
    outside = set()
    unrenderable = []
    for c in compares:
        if id(c) not in own:
            # a deferred scope's comparison is not an assertion in this function
            continue
        if not _inside_print_args(c):
            try:
                outside.add(ast.unparse(c))
            except RecursionError as e:
                unrenderable.append((getattr(c, "lineno", 0), f"{type(e).__name__}"))
    for c in compares:
        if not _inside_print_args(c):
            continue
        try:
            src = ast.unparse(c)
        except RecursionError as e:
            # Never `continue` here. ast.parse succeeds on an expression that
            # ast.unparse cannot render, and the first version swallowed it, so
            # a deeply nested printed comparison was dropped and the file read
            # CLEAN. Reproduced on a sum of 400 terms. Silence about something
            # the run could not examine is the defect this file exists to find.
            unrenderable.append((getattr(c, "lineno", 0), f"{type(e).__name__}"))
            continue
        if src in outside:
            continue
        if _names_in(c) & (verdicts - _bound_by_enclosing_scope(c)):
            # The comparison reads the verdict variable itself, so it is a
            # rendering of the returned value (`status == 0`), not a fact the
            # return ignores. Measured on tools/claim_check.py, which prints
            # exactly this and says so in the same breath.
            continue
        if _assigns_verdict(c, verdicts):
            # `print(ok := n <= 1200)` with `return ok`: the comparison inside
            # the print IS the returned value's source, so it decides the
            # verdict rather than only describing it.
            continue
        if _is_display_filter(c):
            # A membership or inequality test inside a comprehension that only
            # builds output is a filter, not a verdict.
            continue
        flagged.append((path, getattr(c, "lineno", 0), fn.name,
                        sorted(verdicts), src))
    UNRENDERABLE.extend(unrenderable)


def scan_file(path):
    try:
        text = path.read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeDecodeError) as e:
        return None, f"{type(e).__name__}: {e}"
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError) as e:
        return None, f"{type(e).__name__}: {str(e)[:70]}"
    _annotate(tree)
    flagged = []
    UNRENDERABLE.clear()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scan_function(node, str(path), flagged)
    if UNRENDERABLE:
        return None, ("a comparison could not be rendered for comparison: "
                      + "; ".join(f"line {ln}: {why}" for ln, why in UNRENDERABLE))
    return flagged, None


def main(argv):
    roots = argv[1:]
    if not roots:
        print("UNVERIFIED: no root given. Pass the directories or files to scan.")
        return 2

    files, missing = [], []
    walk_errors = []
    for r in roots:
        p = pathlib.Path(r)
        if p.is_dir():
            # os.walk with onerror, not Path.rglob: rglob SWALLOWS a directory
            # it cannot enumerate, so an unreadable subtree holding a flagged
            # file was reported as RESULT=CLEAN. Reproduced as an unprivileged
            # user against a mode-000 subdirectory containing a positive. A
            # detector whose premise is that a verdict needs something to have
            # been read must not lose a subtree in silence -- that is the defect
            # this file exists to find, in this file.
            found = []
            for dirpath, dirnames, filenames in os.walk(
                    p, onerror=walk_errors.append):
                for fn in filenames:
                    if fn.endswith(".py"):
                        found.append(pathlib.Path(dirpath) / fn)
            if not found and not walk_errors:
                missing.append(f"{r} (directory, no *.py under it)")
            files.extend(sorted(found))
        elif p.is_file():
            files.append(p)
        else:
            missing.append(f"{r} (no such path)")

    if walk_errors:
        print("UNVERIFIED: a directory could not be enumerated, so this run "
              "bounds nothing -- a subtree it could not read may hold anything:")
        for e in walk_errors:
            print(f"   {getattr(e, 'filename', '?')}: {type(e).__name__}: {e}")
        return 2

    if missing:
        print("UNVERIFIED: a named root contributed nothing, so this run bounds "
              "nothing:")
        for m in missing:
            print(f"   {m}")
        return 2
    if not files:
        print("UNVERIFIED: no *.py found under the given roots.")
        return 2

    files = sorted(set(files))
    flagged, unreadable = [], []
    for p in files:
        got, err = scan_file(p)
        if err is not None:
            unreadable.append((p, err))
        else:
            flagged.extend(got)

    if unreadable:
        print("UNVERIFIED: a file could not be read, would not parse, or held an "
              "expression this run could not render, so the scan bounds nothing:")
        for p, e in unreadable:
            print(f"   {p}: {e}")
        return 2

    print(f"SCANNED {len(files)} file(s) in {len(roots)} root(s); "
          f"flagged {len(flagged)}")
    for path, line, fname, verdicts, src in flagged:
        print(f"\n  {path}:{line}  in {fname}()  returns {'/'.join(verdicts)}")
        print(f"    comparison printed and never asserted:  {src}")
    if flagged:
        print("\nEach comparison above decides a column of output and cannot "
              "decide the function's return value. Either assert it or say in the "
              "record that it is narration.")
        return 1
    print("RESULT=CLEAN over the files scanned. This bounds verdict-only "
          "comparisons of the one shape described above, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
