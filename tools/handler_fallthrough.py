#!/usr/bin/env python3
"""A name bound only inside a `try` body, read after a handler that neither binds it nor leaves.

    python3 -I -B handler_fallthrough.py ROOT [ROOT ...]
        exit 0  nothing of these classes in what was scanned
        exit 1  at least one flag
        exit 2  UNVERIFIED -- nothing was read, a named root contributed nothing,
                or a file would not parse, so a clean result would cover files
                nobody read

Why this exists. On 2026-12-17 a repair to arm (B) of
`reviews-cross-lane/claude_rev_certificate_portability.py` bound `tree` inside the
`try` that parses a file and then read it under `if tree is not None:` without ever
assigning `None`. On an unparseable input the arm therefore raised `NameError` if that
file was reached first, and otherwise judged it by the PREVIOUS file's AST -- hiding a
real instance of the very defect the arm exists to find. Arm (A), eleven lines above,
falls back to a text scan and says so in its own comment: "Never drop a file silently
... and SAY SO." The review that found it
(`reviews-cross-lane/CLAUDE_REV_PORTABILITY_B_UNPARSED_2026-12-17.md`) closed by naming
what it had not run: whether any other certificate in this repository carries the same
shape. This runs that sweep.

The classes, all three of them the same bug seen from different sides:

    F1  NAMEERROR      the name has no binding anywhere before the `try` in its scope,
                       so a falling-through handler leaves the later read on an unbound
                       name: `NameError` at run time.
    F2  STALE          the name does have an earlier binding in the scope, so the later
                       read silently uses a value that does not belong to this input.
    F3  LOOP_CARRIED   the `try` is inside a loop, so the later read uses the previous
                       iteration's value. This is F1 on the first pass and F2 after it,
                       and it is the shape that actually shipped.

What is NOT flagged, because each is a correct way to write it:

  * a handler that leaves -- `continue`, `break`, `return`, `raise`, or a call to
    `sys.exit`/`os._exit`/`exit`/`quit`;
  * a handler that leaves through a MODULE-LOCAL helper which itself always leaves --
    resolved by fixpoint, because `unverified(...)` wrapping `sys.exit(2)` is how this
    repository's own scanners refuse, and a detector that cannot see one line of
    indirection would flag every one of them;
  * a handler that binds the name itself (the `tree = None` repair);
  * a read that happens only in the `else:` clause, which runs only when no handler did.

Undecidable tails are reported as UNDECIDED and named, never counted as a flag and
never dropped: a verdict needs something to have been read.
"""
import ast
import os
import sys

EXITERS = {('sys', 'exit'), ('os', '_exit'), ('os', 'abort')}
BARE_EXITERS = {'exit', 'quit'}

# Calls that certainly hand control back. Kept deliberately small: anything not
# listed and not resolvable to a module-local helper is UNDECIDED, never FALLS,
# because inventing a flag is worse than naming an open question.
RETURNS = {
    'print', 'len', 'open', 'sorted', 'str', 'int', 'float', 'bool', 'repr',
    'format', 'type', 'isinstance', 'getattr', 'min', 'max', 'sum', 'list',
    'dict', 'set', 'tuple', 'enumerate', 'range', 'abs', 'round',
}
RETURNS_METHODS = {
    'append', 'add', 'update', 'extend', 'write', 'pop', 'get', 'setdefault',
    'join', 'format', 'strip', 'split', 'insert', 'sort', 'flush',
}

LEAVES, FALLS, UNDECIDED = 'LEAVES', 'FALLS', 'UNDECIDED'


class Unreadable(Exception):
    pass


def _call_name(node):
    """('sys','exit') for sys.exit(...), ('', 'foo') for foo(...), else None."""
    if not isinstance(node, ast.Call):
        return None
    f = node.func
    if isinstance(f, ast.Name):
        return ('', f.id)
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
        return (f.value.id, f.attr)
    return None


