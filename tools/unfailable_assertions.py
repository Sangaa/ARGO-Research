#!/usr/bin/env python3
"""Find assertions that cannot fail.

A test suite's value is its ability to print FAIL when the premise is false.
This finds checks that structurally cannot do that, by AST, not by text match.

    python3 -I unfailable.py <root> [<root> ...]

Classes, each reported with the exact line:

  U1  a truth-valued argument that is a literal constant
      check(True, ...), assert 1, self.assertTrue(True)
  U2  a condition short-circuited by a constant-true operand
      assert x == y or True       -- the comparison is dead
  U3  a condition defeated by a constant-false operand under `and`
      assert x == y and False     -- always fails, equally uninformative
  U4  an assertion whose condition is a bare comparison of two literals
      assert 1 == 1
  U5  an assert-style HELPER that never looks at the condition it is given, so
      every call to it is silent whatever the condition evaluates to
      def check(cond, label=""): pass
  U6  a condition that FOLDS to a constant although it is not written as one
      assert not False;  assert "a message";  assert [1];  assert bool(True)
      assert x == 2 if False else True;  check(not False, "label")
      Found by attacking this detector rather than by scanning code with it:
      seven such shapes passed version 2 untouched, while it reported zero
      flags over 1,034 files. The count measured output, not detection.
  U7  a membership assertion whose answer is already fixed where the container
      was built: a literal container bound in the same scope, never mutated and
      never handed to anything, against a subject that provably equals none of
      its elements
      scoped = {(key, 'stock-v1'): v};  check((key, 'release-v1') not in scoped)
      Found in use, not by construction: horus-cycle-exchange/
      horus_transfer_scope_r10.py:78 is exactly that, and its label claims the
      scoped cache prevents aliasing while nothing in the run is consulted. Only
      the `not in` direction is reported, for U1/U3's reason -- a decidably
      false `in` fails loudly, and only silence hides anything.

  U8  a constant-true verdict handed to a VERDICT HELPER DEFINED IN THIS FILE
      say(True, "label", "%d of %d" % (a, b))
      U1 misses this twice over: the helper is not in ASSERT_NAMES, and even for
      a listed name U1 excuses a constant first argument whenever any OTHER
      argument carries state -- which is every `check(True, label, detail)`.
      The helper is recognised structurally rather than by name: it branches on
      its first parameter and has a failure path (raise, exit, or append to a
      name it does not own). Found on 2026-12-15 by this seat shipping one, in a
      review certificate, in the house that built this tool to find them.
      It also flags the guard-then-record idiom -- `if not x: unverified(...)`
      and then `say(True, "x holds")` -- deliberately. The property there IS
      checked, by the guard; what cannot fail is the PRINTED ROW, which claims a
      PASS it does not test. The repair is to pass the condition to the verdict,
      not to add a second check. Measured 2026-12-15 over 424 files: 4 such call
      sites, all in review certificates, none in the CI scope.

U8 accepts only the boolean `True`, by identity. `require(1, ...)` and
`check("yes", ...)` are therefore NOT flagged: a truthy int or string is the
ordinary first argument of ordinary functions, and treating it as a verdict
produced 112 false positives out of 116 flags across this repository. That is a
deliberate known gap, measured, not an oversight.

Known gaps, bound by tests rather than by prose: a helper that DOES read its
condition but discards the verdict, a failure swallowed by a bare except, and a
test that runs and asserts the wrong thing -- the larger problem, and the one an
external reviewer exposed by hand. U7 is deliberately intraprocedural, so the
sibling shape -- a membership assertion over the RESULT OF A CALL whose own body
drops the subject before scoring (horus-cycle-exchange/
horus_tag_retrieval_r12.py's removed-target control, reported in that lane's
review) -- is NOT detected and is not claimed to be. See
tests/test_unfailable_assertions.py.

Exit 1 if anything is flagged. Standard library only.
"""
import ast
import os
import sys

ASSERT_NAMES = {"assert_", "assertTrue", "assertIs", "assertEqual", "check",
                "assert_true", "expect", "require", "verify"}
CONST_TRUE = (True, 1)


