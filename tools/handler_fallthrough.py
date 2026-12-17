#!/usr/bin/env python3
"""A name bound only inside a `try` body, read after a handler that neither binds it nor leaves.

    python3 -I -B handler_fallthrough.py ROOT [ROOT ...]
        exit 0  this pass matched no candidate -- NOT a clean bill; see below
        exit 1  at least one candidate, each to be read at source
        exit 2  UNVERIFIED -- nothing was read, a named root contributed nothing,
                a directory could not be listed, or a file would not parse

WHAT THIS TOOL DOES NOT CLAIM. It does not certify that a tree is free of this
defect class, and `exit 0` is not an absence result. Three rounds of external
review on PR #474 found fifteen reachable shapes this detector answered with
silence or with a wrong flag. All fifteen are fixed and each is pinned by an arm
in handler_fallthrough_validate.py -- and nothing establishes that a fourth
round would find none. Deciding whether a handler leaves is a reachability
question; this is an AST pattern match, and the gap between the two is where
every one of the fifteen lived. So the default is conservative: what cannot be
decided is UNDECIDED and named, and the absence of candidates is reported as
"this pass matched nothing", never as clean.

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
# There is deliberately no RETURNS_METHODS table any more. Judging `x.get()` by
# the NAME `get` is not knowledge of what `x` is: a user class whose `get` raises
# made this detector report a candidate on safe code. Reported by an external
# reviewer on PR #474 and reproduced before it was accepted, 2026-12-17. An
# attribute call this pass cannot resolve is UNDECIDED -- which reports the site
# as a question instead of a flag, and that is the honest trade.

LEAVES, FALLS, UNDECIDED = 'LEAVES', 'FALLS', 'UNDECIDED'

# `except*` parses as TryStar on 3.11+. Matching only ast.Try silently excluded
# every exception-group handler -- reported by an external reviewer on PR #474.
TRY_NODES = (ast.Try, ast.TryStar) if hasattr(ast, 'TryStar') else (ast.Try,)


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


COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


DEFERRED = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)


def _eager_parts(n):
    """The parts of a definition evaluated where it is written, body aside."""
    out = []
    for field in ('decorator_list', 'bases', 'keywords', 'returns'):
        v = getattr(n, field, None)
        if isinstance(v, list):
            out.extend(x for x in v if isinstance(x, ast.AST))
        elif isinstance(v, ast.AST):
            out.append(v)
    a = getattr(n, 'args', None)
    if isinstance(a, ast.arguments):
        out.extend(x for x in list(a.defaults) + list(a.kw_defaults)
                   if isinstance(x, ast.AST))
    return out


def _comprehension_locals(node):
    """Names a comprehension binds in its own scope."""
    out = set()
    for gen in node.generators:
        for n in ast.walk(gen.target):
            if isinstance(n, ast.Name):
                out.add(n.id)
    return out


def _outside_comprehensions(root, _loads=False):
    """Nodes of `root`, with comprehension-LOCAL bindings excluded.

    `witness.assess(repo, *(claim[k] for k in keys))` binds `k` only inside the
    generator expression, so a later `for k in keys` elsewhere is unrelated --
    a measured false positive of this tool's second revision. But skipping the
    whole comprehension node loses the reads it makes of ENCLOSING names, and
    `return [x for x in tree]` is an ordinary instance of this defect class:
    reported by an external reviewer on PR #474 and reproduced before it was
    accepted. So the node is walked, and only its own targets are hidden.
    """
    stack, out = [(root, frozenset())], []
    while stack:
        n, shadowed = stack.pop()
        if isinstance(n, ast.Name) and n.id in shadowed:
            continue                            # the comprehension's own target
        out.append(n)
        if isinstance(n, COMPREHENSIONS):
            shadowed = shadowed | _comprehension_locals(n)
        if isinstance(n, DEFERRED):
            # A nested def's BODY runs later, in its own scope: `tree = 123`
            # inside an unused helper binds nothing here, and `return tree`
            # inside one reads nothing here. Only the eagerly evaluated parts --
            # decorators, defaults, annotations, bases -- belong to this scope.
            # Measured FALSE POSITIVE of this tool's third revision, reported by
            # an external reviewer on PR #474 and reproduced before it was
            # accepted, 2026-12-17.
            for child in _eager_parts(n):
                stack.append((child, shadowed))
            continue
        for child in ast.iter_child_nodes(n):
            stack.append((child, shadowed))
    return out


def _bound_names(stmts):
    """Names this list of statements can bind, looked at as a whole."""
    out = set()
    for s in stmts:
        for n in _outside_comprehensions(s):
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


DEFINITE_BIND = (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Import,
                 ast.ImportFrom, ast.For, ast.AsyncFor, ast.With, ast.AsyncWith,
                 ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def _exhaustive_branches_bind(s, name):
    """An `if`/`else` whose BOTH arms definitely bind the name.

    `if recover: tree = 1 / else: tree = 2` leaves the name bound on every path,
    so a later read is safe. Scanning each arm separately and discarding the
    result reported a candidate on safe code -- reported by an external reviewer
    on PR #474 and reproduced before it was accepted, 2026-12-17.
    """
    if not isinstance(s, ast.If) or not s.orelse:
        return False
    return _block_binds(s.body, name) and _block_binds(s.orelse, name)


def _block_binds(stmts, name):
    for st in stmts:
        if _definitely_binds(st, name) or _exhaustive_branches_bind(st, name):
            return True
    return False


def _definitely_binds(s, name):
    """Does this statement bind `name` on EVERY path through itself?

    Only a top-level binding counts. A binding nested inside an `if`, a `try`,
    a handler or a loop body may not happen, so it cannot be used to argue that
    a later read is safe -- possible is not definite.
    """
    if not isinstance(s, DEFINITE_BIND):
        return False
    targets = []
    if isinstance(s, ast.AugAssign):
        return False                            # reads before it stores
    if isinstance(s, ast.AnnAssign) and s.value is None:
        # `tree: int` is an annotation, not an assignment: Python binds nothing.
        # Reported by an external reviewer on PR #474 and reproduced before it
        # was accepted, 2026-12-17.
        return False
    if isinstance(s, ast.Assign):
        targets = list(s.targets)
    elif isinstance(s, ast.AnnAssign):
        targets = [s.target]
    elif isinstance(s, (ast.For, ast.AsyncFor)):
        targets = [s.target]
    elif isinstance(s, (ast.With, ast.AsyncWith)):
        targets = [it.optional_vars for it in s.items if it.optional_vars]
    elif isinstance(s, (ast.Import, ast.ImportFrom)):
        return any((a.asname or a.name).split('.')[0] == name for a in s.names)
    elif isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        # `try: from numba import njit / except Exception: def njit(...)` is the
        # commonest correct shape in this repository's numerical code: the
        # handler SUPPLIES the fallback. Measured false positive of this tool's
        # own second revision, found by reading its flags at source, 2026-12-17.
        return s.name == name
    for t in targets:
        for n in ast.walk(t):
            if isinstance(n, ast.Name) and n.id == name:
                return True
    return False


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


def _bound_before(scope_body, try_stmt):
    """Names bound EARLIER in the scope than this `try`, by source position.

    Bindings from enclosing blocks count -- `result = None` two lines above the
    `if` that holds the `try` makes a later read stale rather than unbound --
    but a binding that comes AFTER the `try` does not, which is the whole
    difference between F1 and F2. Position is the cheap proxy for reachability
    here; it decides the symptom label only, never whether a flag is raised.
    """
    cut = getattr(try_stmt, 'lineno', 0)
    out = set()
    for st in scope_body:
        if st is try_stmt:
            continue
        for n in _outside_comprehensions(st):
            if getattr(n, 'lineno', 10 ** 9) >= cut:
                continue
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


def _nested_blocks(s):
    """The statement lists nested inside this statement, its own scope aside."""
    if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return []
    out = []
    for field in ('body', 'orelse', 'finalbody'):
        sub = getattr(s, field, None)
        if isinstance(sub, list) and sub:
            out.append(sub)
    for h in getattr(s, 'handlers', []) or []:
        if h.body:
            out.append(h.body)
    return out


def _load_line(root, name):
    """Lowest line where `name` is READ in this subtree.

    `tree += 1` reads the old value and Python spells that target `Store`, so a
    ctx test alone misses it. Reported by an external reviewer on PR #474 and
    reproduced before it was accepted, 2026-12-17 -- against a comment of mine
    that already claimed an AugAssign target was counted.
    """
    best = None
    nodes = _outside_comprehensions(root)
    for n in nodes:
        if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name) \
                and n.target.id == name:
            ln = getattr(n, 'lineno', None)
            if ln is not None and (best is None or ln < best):
                best = ln
    for n in nodes:
        if isinstance(n, ast.Name) and n.id == name and isinstance(n.ctx, ast.Load):
            ln = getattr(n, 'lineno', None)
            if ln is not None and (best is None or ln < best):
                best = ln
    return best


def _terminating_stmt(s):
    """An `Expr` call to a known exiter, or a bare `raise`: nothing follows it."""
    if isinstance(s, ast.Raise):
        return True
    if isinstance(s, ast.Expr):
        nm = _call_name(s.value)
        return nm is not None and (nm in EXITERS
                                   or (nm[0] == '' and nm[1] in BARE_EXITERS))
    return False


def _first_live_read(stmts, name):
    """Line where `name` is first read while the `try`'s binding still stands.

    Walked block by block rather than by a flat `ast.walk`, because a nested
    block may re-bind the name before reading it. Two measured false positives of
    this tool's own revisions drove each half, both found by reading its flags at
    source rather than by argument, 2026-12-17:

      * a later `with open(...) as fh:` re-binds `fh` inside a `with` block, so
        `fh.write(...)` beneath it is the NEW binding
        (`claude_rev_horus_r01c_r03_bounds.py`);
      * a re-binding that is itself conditional -- `if recover: tree = None` --
        does NOT make the later read safe, so it must not stop the scan
        (reported by an external reviewer on PR #474).

    A definite binding ends this path; a conditional one does not -- but an
    `if`/`else` whose BOTH arms bind the name is definite, which is a third
    false positive the same reviewer reported on round five.
    """
    for s in stmts:
        ln = None
        for part in _header_nodes(s):           # evaluated before s binds
            found = _load_line(part, name)
            if found is not None and (ln is None or found < ln):
                ln = found
        if ln is not None:
            return ln
        if _definitely_binds(s, name) or _exhaustive_branches_bind(s, name):
            return None                         # this path is re-bound
        nested = _nested_blocks(s)
        if nested:
            for blk in nested:
                found = _first_live_read(blk, name)
                if found is not None:
                    return found
        else:
            found = _load_line(s, name)
            if found is not None:
                return found
        if _terminating_stmt(s):
            # `sys.exit(2)` in the continuation makes every later read
            # unreachable; its own arguments were already scanned above.
            # Measured FALSE POSITIVE of this tool's fourth revision, reported by
            # an external reviewer on PR #474 and reproduced before it was
            # accepted, 2026-12-17.
            return None
    return None


def _read_names(stmts):
    out = set()
    for s in stmts:
        for n in ast.walk(s):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                out.add(n.id)
    return out


CONTAINER_CALLS = {'list', 'dict', 'set', 'bytearray'}
CONTAINER_METHODS = {
    'append', 'extend', 'insert', 'add', 'update', 'clear', 'sort', 'reverse',
    'setdefault', 'discard', 'remove', 'pop', 'get', 'keys', 'values', 'items',
    'copy', 'count', 'index',
}


def _container_names(bodies):
    """Names a scope assigns ONLY a list/dict/set display, hence resolvable.

    The reviewer's own remedy for judging a call by its method name: restrict the
    assumption to receivers established to have the expected implementation. A
    name assigned `[]` here and never anything else is such a receiver; anything
    else stays UNDECIDED. This is what keeps `unparsed.append(...)` -- the
    founding instance's own handler -- a flag rather than a question, without
    assuming that every `.get()` in the house belongs to a dict.
    """
    good, bad = set(), set()

    def classify(target, value):
        if isinstance(target, ast.Name):
            ok = isinstance(value, (ast.List, ast.Dict, ast.Set))
            if not ok:
                nm = _call_name(value) if isinstance(value, ast.Call) else None
                ok = nm is not None and nm[0] == '' and nm[1] in CONTAINER_CALLS
            (good if ok else bad).add(target.id)
        elif isinstance(target, (ast.Tuple, ast.List)):
            vals = value.elts if isinstance(value, (ast.Tuple, ast.List)) else None
            for i, el in enumerate(target.elts):
                classify(el, vals[i] if vals and i < len(vals) else None)

    for body in bodies:
        for st in body:
            for n in _outside_comprehensions(st):
                if isinstance(n, ast.Assign):
                    for t in n.targets:
                        classify(t, n.value)
                elif isinstance(n, (ast.AnnAssign, ast.AugAssign)) \
                        and isinstance(n.target, ast.Name):
                    bad.add(n.target.id)
                elif isinstance(n, (ast.For, ast.AsyncFor)):
                    for x in ast.walk(n.target):
                        if isinstance(x, ast.Name):
                            bad.add(x.id)
    return good - bad


def _is_generator(fn):
    """A `yield` belonging to this function, nested definitions excluded."""
    stack = list(fn.body)
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(n, (ast.Yield, ast.YieldFrom)):
            return True
        stack.extend(ast.iter_child_nodes(n))
    return False


def _returns_to_caller(fn):
    """Can this function hand control BACK to its caller?

    'yes' / 'no' / 'undecided'. A `return` whose expression is itself a
    terminating call never reaches the caller, because Python evaluates the
    expression first: `return sys.exit(2)` raises SystemExit. Treating every
    `return` as a hand-back was a measured FALSE POSITIVE of this tool's fourth
    revision, reported by an external reviewer on PR #474 and reproduced before
    it was accepted, 2026-12-17.
    """
    for n in ast.walk(fn):
        if isinstance(n, TRY_NODES) and getattr(n, 'finalbody', None):
            # `try: return / finally: raise` never reaches the caller. Deciding
            # which wins needs real flow analysis, so this is UNDECIDED.
            # Reported by an external reviewer on PR #474, 2026-12-17.
            return 'undecided'
    stack, verdict = list(fn.body), 'no'
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(n, ast.Return):
            if n.value is None:
                return 'yes'
            name = _call_name(n.value)
            if name is not None and (name in EXITERS
                                     or (name[0] == '' and name[1] in BARE_EXITERS)):
                pass                            # evaluated first; never returns
            elif isinstance(n.value, ast.Call):
                verdict = 'undecided'           # an unresolved call may exit
            else:
                return 'yes'
        for child in ast.iter_child_nodes(n):
            stack.append(child)
    return verdict


def _has_break(loop):
    """A `break` belonging to THIS loop, not to one nested inside it."""
    for n in ast.walk(loop):
        if isinstance(n, ast.Break):
            return True                         # conservative: assume it is ours
    return False


class Terminates:
    """Does a block always leave? Module-local helpers resolved by fixpoint."""

    def __init__(self, tree):
        self.funcs, self.coroutines, self.async_funcs = {}, set(), {}
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                    and _is_generator(n):
                # Calling a generator function only BUILDS a generator; its body
                # never runs, so a `raise` inside it leaves nothing. Reported by
                # an external reviewer on PR #474 and reproduced before it was
                # accepted, 2026-12-17.
                self.coroutines.add(n.name)
                continue
            if isinstance(n, ast.AsyncFunctionDef):
                self.async_funcs.setdefault(n.name, n)
                # Calling an async def without awaiting it only CREATES a
                # coroutine; its body never runs, so a `raise` or `sys.exit`
                # inside it leaves nothing. Reported by an external reviewer on
                # PR #474 and reproduced before it was accepted, 2026-12-17.
                self.coroutines.add(n.name)
            elif isinstance(n, ast.FunctionDef):
                self.funcs.setdefault(n.name, n)
        self.memo = {}
        self.shadow = frozenset()
        self.containers = frozenset()

    def _exits_via_call(self, node, stack):
        if isinstance(node, ast.Await):
            # `await refuse()` DOES run the body, unlike a bare `refuse()`.
            inner = _call_name(node.value)
            if inner is not None and inner[0] == '' and inner[1] in self.async_funcs:
                return self.func_leaves(inner[1], stack, self.async_funcs)
            return UNDECIDED
        name = _call_name(node)
        if name is None:
            return UNDECIDED
        if name in EXITERS or (name[0] == '' and name[1] in BARE_EXITERS):
            return LEAVES
        if name[0] == '' and name[1] in self.shadow:
            # A parameter or local of the same name is not the module-level
            # helper. Reported by an external reviewer on PR #474 and
            # reproduced before it was accepted, 2026-12-17.
            return UNDECIDED
        if name[0] == '' and name[1] in self.coroutines:
            return FALLS                        # a coroutine object, not a run
        if name[0] == '' and name[1] in self.funcs:
            return self.func_leaves(name[1], stack)
        if name[0] == '' and name[1] in RETURNS:
            return FALLS
        if name[0] != '' and name[0] in self.containers \
                and name[1] in CONTAINER_METHODS:
            return FALLS                        # receiver resolved to a container
        # A call we cannot resolve may raise, may exit, may return. Saying FALLS
        # here would invent a flag; saying LEAVES would hide one.
        return UNDECIDED

    def func_leaves(self, fname, stack=(), table=None):
        table = self.funcs if table is None else table
        key = (id(table), fname)
        if fname in stack:                      # recursion: not decided here
            return UNDECIDED
        if key in self.memo:
            return self.memo[key]
        fn = table[fname]
        self.memo[key] = UNDECIDED              # guard against re-entry
        # Inside a called function, `return` hands control BACK to the caller, so
        # it does not leave the caller's block. A helper that CAN return on any
        # path therefore cannot be claimed to always leave, even if another path
        # exits: `if not fatal: return` followed by `sys.exit(2)` returns to its
        # caller whenever `fatal` is false. Reported by an external reviewer on
        # PR #474 and reproduced before it was accepted, 2026-12-17.
        back = _returns_to_caller(fn)
        if back == 'yes':
            self.memo[key] = FALLS
            return self.memo[key]
        if back == 'undecided':
            self.memo[key] = UNDECIDED
            return self.memo[key]
        self.memo[key] = self.block(fn.body, stack + (fname,), ret_leaves=False)
        return self.memo[key]

    def block(self, stmts, stack=(), ret_leaves=True, loop_ctl_leaves=True):
        if not stmts:
            return FALLS
        verdict = FALLS
        for s in stmts:                         # an early leave decides the block
            v = self.stmt(s, stack, ret_leaves, loop_ctl_leaves)
            if v == LEAVES:
                return LEAVES
            if v == UNDECIDED:
                verdict = UNDECIDED
        return verdict

    def stmt(self, s, stack=(), ret_leaves=True, loop_ctl_leaves=True):
        if isinstance(s, ast.Raise):
            return LEAVES
        if isinstance(s, (ast.Continue, ast.Break)) and not loop_ctl_leaves:
            # `break` jumps to AFTER the loop and `continue` to its next
            # iteration: neither makes a read beyond the loop unreachable.
            # Reported by an external reviewer on PR #474 and reproduced before
            # it was accepted, 2026-12-17.
            return FALLS
        if isinstance(s, (ast.Return, ast.Continue, ast.Break)):
            if isinstance(s, ast.Return) and s.value is not None:
                # `return sys.exit(2)` evaluates the exit first, so it leaves
                # even when a plain `return` would hand control back.
                if self._exits_via_call(s.value, stack) == LEAVES:
                    return LEAVES
            return LEAVES if ret_leaves else FALLS
        if isinstance(s, ast.Expr):
            return self._exits_via_call(s.value, stack)
        if isinstance(s, ast.If):
            a = self.block(s.body, stack, ret_leaves, loop_ctl_leaves)
            b = (self.block(s.orelse, stack, ret_leaves, loop_ctl_leaves)
                 if s.orelse else FALLS)
            if a == LEAVES and b == LEAVES:
                return LEAVES
            if UNDECIDED in (a, b):
                return UNDECIDED
            return FALLS
        if isinstance(s, (ast.With, ast.AsyncWith)):
            # `with suppress(RuntimeError): raise RuntimeError(...)` consumes the
            # exception and falls through, so a body that leaves does NOT make
            # the `with` leave. Reported by an external reviewer on PR #474 and
            # reproduced before it was accepted, 2026-12-17.
            inner = self.block(s.body, stack, ret_leaves, loop_ctl_leaves)
            return UNDECIDED if inner == LEAVES else inner
        if isinstance(s, (ast.For, ast.AsyncFor)) and s.orelse \
                and not _has_break(s):
            # `for x in []: pass / else: raise` leaves on an empty iterable too:
            # the else clause runs whenever the loop completes without break.
            # Measured FALSE POSITIVE of this tool's third revision, reported by
            # an external reviewer on PR #474, 2026-12-17.
            return self.block(s.orelse, stack, ret_leaves, loop_ctl_leaves)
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
        if isinstance(s, TRY_NODES) or isinstance(s, ast.Match):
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
    """Every statement list in a scope, with its loop depth and its TAIL.

    The tail is what runs after this block finishes, inside the same scope. A
    `try` that is the last statement of an `if` body has no sibling after it,
    but the statements following the `if` still read whatever it bound -- so
    without the tail those instances are reported CLEAN. Reported by an external
    reviewer on PR #474 and reproduced before it was accepted, 2026-12-17.
    """
    stack = [(body, 0, [])]
    while stack:
        blk, depth, tail = stack.pop()
        yield blk, depth, tail
        for i, s in enumerate(blk):
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue                        # its own scope
            d = depth + 1 if isinstance(s, (ast.For, ast.While, ast.AsyncFor)) else depth
            sub_tail = list(blk[i + 1:]) + list(tail)
            for field in ('body', 'orelse', 'finalbody'):
                sub = getattr(s, field, None)
                if isinstance(sub, list) and sub:
                    stack.append((sub, d, sub_tail))
            for h in getattr(s, 'handlers', []) or []:
                stack.append((h.body, d, sub_tail))


def scan_tree(tree):
    """[(lineno, class, detail)] for one parsed module."""
    term = Terminates(tree)
    out, undecided = [], []
    for scope, body in _scopes(tree):
        # Names this scope binds itself shadow any module-level helper of the
        # same name, so the helper's verdict must not be applied inside it.
        if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)):
            a = scope.args
            term.shadow = frozenset(
                _bound_names(body)
                | {x.arg for x in list(a.posonlyargs) + list(a.args)
                   + list(a.kwonlyargs)}
                | ({a.vararg.arg} if a.vararg else set())
                | ({a.kwarg.arg} if a.kwarg else set()))
        else:
            term.shadow = frozenset()
        # Not minus `shadow`: shadow is about CALLEE names, and a local
        # container is exactly the receiver we want to resolve. Subtracting it
        # removed every local list and sent the founding instance back to
        # UNDECIDED -- caught by this tool's own validator, 2026-12-17.
        term.containers = frozenset(_container_names([tree.body, body]))
        term.memo.clear()
        for blk, depth, tail in _blocks(body):
            for i, s in enumerate(blk):
                if not isinstance(s, TRY_NODES):
                    continue
                # `finally` runs BEFORE the statements after the `try`, so its
                # reads and its definite bindings come first in the
                # continuation. Reported by an external reviewer on PR #474 and
                # reproduced before it was accepted, 2026-12-17.
                local_after = list(s.finalbody) + list(blk[i + 1:])
                after = local_after + list(tail)
                if not after:
                    continue
                read_after = _read_names(after)
                if not read_after:
                    continue
                in_try = _bound_names(s.body) & read_after
                if not in_try:
                    continue
                # Bindings from ENCLOSING blocks count too: `result = None`
                # before an `if` that contains the `try` makes the later read
                # stale, not unbound. Measured mislabelling of this tool's own
                # second revision (`cognitive_runtime_pilot/runtime.py` was
                # called F1 when its name is bound two lines above the `if`).
                before = _bound_before(body, s)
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
                    # A handler that only `break`s or `continue`s protects the
                    # rest of THIS block, never a read past the loop.
                    verdict_tail = term.block(h.body, loop_ctl_leaves=False)
                    hbound = {n for st in h.body for n in _bound_names([st])
                              if _definitely_binds(st, n)}
                    if h.name:
                        # `except ValueError as tree: tree = None` does NOT
                        # survive: Python clears the target name at handler exit,
                        # whatever was assigned to it. Reported by an external
                        # reviewer on PR #474 and reproduced before it was
                        # accepted, 2026-12-17.
                        hbound.discard(h.name)
                    live, use_verdict = {}, verdict
                    for n in sorted(in_try):
                        if n in hbound:
                            continue
                        ln = _first_live_read(local_after, n) if local_after else None
                        if ln is None and tail:
                            ln = _first_live_read(list(tail), n)
                            if ln is not None and verdict == LEAVES \
                                    and verdict_tail != LEAVES:
                                use_verdict = verdict_tail
                        if ln is not None:
                            live[n] = ln
                    if not live:
                        continue
                    names = sorted(live)
                    exc = ast.unparse(h.type) if h.type is not None else 'bare except'
                    detail_tail = ('handler catches %s and binds none of %s; read at'
                                   ' line %s' % (exc, ', '.join(names),
                                                 ', '.join(str(live[n]) for n in names)))
                    if use_verdict == UNDECIDED:
                        undecided.append((h.lineno, 'U?', detail_tail))
                        continue
                    if use_verdict == LEAVES:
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
    """(files, missing roots, empty roots, traversal errors).

    `os.walk` discards a directory it cannot list unless an `onerror` callback
    is given, so a root holding one readable file and one unreadable directory
    enumerates cleanly and the scan then reports CLEAN over files nobody read --
    the exact silence this detector exists to refuse, in the detector itself.
    Reported by an external reviewer on PR #474, reproduced under an
    unprivileged uid with a one-variable control (the subdirectory's mode),
    2026-12-17.
    """
    files, missing, empty, errors = [], [], [], []

    def on_walk_error(exc):
        errors.append('%s: %s' % (getattr(exc, 'filename', '?'),
                                  type(exc).__name__))

    for r in roots:
        if not os.path.exists(r):
            missing.append(r)
            continue
        found = []
        if os.path.isfile(r):
            if r.endswith('.py'):
                found.append(r)
        else:
            for dirpath, dirnames, filenames in os.walk(r, onerror=on_walk_error):
                dirnames[:] = [d for d in sorted(dirnames)
                               if d not in ('.git', '__pycache__')]
                for fn in sorted(filenames):
                    if fn.endswith('.py'):
                        found.append(os.path.join(dirpath, fn))
        if not found:
            empty.append(r)
        files.extend(found)
    return sorted(set(files)), missing, empty, errors


def main(argv):
    roots = argv[1:]
    if not roots:
        print('UNVERIFIED: usage: %s ROOT [ROOT ...]' % os.path.basename(argv[0]))
        print('A scan with no named root is not an absence result.')
        return 2
    files, missing, empty, walk_errors = _walk_roots(roots)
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
    if walk_errors:
        print('UNVERIFIED: %d director%s could not be read, so a clean result'
              ' would cover files nobody read:'
              % (len(walk_errors), 'y' if len(walk_errors) == 1 else 'ies'))
        for e in walk_errors:
            print('   %s' % e)
        return 2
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
    if flagged:
        print('RESULT=CANDIDATES over the files scanned. Each is a candidate to'
              ' be READ at source, not a confirmed defect: a guard this pass'
              ' cannot see -- one correlated with another variable -- makes some'
              ' of them unreachable.')
        return 1
    print('RESULT=NO_CANDIDATES_FOUND over the files scanned.')
    print('SCOPE: this is NOT a clean bill, and this tool does not issue one.'
          ' Three rounds of external review on PR #474 found FIFTEEN reachable'
          ' shapes it answered with silence or with a wrong flag -- suppressing'
          ' context managers, shadowed callees, deferred function bodies,'
          ' exception-group handlers, `finally` ordering, exception-target'
          ' deletion, and more. Each is fixed and pinned by an arm; nothing'
          ' establishes that the list is closed. Absence of candidates here'
          ' means this pass matched nothing, and no more than that.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