def _bound_names(stmts):
    """Names this list of statements can bind, looked at as a whole."""
    out = set()
    for s in stmts:
        for n in ast.walk(s):
            if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
                out.add(n.id)
            elif isinstance(n, ast.NamedExpr) and isinstance(n.target, ast.Name):
                out.add(n.target.id)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names:
                    out.add((a.asname or a.name).split('.')[0])
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out.add(n.name)
    return out


BLOCK_FIELDS = ('body', 'orelse', 'finalbody', 'handlers')


def _header_nodes(s):
    """The parts of a statement evaluated BEFORE it binds anything.

    Everything except the nested blocks: a `for` iterable, an `if`/`while` test,
    an assignment's value, a `with` items. Reads there still see the old binding.
    """
    out = []
    for field, value in ast.iter_fields(s):
        if field in BLOCK_FIELDS:
            continue
        if isinstance(value, list):
            out.extend(v for v in value if isinstance(v, ast.AST))
        elif isinstance(value, ast.AST):
            out.append(value)
    # An assignment target is a Store, so including it is harmless; an AugAssign
    # target is a genuine read and is included for exactly that reason.
    return out


def _first_live_read(stmts, name):
    """Line where `name` is first READ in these statements, or None.

    A read that happens after the name has been re-bound in the same block is a
    read of the NEW binding, not of the one the `try` made. Measured false
    positive, found by this tool's own sweep before it shipped, 2026-12-17:
    `polygon-lattice-walks/reviews/claude_rev_toto_r14_r15_probe.py` binds `d`
    inside a `try` and then re-binds it as a `for` target 10 lines later; every
    later read belongs to the loop. Scanning for the word alone reports that as
    a defect, which is the regex-is-not-a-parse error in a different costume.
    """
    for s in stmts:
        rebinds = name in _bound_names([s])
        # When a statement re-binds the name, only its HEADER is evaluated with
        # the old binding still in force. `for a, b, c, d in product(...)` binds
        # `d` before its body runs, so every `d` in the body is the loop's.
        scope = _header_nodes(s) if rebinds else [s]
        read_line = None
        for part in scope:
            for n in ast.walk(part):
                if isinstance(n, ast.Name) and n.id == name \
                        and isinstance(n.ctx, ast.Load):
                    ln = getattr(n, 'lineno', None)
                    if ln is not None and (read_line is None or ln < read_line):
                        read_line = ln
        if read_line is not None:
            return read_line                    # read before any re-binding
        if rebinds:
            return None                         # re-bound before ever being read
    return None


def _read_names(stmts):
    out = set()
    for s in stmts:
        for n in ast.walk(s):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                out.add(n.id)
    return out


def _has_break(loop):
    """A `break` belonging to THIS loop, not to one nested inside it."""
    for n in ast.walk(loop):
        if isinstance(n, ast.Break):
            return True                         # conservative: assume it is ours
    return False