def _is_bool_const(node, truthy=None):
    """A literal True/False/1/0 only. A string literal is NOT a condition --
    label-first APIs such as check("label", cond) put a string in args[0], and
    counting it as constant-true was the first round's false-positive source."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (bool, int)) \
            and not isinstance(node.value, str):
        if truthy is None:
            return True
        return bool(node.value) is truthy
    return False


def _all_literal(nodes):
    return bool(nodes) and all(isinstance(n, ast.Constant) for n in nodes)


_FOLDABLE_CALLS = {"bool", "len", "int", "float", "str", "abs", "all", "any"}
_MISSING = object()


def fold(node):
    """Constant-fold a condition. Returns the value, or _MISSING if it depends
    on program state. Deliberately narrow: only shapes a reader would still
    call 'a constant written the long way round'."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        vals = [fold(e) for e in node.elts]
        return _MISSING if any(v is _MISSING for v in vals) else vals
    if isinstance(node, ast.Dict):
        if any(fold(k) is _MISSING or fold(v) is _MISSING
               for k, v in zip(node.keys, node.values) if k is not None):
            return _MISSING
        return {"n": len(node.keys)} if node.keys else {}
    if isinstance(node, ast.UnaryOp):
        v = fold(node.operand)
        if v is _MISSING:
            return _MISSING
        try:
            if isinstance(node.op, ast.Not):
                return not v
            if isinstance(node.op, ast.USub):
                return -v
            if isinstance(node.op, ast.UAdd):
                return +v
        except TypeError:
            return _MISSING
        return _MISSING
    if isinstance(node, ast.BoolOp):
        vals = [fold(v) for v in node.values]
        if any(v is _MISSING for v in vals):
            return _MISSING
        out = vals[0]
        for v in vals[1:]:
            out = (out or v) if isinstance(node.op, ast.Or) else (out and v)
        return out
    if isinstance(node, ast.Compare):
        left = fold(node.left)
        rights = [fold(c) for c in node.comparators]
        if left is _MISSING or any(r is _MISSING for r in rights):
            return _MISSING
        cur = left
        for op, r in zip(node.ops, rights):
            try:
                if isinstance(op, ast.Eq):
                    ok = cur == r
                elif isinstance(op, ast.NotEq):
                    ok = cur != r
                elif isinstance(op, ast.Lt):
                    ok = cur < r
                elif isinstance(op, ast.LtE):
                    ok = cur <= r
                elif isinstance(op, ast.Gt):
                    ok = cur > r
                elif isinstance(op, ast.GtE):
                    ok = cur >= r
                else:
                    return _MISSING
            except TypeError:
                return _MISSING
            if not ok:
                return False
            cur = r
        return True
    if isinstance(node, ast.IfExp):
        t = fold(node.test)
        if t is _MISSING:
            return _MISSING
        return fold(node.body) if t else fold(node.orelse)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
            and node.func.id in _FOLDABLE_CALLS and not node.keywords:
        args = [fold(a) for a in node.args]
        if any(a is _MISSING for a in args):
            return _MISSING
        try:
            return getattr(__builtins__, node.func.id)(*args) \
                if not isinstance(__builtins__, dict) \
                else __builtins__[node.func.id](*args)
        except Exception:
            return _MISSING
    return _MISSING


def _is_call_data(node):
    """In a CALL, args[0] may be a label or test input rather than a condition.
    Only two shapes are safely read as a condition there: a literal True/False,
    and an expression that had to be folded (a negation, a boolean operator, a
    comparison, a conditional, a foldable builtin). A bare string, number or
    container literal is data.

    The container case was a measured false positive, found 2026-12-15 by this
    very gate step before it merged: `self.check([{"seq": 0, ...}])` in
    tests/test_session_cycle_guard.py, where `check` runs the tool under test
    and the list is its input. The repository-wide sweep had not seen that file
    -- it arrived in #303-#319 after the sweep was taken, which is also why the
    "0 in 1,034" figure quoted at the time should not be reused as current."""
    if isinstance(node, ast.Constant):
        return not isinstance(node.value, bool)
    return isinstance(node, (ast.Tuple, ast.List, ast.Set, ast.Dict))


class Unreadable(Exception):
    """A file that would not parse. Counting it as clean is the same defect this
    tool finds, one level up: TOTO showed (#325, 2026-12-15) that the sibling
    gate reported PASS over a path that does not exist, and this tool had half
    the same hole -- it refused an empty scan but called an unparsable file
    clean."""


