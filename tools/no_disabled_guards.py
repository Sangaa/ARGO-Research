#!/usr/bin/env python3
"""No guard in this repository may be standing switched off.

WHY THIS EXISTS, and it is not hypothetical. On 2026-12-18 this seat merged
PR #573, and that PR carried `tools/check_rerun_stability.py` with its
nondeterminism guard disabled:

    if (nondet) and False:          # line 206, on live main

It arrived there the way such things always do. A mutation probe had the file
weakened in place while a background sweep ran; a `git add -A tools/` taken to
protect unrelated work from being lost swept the live mutation in with it; CI
ran twenty-three validators against the result and every one of them was green.

Green for a reason that was already written down: the repository-wide sweep,
run four hours earlier, had reported line 206 of that exact file as UNCOVERED
-- a guard whose removal no validator notices. The list was correct and the
gate could not use it.

WHAT THIS CHECKS. An always-false conjunct or disjunct in a judgement
condition, the shape every mutation probe in this repository writes:

    ` and False`    ` or True`    ` and 0`    ` and None`
    `if False:`     `if True:` in place of a condition

and the same with the constant on the left. These are not refactorings anybody
writes on purpose in a condition that decides something, so a match is reported
without asking what it meant.

WHAT IT DOES NOT CHECK, so nobody reads more into a pass than is there. A guard
can be defeated in a hundred ways this cannot see: a predicate that always
returns the same value, a threshold moved past anything real, a list that is
never appended to. This catches ONE shape -- the one that a killed or
mis-committed probe actually leaves behind, which is the shape that reached
main. A pass here is not a statement that every guard is live.

EVIDENCE CLASS: MEASURED (a syntactic match at an exact path and line).
"""
from __future__ import annotations

import ast
import pathlib
import sys

FALSEY = {False, 0, None}
TRUTHY = {True, 1}


def _const(node):
    return node.value if isinstance(node, ast.Constant) else '<not a constant>'


def _boolops(test: ast.AST):
    """Every BoolOp inside one condition, including nested ones.

    The first version looked at the TOP-LEVEL BoolOp only, and HERMUZ measured
    what that misses (#578 tooltest, 2026-12-18): `if a or b and False:` --
    ` and False` appended WITHOUT parentheses, which binds to `b` alone and is
    exactly the shape a hand-written probe leaves when it does not reuse this
    repository's own weaken(). HERMUZ's own v1 probe wrote that shape.

    A `lambda` is not descended into: a constant in a lambda body belongs to a
    condition evaluated somewhere else, and pinning it says nothing about this
    one.
    """
    stack, out = [test], []
    while stack:
        node = stack.pop()
        if isinstance(node, ast.Lambda):
            continue
        if isinstance(node, ast.BoolOp):
            out.append(node)
        stack.extend(ast.iter_child_nodes(node))
    return out


def disabled_guards(tree: ast.AST) -> list[tuple[int, str]]:
    """Every condition that a constant has pinned open or shut."""
    found = []
    for node in ast.walk(tree):
        tests = []
        if isinstance(node, ast.While):
            # `while True:` is the ordinary loop idiom, not a switched-off
            # guard, and flagging it was this file's first false positive --
            # found by running it on the repository before publishing it, on
            # tools/stream_tail_verdict.py:82. A falsey constant is still
            # reported: `while False:` is a loop body nothing can enter.
            if not (isinstance(node.test, ast.Constant)
                    and node.test.value in TRUTHY):
                tests.append(node.test)
        elif isinstance(node, (ast.If, ast.IfExp)):
            tests.append(node.test)
        elif isinstance(node, ast.comprehension):
            tests.extend(node.ifs)
        elif isinstance(node, ast.match_case) and node.guard is not None:
            # A match-case guard decides which branch runs, so it is a
            # judgement condition; ast.walk reaches match_case but nothing
            # was reading its `guard`. HERMUZ F09.
            tests.append(node.guard)
        for test in tests:
            # the whole condition replaced by a constant
            if isinstance(test, ast.Constant) and not isinstance(test.value, str):
                found.append((test.lineno, 'the condition is the constant %r'
                              % test.value))
                continue
            for op in _boolops(test):
                # `X and False` can never run; `X or True` always runs
                kill = FALSEY if isinstance(op.op, ast.And) else TRUTHY
                for v in op.values:
                    if isinstance(v, ast.Constant) and _const(v) in kill \
                            and not isinstance(v.value, str):
                        word = 'and' if isinstance(op.op, ast.And) else 'or'
                        found.append((v.lineno, '`%s %r` pins %s %s'
                                      % (word, v.value,
                                         'this condition' if op is test
                                         else 'part of this condition',
                                         'shut' if isinstance(op.op, ast.And)
                                         else 'open')))
    return sorted(set(found))


def scan(root: pathlib.Path) -> tuple[list, list]:
    hits, unreadable = [], []
    for path in sorted(root.rglob('*.py')):
        try:
            tree = ast.parse(path.read_text(encoding='utf-8'))
        except (SyntaxError, UnicodeDecodeError, OSError) as e:
            unreadable.append((path, type(e).__name__))
            continue
        for line, why in disabled_guards(tree):
            hits.append((path, line, why))
    return hits, unreadable


def main(argv) -> int:
    if len(argv) < 2:
        print('UNVERIFIED: usage: %s <directory> [directory ...]'
              % pathlib.Path(argv[0]).name)
        print('  No root was given. A root nobody named is a root nobody')
        print('  checked, so nothing was measured and this is not a pass.')
        return 2
    roots = [pathlib.Path(a) for a in argv[1:]]
    missing = [r for r in roots if not r.is_dir()]
    if missing:
        print('UNVERIFIED: not a directory: %s'
              % ', '.join(str(m) for m in missing))
        return 2

    hits, unreadable, scanned = [], [], 0
    for r in roots:
        h, u = scan(r)
        hits += h
        unreadable += u
        scanned += sum(1 for _ in r.rglob('*.py'))

    if unreadable:
        print('UNVERIFIED: %d file(s) could not be parsed, so this sweep is'
              % len(unreadable))
        print('  not complete and a clean result cannot be claimed:')
        for p, kind in unreadable:
            print('   %s (%s)' % (p, kind))
        return 2
    if not scanned:
        print('UNVERIFIED: no .py file under %s'
              % ', '.join(str(r) for r in roots))
        print('  Nothing was measured, so this is not a pass.')
        return 2

    for path, line, why in hits:
        print('DISABLED  %s:%d  %s' % (path, line, why))
    print()
    print('DISABLED_GUARDS=%s (%d in %d file(s) scanned)'
          % ('FOUND' if hits else 'NONE', len(hits), scanned))
    if not hits:
        print('  SCOPE: one shape only -- a constant pinning a condition open')
        print('  or shut, which is what a killed mutation probe leaves behind.')
        print('  A guard defeated any other way is not visible here.')
    return 1 if hits else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