class Terminates:
    """Does a block always leave? Module-local helpers resolved by fixpoint."""

    def __init__(self, tree):
        self.funcs = {}
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.funcs.setdefault(n.name, n)
        self.memo = {}

    def _exits_via_call(self, node, stack):
        name = _call_name(node)
        if name is None:
            return UNDECIDED
        if name in EXITERS or (name[0] == '' and name[1] in BARE_EXITERS):
            return LEAVES
        if name[0] == '' and name[1] in self.funcs:
            return self.func_leaves(name[1], stack)
        if name[0] == '' and name[1] in RETURNS:
            return FALLS
        if name[0] != '' and name[1] in RETURNS_METHODS:
            return FALLS
        # A call we cannot resolve may raise, may exit, may return. Saying FALLS
        # here would invent a flag; saying LEAVES would hide one.
        return UNDECIDED

    def func_leaves(self, fname, stack=()):
        if fname in stack:                      # recursion: not decided here
            return UNDECIDED
        if fname in self.memo:
            return self.memo[fname]
        fn = self.funcs[fname]
        self.memo[fname] = UNDECIDED            # guard against re-entry
        # Inside a called function, `return` hands control BACK to the caller, so
        # it does not leave the caller's block. Only raising or exiting does.
        self.memo[fname] = self.block(fn.body, stack + (fname,), ret_leaves=False)
        return self.memo[fname]

    def block(self, stmts, stack=(), ret_leaves=True):
        if not stmts:
            return FALLS
        verdict = FALLS
        for s in stmts:                         # an early leave decides the block
            v = self.stmt(s, stack, ret_leaves)
            if v == LEAVES:
                return LEAVES
            if v == UNDECIDED:
                verdict = UNDECIDED
        return verdict

    def stmt(self, s, stack=(), ret_leaves=True):
        if isinstance(s, ast.Raise):
            return LEAVES
        if isinstance(s, (ast.Return, ast.Continue, ast.Break)):
            return LEAVES if ret_leaves else FALLS
        if isinstance(s, ast.Expr):
            return self._exits_via_call(s.value, stack)
        if isinstance(s, ast.If):
            a = self.block(s.body, stack, ret_leaves)
            b = self.block(s.orelse, stack, ret_leaves) if s.orelse else FALLS
            if a == LEAVES and b == LEAVES:
                return LEAVES
            if UNDECIDED in (a, b):
                return UNDECIDED
            return FALLS
        if isinstance(s, (ast.With, ast.AsyncWith)):
            return self.block(s.body, stack, ret_leaves)
        if isinstance(s, (ast.For, ast.AsyncFor)):
            # A loop over a finite iterable ends and control continues. Even if
            # its body leaves on every iteration, an empty iterable falls
            # through -- and "can this handler fall through?" is the question.
            # Measured: calling this UNDECIDED is what let the founding instance
            # (`claude_rev_certificate_portability.py`, whose handler ends in a
            # `for lit in ...`) escape this detector's first draft.
            return FALLS
        if isinstance(s, ast.While):
            test_true = isinstance(s.test, ast.Constant) and bool(s.test.value)
            if test_true and not _has_break(s):
                return LEAVES                   # `while True:` with no break
            return FALLS
        if isinstance(s, (ast.Try, ast.Match)):
            return UNDECIDED                    # not decided by this pass
        if isinstance(s, ast.Assign) and isinstance(s.value, ast.Call):
            v = self._exits_via_call(s.value, stack)
            return UNDECIDED if v == UNDECIDED else (LEAVES if v == LEAVES else FALLS)
        return FALLS                            # pass, assign, print, append, assert


def _scopes(tree):
    """(scope node, its own statement body) for module and every function."""
    yield tree, tree.body
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield n, n.body


def _blocks(body):
    """Every statement list reachable from a scope body, with its loop depth."""
    stack = [(body, 0)]
    while stack:
        blk, depth = stack.pop()
        yield blk, depth
        for s in blk:
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue                        # its own scope
            d = depth + 1 if isinstance(s, (ast.For, ast.While, ast.AsyncFor)) else depth
            for field in ('body', 'orelse', 'finalbody'):
                sub = getattr(s, field, None)
                if isinstance(sub, list) and sub:
                    stack.append((sub, d))
            for h in getattr(s, 'handlers', []) or []:
                stack.append((h.body, d))


def scan_tree(tree):
    """[(lineno, class, detail)] for one parsed module."""
    term = Terminates(tree)
    out, undecided = [], []
    for scope, body in _scopes(tree):
        for blk, depth in _blocks(body):
            for i, s in enumerate(blk):
                if not isinstance(s, ast.Try):
                    continue
                after = blk[i + 1:]
                if not after:
                    continue
                read_after = _read_names(after)
                if not read_after:
                    continue
                in_try = _bound_names(s.body) & read_after
                if not in_try:
                    continue
                before = _bound_names(blk[:i])
                # a parameter is bound on entry, so it is never unbound
                params = set()
                if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    a = scope.args
                    for x in list(a.posonlyargs) + list(a.args) + list(a.kwonlyargs):
                        params.add(x.arg)
                    if a.vararg:
                        params.add(a.vararg.arg)
                    if a.kwarg:
                        params.add(a.kwarg.arg)
                for h in s.handlers:
                    verdict = term.block(h.body)
                    hbound = _bound_names(h.body)
                    live = {}
                    for n in sorted(in_try):
                        if n in hbound:
                            continue
                        ln = _first_live_read(after, n)
                        if ln is not None:
                            live[n] = ln
                    if not live:
                        continue
                    names = sorted(live)
                    exc = ast.unparse(h.type) if h.type is not None else 'bare except'
                    detail_tail = ('handler catches %s and binds none of %s; read at'
                                   ' line %s' % (exc, ', '.join(names),
                                                 ', '.join(str(live[n]) for n in names)))
                    if verdict == UNDECIDED:
                        undecided.append((h.lineno, 'U?', detail_tail))
                        continue
                    if verdict == LEAVES:
                        continue
                    if depth > 0:
                        cls = 'F3'
                    elif any(n not in before and n not in params for n in names):
                        cls = 'F1'
                    else:
                        cls = 'F2'
                    out.append((h.lineno, cls, detail_tail))
    return out, undecided


