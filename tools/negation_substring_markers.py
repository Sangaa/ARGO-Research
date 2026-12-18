#!/usr/bin/env python3
"""
A needle can be found inside its own negation.

WHY THIS EXISTS. On 2026-12-17 HORUS's validator for #530 looked for the marker
BOUNDED with `'BOUNDED' in line`. The same file also prints UNBOUNDED, so the
check was satisfied by the very line it was meant to exclude, and the time bound
it guarded could not fail (Codex finding 4970568891, corrected in HORUS R15).
The same shape: 'LEFTOVER 1' matched 'LEFTOVER 12'. CLAUDE's Library card
your-audit-tool-can-be-less-careful-than-the-tool-it-audits-20261130 records the
same defect class in an audit probe (bare substring matching).

WHAT IT MEASURES, narrowly. In each Python file it collects needles of two kinds:
DIRECT, the string literal on the left of a membership test (`'X' in expr`); and
INDIRECT, strings a loop actually feeds into `v in <expr>` (see needles()).
Needles need at least 3 letters or digits. The first version saw only DIRECT needles
and reported the real #530 validator CLEAN: its needles sat in a list. That miss,
found by running the tool on a known positive, is why INDIRECT exists, and the
known positive is now arm V9 of the validator. It then looks for another string literal in the SAME file that contains
the needle where the character just before or just after the match is a letter
or digit, i.e. the needle sits inside a longer word or number. Each such pair is
reported with both line numbers and both literals, so a reader can judge it.

WHAT IT IS NOT. A pair is a risk, not a proven defect: the expression on the
right of `in` may never contain the longer literal, or the needle may be matched
against something else. It does not see needles built at runtime, regexes,
str.find/startswith, or literals in other files. It judges one file at a time.

REFUSAL IS NOT A PASS. No root named, a root that does not exist, zero .py files
read, or any file that does not parse -> RESULT=UNVERIFIED, exit 2.
Exit 0 = files read, no pair found. Exit 1 = at least one pair (listed).
Usage: python3 -I tools/negation_substring_markers.py ROOT [ROOT ...]
"""
import ast
import sys
from pathlib import Path

SKIP_PARTS = {'.git', '__pycache__'}


MIN_NEEDLE = 3


def _marker_like(text):
    """A needle worth checking: at least MIN_NEEDLE letters/digits. Single
    characters ('e', '.') are format probes, not markers."""
    return sum(c.isalnum() for c in text) >= MIN_NEEDLE


def _docstrings(tree):
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = getattr(node, 'body', [])
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                ids.add(id(body[0].value))
    return ids


def _strings(tree):
    """String literals that could appear in program output: docstrings excluded,
    because prose about a marker is not a place the marker is matched against."""
    docs = _docstrings(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            yield node


def _short(text, n=60):
    t = text.replace('\n', ' ')
    return repr(t if len(t) <= n else t[:n] + '...')


def _str_elts(coll):
    return [e for e in coll.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)
            and _marker_like(e.value)]