def _reports_failure(fn):
    """Does this function have a failure path -- raise, exit, or append to a name
    it does not own? A verbosity flag does none of these; a verdict helper does."""
    owned = {a.arg for a in fn.args.args} | {a.arg for a in fn.args.kwonlyargs}
    for n in ast.walk(fn):
        if isinstance(n, ast.Raise):
            return True
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    owned.add(t.id)
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name) and f.id == "exit":
                return True
            if isinstance(f, ast.Attribute):
                if f.attr == "exit":
                    return True
                if f.attr == "append" and isinstance(f.value, ast.Name) \
                        and f.value.id not in owned:
                    return True
    return False


def _branches_on(fn, param):
    """Is `param` the thing a branch in `fn` turns on?"""
    for n in ast.walk(fn):
        test = None
        if isinstance(n, (ast.If, ast.IfExp)):
            test = n.test
        elif isinstance(n, ast.Assert):
            test = n.test
        if test is None:
            continue
        if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            test = test.operand
        for m in ast.walk(test):
            if isinstance(m, ast.Name) and m.id == param:
                return True
    return False


def verdict_helpers(tree):
    """Functions in THIS file whose first parameter is a verdict: branched on,
    with a failure path. Named structurally, so a project's own `say`, `ok` or
    `record` is covered without being added to any list."""
    found = {}
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        args = fn.args.args
        if not args:
            continue
        first = args[0].arg
        if first in ("self", "cls"):
            if len(args) < 2:
                continue
            first = args[1].arg
        if _branches_on(fn, first) and _reports_failure(fn):
            found[fn.name] = first
    return found
_MUTATORS = {"update", "add", "append", "extend", "setdefault", "pop", "insert",
             "clear", "popitem", "remove", "discard", "__setitem__"}


def _scope_nodes(scope):
    """Every node lexically inside `scope` but not inside a nested function or
    class, so a name is resolved where it is actually bound."""
    out = []
    stack = list(ast.iter_child_nodes(scope))
    while stack:
        n = stack.pop()
        out.append(n)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        stack.extend(ast.iter_child_nodes(n))
    return out


def _cannot_equal(a, b):
    """True only when two expressions provably cannot be equal at run time.
    Unknown is always answered False, so an undecidable pair never flags.

    Equality is Python's, never type identity. The first version of this helper
    also answered True when the two constants had different TYPES, which is a
    false proof: `True == 1`, `1 == 1.0` and `0 == False` all hold, so
    `s = {(True, 'x')}; assert (1, 'x') not in s` was reported as 'cannot fail'
    when it actually raises AssertionError -- the detector's own defect, with
    the verdict inverted. Found at head 0526789c by HORUS's independent runtime
    check (FALSE_PROOFS 4 OF 7) and reproduced here before repair; the
    cross-type cases are now regression controls in
    tests/test_unfailable_assertions.py and check_unfailable_validate.py."""
    if isinstance(a, ast.Constant) and isinstance(b, ast.Constant):
        try:
            return a.value != b.value
        except Exception:
            return False
    if isinstance(a, ast.Tuple) and isinstance(b, ast.Tuple):
        # AST arity is not runtime arity once anything is unpacked: `(*(1, 2),)`
        # has one element in the tree and two at run time, so comparing lengths
        # or positions proves nothing. `(*(1, 2),) == (1, 2)` holds while the
        # length test called them provably unequal -- a third inverted verdict
        # from this helper (SEMER, head 07f75f8c), reproduced here as 3 false
        # proofs of 7 before repair. Forfeited rather than modelled; one
        # genuinely unequal starred pair loses its proof as a result.
        if any(isinstance(x, ast.Starred) for x in (*a.elts, *b.elts)):
            return False
        if len(a.elts) != len(b.elts):
            return True
        return any(_cannot_equal(x, y) for x, y in zip(a.elts, b.elts))
    return False


# Names a binder stores as a STRING rather than as a Name node. Missing these is
# how `match [4]:\n  case seen:` rebinds a container without any Name in Store ctx.
_STRING_BINDERS = (
    (ast.ExceptHandler, "name"), (ast.FunctionDef, "name"),
    (ast.AsyncFunctionDef, "name"), (ast.ClassDef, "name"), (ast.arg, "arg"),
    (ast.alias, "asname"), (ast.alias, "name"),
)
for _m in ("MatchAs", "MatchStar"):
    if hasattr(ast, _m):
        _STRING_BINDERS += ((getattr(ast, _m), "name"),)