def scan_file(path):
    try:
        with open(path, encoding='utf-8') as fh:
            src = fh.read()
        tree = ast.parse(src)
    except (SyntaxError, OSError, UnicodeDecodeError) as exc:
        raise Unreadable('%s: %s' % (path, type(exc).__name__)) from exc
    return scan_tree(tree)


def _walk_roots(roots):
    files, missing, empty = [], [], []
    for r in roots:
        if not os.path.exists(r):
            missing.append(r)
            continue
        found = []
        if os.path.isfile(r):
            if r.endswith('.py'):
                found.append(r)
        else:
            for dirpath, dirnames, filenames in os.walk(r):
                dirnames[:] = [d for d in sorted(dirnames)
                               if d not in ('.git', '__pycache__')]
                for fn in sorted(filenames):
                    if fn.endswith('.py'):
                        found.append(os.path.join(dirpath, fn))
        if not found:
            empty.append(r)
        files.extend(found)
    return sorted(set(files)), missing, empty


def main(argv):
    roots = argv[1:]
    if not roots:
        print('UNVERIFIED: usage: %s ROOT [ROOT ...]' % os.path.basename(argv[0]))
        print('A scan with no named root is not an absence result.')
        return 2
    files, missing, empty = _walk_roots(roots)
    flagged, undecided, unreadable, scanned = [], [], [], 0
    for p in files:
        try:
            found, undec = scan_file(p)
        except Unreadable as exc:
            unreadable.append(str(exc))
            continue
        scanned += 1
        for ln, cls, why in found:
            flagged.append((p, ln, cls, why))
        for ln, cls, why in undec:
            undecided.append((p, ln, cls, why))

    for p, ln, cls, why in flagged:
        print('%s  %s:%d  %s' % (cls, p, ln, why))
    for p, ln, cls, why in undecided:
        print('%s  %s:%d  %s' % (cls, p, ln, why))

    print('\nSCANNED %d file(s) in %d root(s); flagged %d; undecided %d'
          % (scanned, len(roots), len(flagged), len(undecided)))
    # Name the roots first. Reporting only "nothing was read" while staying
    # silent about WHICH root contributed nothing is the same silence this
    # detector exists to refuse -- caught by handler_fallthrough_validate.py
    # before this tool was published, 2026-12-17.
    if missing or empty:
        for r in missing:
            print('UNVERIFIED: named root does not exist: %s' % r)
        for r in empty:
            print('UNVERIFIED: named root contributed no Python file: %s' % r)
        return 2
    if not scanned:
        print('UNVERIFIED: no Python file was read. This is not an absence result.')
        return 2
    if unreadable:
        print('UNVERIFIED: %d file(s) would not parse, so a clean result would cover'
              ' files nobody read:' % len(unreadable))
        for u in unreadable:
            print('   %s' % u)
        return 2
    print('RESULT=' + ('FLAGGED' if flagged else 'CLEAN')
          + ' over the files scanned. This bounds the three classes above --'
            ' a name bound only in a `try` body and read after a handler that'
            ' neither binds it nor leaves -- and nothing else.')
    return 1 if flagged else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
