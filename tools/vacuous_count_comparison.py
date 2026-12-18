#!/usr/bin/env python3
"""Gates that compare two counters to each other and pass when both are zero.

The defect: a check whose failure condition is `A != B`, where A is only ever
incremented inside the branch that increments B. The two counters are not
independent, so the comparison holds whenever the population is empty, and the
gate reports PASS over nothing. Found on 2026-12-17 in
`ordinal-spaces-R01/audit_tiebreak_odd.py`, whose two sibling comparisons anchor
their populations to a constant and to an independent counter, and whose third
does not: under a one-token mutation two of its printed columns collapse from
400 to 0 for every n and it still prints `deviations: none` and exits 0.

Same family as the empty-population repairs of #444, which fixed two named tools
without leaving anything behind that could find the next one.

What is flagged: a comparison between two names, used as a failure condition,
where (a) both names are augmented-assigned `+= ` somewhere in the function,
(b) the augmented assignment of one is lexically nested inside an `if` statement
that also contains the augmented assignment of the other, and (c) neither name
is anywhere compared against something that is not itself such a counter -- a
literal, a `len(...)`, or a name never incremented. (c) is the anchor test: a
counter tied to an independent quantity cannot go vacuous unnoticed.

Exit: 0 clean, 1 flagged, 2 UNVERIFIED. A root that contributed no parsed file,
a file that will not parse, and a scan that read nothing are each UNVERIFIED and
never PASS -- silence about unscanned input produced every defect this family of
tools was written for.
"""
import ast
import sys
from pathlib import Path

FAIL_CALLS = {"append", "add", "error", "fail", "exit"}


def _augmented(node):
    """names augmented-assigned with += inside this subtree, with their nodes."""
    out = {}
    for sub in ast.walk(node):
        if isinstance(sub, ast.AugAssign) and isinstance(sub.op, ast.Add) \
                and isinstance(sub.target, ast.Name):
            out.setdefault(sub.target.id, []).append(sub)
    return out


def _nested_dependence(scope, a, b):
    """True if the `+= ` of `a` sits strictly deeper than the `+= ` of `b`:
    some `if` holds b's increment in its own body and a's increment only inside
    a further `if` nested in that body. That is the shape that makes `a == b`
    automatic on an empty population."""
    for sub in ast.walk(scope):
        if not isinstance(sub, ast.If):
            continue
        outer = _augmented(ast.Module(body=sub.body, type_ignores=[]))
        if b not in outer or a not in outer:
            continue
        for stmt in sub.body:
            if isinstance(stmt, ast.If):
                deep = _augmented(ast.Module(body=stmt.body, type_ignores=[]))
                if a in deep and b not in deep:
                    return True
    return False


def _comparisons(func):
    """(left_name, right_name, lineno) for every Name <op> Name comparison."""
    out = []
    for sub in ast.walk(func):
        if isinstance(sub, ast.Compare) and len(sub.ops) == 1 \
                and isinstance(sub.ops[0], (ast.NotEq, ast.Eq)) \
                and isinstance(sub.left, ast.Name) \
                and isinstance(sub.comparators[0], ast.Name):
            out.append((sub.left.id, sub.comparators[0].id, sub.lineno))
    return out


def _is_failure_condition(func, cmp_line):
    """The comparison guards a statement that records a failure."""
    for sub in ast.walk(func):
        if isinstance(sub, ast.If) and getattr(sub.test, "lineno", None) == cmp_line:
            for inner in ast.walk(ast.Module(body=sub.body, type_ignores=[])):
                if isinstance(inner, ast.Call):
                    f = inner.func
                    name = getattr(f, "attr", None) or getattr(f, "id", None)
                    if name in FAIL_CALLS:
                        return True
        if isinstance(sub, ast.Raise) and getattr(sub, "lineno", 0) >= cmp_line:
            continue
    return False