if hasattr(ast, "MatchMapping"):
    _STRING_BINDERS += ((ast.MatchMapping, "rest"),)


# Names through which the running namespace can be rewritten without the AST ever
# mentioning the container again. `globals()['seen'] = [4]` and `exec('seen = [4]')`
# both leave an inventory holding one Store and one Load, so a lexical inventory
# alone cannot see them (SEMER, head 5db59cce, confirmed by executing the detector
# rather than tracing it). Forfeiting on these spellings is a floor, not a proof:
# the residual bound is stated in _fixed_container's contract.
_DYNAMIC_NAMESPACE = {"globals", "locals", "vars", "exec", "eval", "setattr",
                      "__dict__", "compile"}


def _binds_by_string(n, name):
    for cls, field in _STRING_BINDERS:
        if isinstance(n, cls) and getattr(n, field, None) == name:
            return True
    return False


def _fixed_container(name, scope, upto, allowed_loads=()):
    """The literal container `name` holds at line `upto`, or None.

    None -- 'the contents are not knowable here' -- is returned for every event
    that could change what the name holds, and the inventory is deliberately
    over-broad: over-forfeiting only loses flags, while under-forfeiting inverts
    a verdict, which is the worst output this tool can produce.

    Three inverted verdicts were found here by independent review before merge,
    each through a door the previous repair did not close:

      * reading only the asserted NAME's mutations missed `alias = seen;
        alias.append(3)` (SEMER, head 34a23b1c) -- so ANY Load now forfeits;
      * `_scope_nodes` stops at nested functions, so a closure that FILLS the
        container was invisible to that repair (CLAUDE #367, head f69a5df0) --
        so the inventory now walks the scope's whole subtree, closures included;
      * counting bindings by AST node type missed destructured targets, `:=`
        and `match`/`case` capture, none of which Load the name (HERMUZ, head
        f69a5df0) -- so bindings are counted by Store/Del context plus the
        binders that store a name as a string.

    A fifth boundary is forfeited rather than solved: a lexical inventory cannot
    establish runtime namespace fixity at all, so any mention of `globals`,
    `locals`, `vars`, `exec`, `eval`, `setattr`, `compile` or `__dict__` in the
    scope forfeits the answer (SEMER, head 5db59cce). That is a FLOOR, not a
    proof -- `getattr(__builtins__, 'ex' + 'ec')` defeats it, and so does any
    other indirection. **U7's soundness is bound to code that does not rewrite
    its own namespace dynamically**, and that bound is a property of the class,
    not a bug left open.

    The unrelated-target control (`other, extra = [4], None`) stays flagged, so
    the inventory did not buy soundness by refusing everything."""
    full = list(ast.walk(scope))
    for n in full:
        if isinstance(n, ast.Name) and n.id in _DYNAMIC_NAMESPACE:
            return None                   # the namespace may be rewritten at run time
        if isinstance(n, ast.Attribute) and n.attr in _DYNAMIC_NAMESPACE:
            return None
    bindings, container = 0, None
    for n in full:
        if isinstance(n, ast.Name) and n.id == name:
            if isinstance(n.ctx, ast.Load):
                if id(n) not in allowed_loads:
                    return None           # alias, closure read, mutation, capture
            else:
                bindings += 1             # Store or Del, however it is spelled
        elif _binds_by_string(n, name):
            return None                   # except/match/def/param/import as <name>
        elif isinstance(n, (ast.Global, ast.Nonlocal)) and name in n.names:
            return None
    if bindings != 1:
        return None
    # Invalidation is deliberately broad, but ORIGIN SELECTION must be lexical.
    # Using the whole subtree for both let a CHILD function's unrelated local
    # `seen = []` become evidence for a free variable the parent only reads, so
    # `seen = [4]; def f(): (def g(): seen = []); assert 4 not in seen` was
    # reported unfailable while it raises (HERMUZ, head 9fbbca27, 2 false proofs
    # of 3). The scope of observation is not the scope of authority over state.
    for n in _scope_nodes(scope):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 \
                and isinstance(n.targets[0], ast.Name) \
                and n.targets[0].id == name and n.lineno < upto \
                and isinstance(n.value, (ast.Dict, ast.Set, ast.List, ast.Tuple)):
            container = n.value
    return container