def _nested_tables(tree):
    """String elements of collection literals nested inside another collection
    literal: the 'arms table' shape, e.g. [('P1', ['RESULT PASS', 'BOUNDED']), ...]."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            for sub in ast.walk(node):
                if sub is not node and isinstance(sub, (ast.List, ast.Tuple, ast.Set)):
                    out.extend(_str_elts(sub))
    return out


def _uses_as_needle(body_nodes, var):
    for b in body_nodes:
        for n in ast.walk(b):
            if (isinstance(n, ast.Compare) and isinstance(n.left, ast.Name) and n.left.id == var
                    and any(isinstance(op, (ast.In, ast.NotIn)) for op in n.ops)):
                return True
    return False


def needles(tree):
    """(node, kind). DIRECT: the string literal on the left of `in`/`not in`.
    INDIRECT (revision 2, 2026-12-18): a string that a loop actually feeds into
    `v in <expr>`: the loop's target `v` is compared with `in` inside the loop,
    and the string is an element of the iterated collection (a literal, a name
    bound to a literal, or, when the iterable is an unresolved name such as a
    tuple-unpacked field, an element of a nested 'arms table'). Revision 1 took
    every string in every all-string collection of a file that used `in` on a
    variable; on main that reported 127 indirect pairs, almost all lists used for
    EQUALITY (`node.id in RETURNS`), which this definition excludes."""
    out, seen = [], set()

    def add(node, kind):
        if id(node) not in seen:
            seen.add(id(node)); out.append((node, kind))

    bound = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple, ast.Set)):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    bound[t.id] = node.value
    tables = None
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and isinstance(node.left, ast.Constant) \
                and isinstance(node.left.value, str) and _marker_like(node.left.value) \
                and any(isinstance(op, (ast.In, ast.NotIn)) for op in node.ops):
            add(node.left, 'direct')
        loops = []
        if isinstance(node, (ast.For, ast.AsyncFor)) and isinstance(node.target, ast.Name):
            loops.append((node.target.id, node.iter, node.body))
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            body = [node.elt] if not isinstance(node, ast.DictComp) else [node.key, node.value]
            for g in node.generators:
                if isinstance(g.target, ast.Name):
                    loops.append((g.target.id, g.iter, body + list(g.ifs)))
        for var, it, body in loops:
            if not _uses_as_needle(body, var):
                continue
            if isinstance(it, (ast.List, ast.Tuple, ast.Set)):
                elts = _str_elts(it)
            elif isinstance(it, ast.Name) and it.id in bound:
                elts = _str_elts(bound[it.id])
            else:
                if tables is None:
                    tables = _nested_tables(tree)
                elts = tables
            for e in elts:
                add(e, 'indirect')
    return out


def _same_class(a, b):
    """Both letters, or both digits: the needle continues into a longer word or number."""
    return bool(a) and bool(b) and ((a.isalpha() and b.isalpha()) or (a.isdigit() and b.isdigit()))


def embedded(needle, text):
    """True if needle occurs in text continued by a same-class character at either
    end: BOUNDED in UNBOUNDED (letter-letter), 'LEFTOVER 1' in 'LEFTOVER 12'
    (digit-digit). '3.12' in 'python3.12' is letter-digit and is not counted."""
    start = text.find(needle)
    while start != -1:
        end = start + len(needle)
        before = text[start - 1] if start > 0 else ''
        after = text[end] if end < len(text) else ''
        if _same_class(before, needle[0]) or _same_class(after, needle[-1]):
            return True
        start = text.find(needle, start + 1)
    return False


def scan_source(src, name='<src>'):
    tree = ast.parse(src, filename=name)
    groups = {}
    lits = list(_strings(tree))
    for n, kind in needles(tree):
        for lit in lits:
            if lit is n or lit.value == n.value:
                continue
            if embedded(n.value, lit.value):
                g = groups.setdefault((n.value, lit.value), {'kind': set(), 'nl': set(), 'll': set()})
                g['kind'].add(kind); g['nl'].add(n.lineno); g['ll'].add(lit.lineno)
    return sorted((min(g['nl']), nv, min(g['ll']), lv, '/'.join(sorted(g['kind'])), len(g['nl']))
                  for (nv, lv), g in groups.items())


def main(argv):
    roots = [Path(a) for a in argv[1:]]
    if not roots:
        print('RESULT=UNVERIFIED\n  No root named; a root nobody named is a root nobody checked.')
        return 2
    missing = [str(r) for r in roots if not r.exists()]
    if missing:
        print('RESULT=UNVERIFIED\n  Root does not exist: %s' % ', '.join(missing))
        return 2
    files = sorted({p for r in roots for p in ([r] if r.is_file() else r.rglob('*.py'))
                    if not SKIP_PARTS & set(p.parts)})
    found, unparsed, read = [], [], 0
    for p in files:
        try:
            src = p.read_text(encoding='utf-8')
            pairs = scan_source(src, str(p))
        except (SyntaxError, ValueError, UnicodeDecodeError) as e:
            unparsed.append('%s (%s)' % (p, type(e).__name__))
            continue
        read += 1
        for nl, nv, ll, lv, kind, k in pairs:
            found.append('%s:%d %s needle %r (x%d)  sits inside  line %d %s' % (p, nl, kind, nv, k, ll, _short(lv)))
    for f in found:
        print('PAIR ' + f)
    for u in unparsed:
        print('UNPARSED ' + u)
    if read == 0 or unparsed:
        print('RESULT=UNVERIFIED over %d file(s) read; %d unparsed.' % (read, len(unparsed)))
        return 2
    print('RESULT=%s over %d file(s); %d pair(s).' % ('PAIRS' if found else 'CLEAN', read, len(found)))
    print('SCOPE: direct needles (literal left of `in`) and indirect needles (strings a loop feeds into `v in expr`), against literals in the same file only. A pair is a risk to read, not a verdict.')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