def _anchor_closure(scope, counters):
    """Counters tied, directly or through other counters, to a non-counter quantity.

    A counter compared against a literal, a `len(...)`, a call, or a name that is
    never incremented is DIRECTLY anchored: it cannot silently go empty. A counter
    compared against an anchored counter inherits that anchor. The closure matters
    because the repair for this defect is normally exactly that -- tie the loose
    population to one the code already pins -- and a detector that cannot see the
    repair is a nag rather than a guard. This arm exists because the first version
    of this file still flagged its own seed case after the seed case was repaired.
    """
    direct, between = set(), {c: set() for c in counters}
    for sub in ast.walk(scope):
        if not (isinstance(sub, ast.Compare) and len(sub.ops) == 1):
            continue
        left, right = sub.left, sub.comparators[0]
        for me, other in ((left, right), (right, left)):
            if not (isinstance(me, ast.Name) and me.id in counters):
                continue
            if isinstance(other, ast.Name) and other.id in counters:
                between[me.id].add(other.id)
            else:
                direct.add(me.id)
    anchored = set(direct)
    changed = True
    while changed:
        changed = False
        for c, nbrs in between.items():
            if c not in anchored and nbrs & anchored:
                anchored.add(c)
                changed = True
    return anchored


def scan_file(path):
    """(findings, status) -- status is 'ok' or a reason the file was not scanned."""
    try:
        src = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [], f"unreadable: {exc.__class__.__name__}"
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        return [], f"will not parse: line {exc.lineno}"
    findings = []
    scopes = [tree] + [n for n in ast.walk(tree)
                       if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for scope in scopes:
        counters = set(_augmented(scope))
        if len(counters) < 2:
            continue
        anchored = _anchor_closure(scope, counters)
        for a, b, line in _comparisons(scope):
            if a not in counters or b not in counters:
                continue
            if not _is_failure_condition(scope, line):
                continue
            dep = _nested_dependence(scope, a, b) or _nested_dependence(scope, b, a)
            if not dep:
                continue
            if {a, b} & anchored:
                continue
            findings.append((line, a, b))
    return findings, "ok"


def main(argv):
    roots = [Path(a) for a in argv[1:]]
    if not roots:
        print("UNVERIFIED: no root given. Nothing was scanned, which is not a pass.")
        return 2
    files, per_root, skipped = [], {}, []
    for r in roots:
        if r.is_dir():
            got = sorted(r.rglob("*.py"))
        elif r.is_file():
            got = [r]
        else:
            print(f"UNVERIFIED: root {r} does not exist.")
            return 2
        per_root[str(r)] = len(got)
        files.extend(got)
    empty = [r for r, n in per_root.items() if n == 0]
    if empty:
        print("UNVERIFIED: these roots contributed no Python file, so any verdict "
              "below would be over a population they did not join:")
        for r in empty:
            print(f"   {r}")
        return 2
    if not files:
        print("UNVERIFIED: no Python file found under any root.")
        return 2

    flagged, scanned = [], 0
    for f in files:
        found, status = scan_file(f)
        if status != "ok":
            skipped.append((f, status))
            continue
        scanned += 1
        for line, a, b in found:
            flagged.append((f, line, a, b))

    if skipped:
        print("UNVERIFIED: files that could not be scanned, so the count below is "
              "not a complete measurement:")
        for f, why in skipped:
            print(f"   {f}  {why}")
        return 2
    if scanned == 0:
        print("UNVERIFIED: zero files scanned.")
        return 2

    for f, line, a, b in flagged:
        print(f"{f}:{line}  gate compares `{a}` and `{b}`; `{a}`/`{b}` are counters "
              f"whose increments are nested, and neither is anchored to an "
              f"independent quantity -- the gate holds when both are 0")
    print()
    print(f"SCANNED {scanned} file(s) in {len(roots)} root(s); flagged {len(flagged)}")
    if flagged:
        print("Each of these passes over an empty population. The repair is normally "
              "one assertion tying the population to a quantity the code already has.")
    print("RESULT=" + ("FLAGGED" if flagged else "CLEAN") + " over the files scanned, "
          "and nothing else.")
    print("SCOPE: one shape only -- a failure condition comparing two mutually "
          "dependent `+= 1` counters with neither anchored. It reads names and "
          "lexical nesting, so a counter reached through a dict, a list or another "
          "function is not seen, and a gate that is vacuous for any other reason is "
          "not in scope. A nonzero result is a list to read, never a proof; the "
          "opposite error -- calling a vacuous gate healthy -- is what the "
          "validator's controls pin.")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