def _membership_fixed_false(t, scope):
    """`<subject> not in <name>` that is already decided where <name> was built."""
    if scope is None or not (isinstance(t, ast.Compare) and len(t.ops) == 1
                             and isinstance(t.ops[0], ast.NotIn)
                             and isinstance(t.comparators[0], ast.Name)):
        return None
    cont = _fixed_container(t.comparators[0].id, scope,
                            getattr(t, "lineno", 10 ** 9),
                            allowed_loads={id(t.comparators[0])})
    if cont is None:
        return None
    elements = cont.keys if isinstance(cont, ast.Dict) else cont.elts
    if any(e is None for e in elements):              # {**other} -- contents unknown
        return None
    if not all(_cannot_equal(t.left, e) for e in elements):
        return None
    return len(elements)


def scan_file(path):
    try:
        src = open(path, encoding="utf-8", errors="replace").read()
        tree = ast.parse(src)
    except (SyntaxError, OSError) as exc:
        raise Unreadable(f"{path}: {type(exc).__name__}") from exc
    out = []

    def test_of(node):
        """The truth-valued expression a node asserts on, or None."""
        if isinstance(node, ast.Assert):
            return node.test
        if isinstance(node, ast.Call):
            name = None
            if isinstance(node.func, ast.Name):
                name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                name = node.func.attr
            if name in ASSERT_NAMES and node.args:
                return node.args[0]
        return None

    # U5: an assert-style helper whose body never references its first parameter
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and \
                node.name in ASSERT_NAMES and node.args.args:
            first = node.args.args[0].arg
            if first in ("self", "cls") and len(node.args.args) > 1:
                first = node.args.args[1].arg
            used = any(isinstance(n, ast.Name) and n.id == first
                       for n in ast.walk(node))
            if not used:
                out.append((node.lineno, "U5",
                            f"helper '{node.name}' never reads '{first}': "
                            "every call is silent"))

    scope_of = {}
    for scope in [tree] + [n for n in ast.walk(tree)
                           if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
        for n in _scope_nodes(scope):
            scope_of.setdefault(id(n), scope)

    for node in ast.walk(tree):
        t = test_of(node)
        if t is None:
            continue
        is_call = isinstance(node, ast.Call)
        ln = getattr(t, "lineno", getattr(node, "lineno", 0))

        if _is_bool_const(t, True):
            # For a call, args[0] may be a label, not the condition. Only flag
            # when NO argument carries program state, so nothing is being tested.
            if not is_call or _all_literal(node.args):
                out.append((ln, "U1", "constant-true condition: cannot fail"))
            continue
        if _is_bool_const(t, False):
            # The fail-marker idiom -- `assert False, "msg"`, or `check(False,
            # "the API should have refused this")` after a call expected to
            # raise -- is correct practice on an unreachable path, so a
            # constant-FALSE condition is never reported. The asymmetry with
            # U1 is deliberate and is the whole point: a constant-true
            # assertion passes in silence, a constant-false one fails loudly,
            # and only silence hides anything.
            #
            # Measured false positive, 2026-12-15, found by this gate step
            # before it merged: active-perception/sufficiency-interface-r01/
            # test_sufficiency.py:250 uses exactly that idiom through a helper.
            continue
        if isinstance(t, ast.BoolOp):
            vals = t.values
            if isinstance(t.op, ast.Or) and any(_is_bool_const(v, True) for v in vals):
                out.append((ln, "U2", "`or <constant true>` defeats the condition"))
                continue
            if isinstance(t.op, ast.And) and any(_is_bool_const(v, False) for v in vals):
                out.append((ln, "U3", "`and <constant false>` defeats the condition"))
                continue
        if isinstance(t, ast.Compare) and isinstance(t.left, ast.Constant) and \
                all(isinstance(c, ast.Constant) for c in t.comparators):
            out.append((ln, "U4", "compares literals only: no program state tested"))
            continue

        n_elems = _membership_fixed_false(t, scope_of.get(id(node)))
        if n_elems is not None:
            out.append((ln, "U7",
                        "membership is already decided where the container was "
                        "built (%d element(s), none can equal the subject): "
                        "cannot fail" % n_elems))
            continue

        # U6: written as an expression, but folds to a constant anyway.
        if is_call and _is_call_data(t):
            continue                      # a label or test input, not a condition
        v = fold(t)
        if v is not _MISSING:
            verdict = "cannot fail" if v else "always fails"
            out.append((ln, "U6",
                        f"condition folds to the constant {v!r}: {verdict}"))
    # U8: a constant-true verdict handed to a verdict helper defined in this file.
    helpers = verdict_helpers(tree)
    already = {ln for ln, _cls, _msg in out}
    if helpers:
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            name = node.func.id if isinstance(node.func, ast.Name) else (
                node.func.attr if isinstance(node.func, ast.Attribute) else None)
            if name not in helpers:
                continue
            arg = node.args[0]
            ln = getattr(arg, "lineno", getattr(node, "lineno", 0))
            if ln in already:
                continue                      # U1 or U6 already named this line
            # STRICTLY the boolean True, not merely a truthy literal. A truthy
            # STRING is the common first argument of ordinary functions -- a key,
            # a name, a label. Accepting those, as the first version of U8 did,
            # produced 116 flags over 424 files of which only 4 were real -- 112
            # false positives on ordinary functions such as
            # feature_score('fx_basis', ...), solve('N', ...), forecast_xau(spot).
            # Measured 2026-12-15, before this class was offered to anyone, which
            # is why the test is identity against True rather than truthiness.
            folded = arg.value if isinstance(arg, ast.Constant) else fold(arg)
            if folded is not True:
                continue
            out.append((ln, "U8",
                        f"constant-true verdict to '{name}', whose first parameter "
                        f"'{helpers[name]}' is the condition: the row cannot fail"))

    # one report per (line, class): an assert whose test is itself a call is
    # reached twice by ast.walk, which double-counted the first round.
    seen = set()
    uniq = []
    for item in out:
        key = (item[0], item[1])
        if key not in seen:
            seen.add(key)
            uniq.append(item)
    return uniq


def main(argv):
    roots = [a for a in argv[1:] if not a.startswith("-")]
    if not roots:
        print("UNVERIFIED: no root given. Pass the directories or files to scan.")
        return 2
    files = 0
    unreadable = []
    missing = []
    empty = []
    flagged = []
    for root in roots:
        # Same policy as the sibling gate, and for the same measured reason:
        # HORUS found (2026-12-15) that a clean file beside a MISSING root, or
        # beside an EMPTY directory, answered CLEAN -- while the output line
        # said "1 file(s) in 2 root(s)" and nothing used the discrepancy.
        if not os.path.exists(root):
            missing.append(root)
            continue
        if os.path.isfile(root):
            targets = [root]
        else:
            targets = [os.path.join(d, f)
                       for d, _, fs in os.walk(root)
                       for f in fs if f.endswith(".py")]
        if not targets:
            empty.append(root)
        for p in sorted(targets):
            try:
                found = scan_file(p)
            except Unreadable as exc:
                unreadable.append(str(exc))
                continue
            files += 1
            for ln, cls, why in found:
                flagged.append((p, ln, cls, why))
    for p, ln, cls, why in flagged:
        print(f"{cls}  {p}:{ln}  {why}")
    print(f"\nSCANNED {files} file(s) in {len(roots)} root(s); flagged {len(flagged)}")
    if not files:
        # `unreadable` was collected above and, on this path, used to be
        # discarded: a directory holding one unparsable file printed "no Python
        # file was read", which tells a reader there was nothing there when
        # there was something it could not read. The refusal was right and the
        # reason was wrong, and the evidence for the right reason had already
        # been gathered. Found 2026-12-18 by the validator written for this
        # tool, arm R3.
        for u in unreadable:
            print(f"UNVERIFIED: could not read: {u}")
        if unreadable:
            print(f"UNVERIFIED: {len(unreadable)} file(s) were present and could "
                  f"NOT be parsed, and no other Python file was read, so this "
                  f"sweep measured nothing. That is different from there being "
                  f"no Python here.")
        else:
            print("UNVERIFIED: no Python file was read. This is not an absence "
                  "result.")
        return 2
    if missing or empty:
        for r in missing:
            print(f"UNVERIFIED: named root does not exist: {r}")
        for r in empty:
            print(f"UNVERIFIED: named root contributed no Python file: {r}")
        return 2
    if unreadable:
        print(f"UNVERIFIED: {len(unreadable)} file(s) could not be parsed, so a"
              " clean result would cover files nobody read:")
        for u in unreadable:
            print(f"   {u}")
        return 2
    print("RESULT=" + ("FLAGGED" if flagged else "CLEAN")
          + " over the files scanned. This bounds unfailable assertions of the"
            " eight classes above, and nothing else.")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
