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

Two shapes are excluded, each because a measured hit showed the rule too wide:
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
f-string built and printed later through a variable; and any file this run did not
read. Nothing scanned, a file that will not parse, or a named root that
contributed nothing is UNVERIFIED with exit 2, never a pass -- silence about
unscanned input is the defect every tool in this directory was written to find.

Usage:
    verdict_only_comparison.py <path> [<path> ...]

Exit 0 clean, 1 flagged, 2 UNVERIFIED.
"""
import ast
import pathlib
import sys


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


def _names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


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


def _verdict_names(fn):
    out = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Name):
            out.add(node.value.id)
    return out


def scan_function(fn, path, flagged):
    verdicts = _verdict_names(fn)
    if not verdicts:
        return
    compares = [n for n in ast.walk(fn) if isinstance(n, ast.Compare)]
    if not compares:
        return
    # source text of every comparison NOT inside a print, for condition 2
    outside = set()
    for c in compares:
        if not _inside_print_args(c):
            try:
                outside.add(ast.unparse(c))
            except Exception:
                pass
    for c in compares:
        if not _inside_print_args(c):
            continue
        try:
            src = ast.unparse(c)
        except Exception:
            continue
        if src in outside:
            continue
        if _names_in(c) & verdicts:
            # The comparison reads the verdict variable itself, so it is a
            # rendering of the returned value (`status == 0`), not a fact the
            # return ignores. Measured on tools/claim_check.py, which prints
            # exactly this and says so in the same breath.
            continue
        if _is_display_filter(c):
            # A membership or inequality test inside a comprehension that only
            # builds output is a filter, not a verdict.
            continue
        flagged.append((path, getattr(c, "lineno", 0), fn.name,
                        sorted(verdicts), src))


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
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scan_function(node, str(path), flagged)
    return flagged, None


def main(argv):
    roots = argv[1:]
    if not roots:
        print("UNVERIFIED: no root given. Pass the directories or files to scan.")
        return 2

    files, missing = [], []
    for r in roots:
        p = pathlib.Path(r)
        if p.is_dir():
            found = sorted(p.rglob("*.py"))
            if not found:
                missing.append(f"{r} (directory, no *.py under it)")
            files.extend(found)
        elif p.is_file():
            files.append(p)
        else:
            missing.append(f"{r} (no such path)")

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
        print("UNVERIFIED: a file could not be read or would not parse, so the "
              "scan bounds nothing:")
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
