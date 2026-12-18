#!/usr/bin/env python3
"""
A verdict taken from the last line of a captured stream is a verdict about
whoever wrote last.

WHY THIS EXISTS. Research #520 shipped a guard whose one new rule is "the
command's final status line must be exactly `OK`", implemented as

    lines  = [l for l in p.stderr.splitlines() if l.strip()]
    status = lines[-1].strip() if lines else '(none)'
    ...
    elif status != 'OK': why = 'NOT ALL EXECUTED: ' + status

The rule is right and its arms are load-bearing. The implementation is not
reading the runner's status line; it is reading the last non-empty line of the
whole process's stderr. Measured on 2026-12-17 (CLAUDE_REV_520_STATUS_LINE):
a module that writes a bare `OK` at interpreter exit turns a run with every
test skipped into `RESULT PASS`, and an honest run plus one `ResourceWarning`
at shutdown fails with that warning quoted as the status. Both directions come
from the same line: `[-1]`.

THE QUESTION THIS ANSWERS, narrowly, because a parser can answer it: for each
tracked `.py` under the root, is the LAST element of a captured stdout/stderr
stream used to DECIDE something -- it reaches a comparison, an `if`/`while`
test or an `assert` -- rather than only to describe
something in a message? Both populations are printed. A decision bound to the
tail of a stream is sound only while nothing else can write to that stream
after the producer, and nothing in this repository enforces that.

A WORD IS NOT A CALL, and this repository bought that lesson twice (the
`(B)` arm of the portability certificate counted the string "subprocess"
anywhere in a file, including in its own docstring and in a mock's target
string). So this detector does not grep for `[-1]`. It requires, through the
AST, that the subscripted value be a `splitlines()`/`split()` call whose
receiver chain names `stdout` or `stderr`, or a local name assigned from one.
`lines[-1]` where `lines` is a literal list is not a member, and is proved not
to be by an arm.

WHAT IT CANNOT TELL YOU. Whether a flagged decision is wrong -- an arms file
that builds its own fixture and asserts on the tail of a traceback it caused is
flagged and is fine. Whether a stream has exactly one writer. Whether an
anchored alternative exists. It reports a shape and names where it is; the
reading is the reviewer's. Anchoring is deliberately NOT inferred: guessing it
from a nearby `re.match` is how a detector invents its own false positives.

REFUSAL IS NOT A PASS. No root, a missing root, no `.py` file read, a file that
cannot be read, a file that will not parse, or an empty population -> exit 2
and UNVERIFIED, naming what was not read. A file that will not parse must not
be silently dropped from a population: that defect is recorded in this
repository at #474.

    python3 -I tools/stream_tail_verdict.py <repo-root>

Exit 0 = every site only describes.  1 = at least one site decides, or hands the
tail to a caller where this pass cannot follow it.  2 = UNVERIFIED (no verdict).
"""
import ast
import subprocess
import sys
from pathlib import Path

STREAMS = ('stdout', 'stderr')
SPLITTERS = ('splitlines', 'split')


def refuse(msg):
    print('UNVERIFIED:', msg)
    return 2


def tracked(root):
    p = subprocess.run(['git', '-C', str(root), 'ls-files', '-z', '*.py'],
                       capture_output=True, text=True)
    if p.returncode != 0:
        return None
    return sorted(root / n for n in p.stdout.split('\0') if n)


def names_a_stream(node, text_names=()):
    """True if the receiver chain of a call mentions .stdout or .stderr, or a local
    name this module already bound to one (`err = p.stderr` then `err.strip()`)."""
    while True:
        if isinstance(node, ast.Attribute):
            if node.attr in STREAMS:
                return True
            node = node.value
        elif isinstance(node, ast.Call):
            node = node.func
        elif isinstance(node, ast.Subscript):
            node = node.value
        elif isinstance(node, ast.BoolOp):          # (r.stdout or '')
            return any(names_a_stream(v, text_names) for v in node.values)
        elif isinstance(node, ast.IfExp):
            return (names_a_stream(node.body, text_names)
                    or names_a_stream(node.orelse, text_names))
        elif isinstance(node, ast.Name):
            return node.id in text_names
        else:
            return False


def is_stream_text(node, text_names=()):
    """An expression that evaluates to captured stream TEXT, not yet split."""
    return (not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                 and node.func.attr in SPLITTERS)
            and names_a_stream(node, text_names))


def is_stream_split(node, text_names=()):
    """`<...>.stderr[...].split*(...)` -- the call that produces the lines."""
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr in SPLITTERS and names_a_stream(node.func.value, text_names))


class Scan(ast.NodeVisitor):
    """One pass per module, in source order: bindings of captured stream text, then of
    the line lists split from it, then every last-element subscript of such a value,
    then whether that value reaches a decision in the same frame."""

    def __init__(self, rel):
        self.rel = rel
        self.text_names = {}     # name -> line, bound to captured stream TEXT
        self.line_names = {}     # name -> line, bound to the lines split from one
        self.tail_names = {}     # name -> the tail SITES it carries (a set of lines)
        self.tails = set()       # every tail site in the module
        # AUDIT ONLY, read by nothing that decides: the (line, column) of every
        # tail subscript this pass saw. The population above is keyed by LINE, so
        # two reads on one line collapse into one entry; this set is what lets the
        # run MEASURE that collapse instead of asserting it does not happen.
        self.tail_sites = set()  # (lineno, col_offset) of every tail subscript
        self.deciding = set()    # sites that reach a decision in this frame
        self.escaping = set()    # sites returned out of the frame: not decidable here
        self._class_entry = []   # state as it was when each open class body began

    # ---- scopes ---------------------------------------------------------
    # A name is local to its frame. Without this, a `status` only printed in one
    # function and an unrelated `status` compared in the next are the same key, and
    # the detector invents a decision (reported on #525, reproduced, pinned as N11).
    def _save(self):
        return (dict(self.text_names), dict(self.line_names),
                {k: set(v) for k, v in self.tail_names.items()})

    def _restore(self, saved):
        # COPIES, not the saved objects. Installing them directly let a method's own
        # parameter clearing and assignments mutate the class-entry snapshot that its
        # sibling methods reuse and that the class restores from: one method's local
        # tail reached the next method's comparison (invented), and a method parameter
        # erased an enclosing tail (missed). Arms N32 and N33.
        text, line, tail = saved
        self.text_names = dict(text)
        self.line_names = dict(line)
        self.tail_names = {k: set(v) for k, v in tail.items()}

    def _scoped(self, node):
        saved = self._save()
        self.generic_visit(node)
        self._restore(saved)

    def visit_ClassDef(self, node):
        # A bare name in a METHOD does not resolve through the class namespace, so a
        # method must see the scopes enclosing the class, not the class body's own
        # bindings. The state at class entry is remembered for _function to restore to
        # (arm N28). The contrast is arm N29: a nested function DOES inherit its
        # enclosing function, because a closure really does see it.
        saved = self._save()
        # A class nested in a class body does not see the outer class's namespace
        # either, for the same reason a method does not (arm N40).
        if self._class_entry and self._class_entry[-1] is not None:
            self._restore(self._class_entry[-1])
        self._class_entry.append(self._save())
        self.generic_visit(node)
        self._class_entry.pop()
        self._restore(saved)
        self._clear([node.name])

    def _function(self, node):
        # A parameter named like a tracked outer name shadows it. Entering the frame
        # with the outer provenance still attached invents decisions about the outer
        # tail (arm N20, found while closing the binding-form class).
        # Defaults, annotations and decorators are evaluated where the def is WRITTEN,
        # in the enclosing frame, so they must be read before the parameters are
        # cleared: `def f(status=(status != 'OK'))` really does compare the enclosing
        # tail, and clearing first dropped that decision (arm N38).
        a = node.args
        for d in list(a.defaults) + [k for k in a.kw_defaults if k is not None]:
            self.visit(d)
        # Annotations are NOT read for decisions: under `from __future__ import
        # annotations` they are stored unevaluated, so `def f(x: status != 'OK')`
        # executes no comparison at all, and treating one as a decision invented it
        # (arm N39). Defaults and decorators below really do execute here.
        for dec in getattr(node, 'decorator_list', []):
            self.visit(dec)
        saved = self._save()
        if self._class_entry and self._class_entry[-1] is not None:
            self._restore(self._class_entry[-1])
        self._class_entry.append(None)
        self._clear([x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
                    + ([a.vararg.arg] if a.vararg else [])
                    + ([a.kwarg.arg] if a.kwarg else []))
        if isinstance(node, ast.Lambda):
            # A lambda has no Return node, but its body is its result, so a tail there
            # is handed to whoever calls it (arm N43).
            self.escaping |= self._tail_lines(node.body) | self._carried(node.body)
        body = node.body if isinstance(node.body, list) else [node.body]
        for stmt in body:
            self.visit(stmt)
        self._class_entry.pop()
        self._restore(saved)
        # The def binds its own name in the ENCLOSING frame, and a function object is
        # not a stream tail. A FunctionDef never passes through _bind, so the name has
        # to be cleared here (arm N36).
        self._clear([getattr(node, 'name', None)] if getattr(node, 'name', None) else [])

    visit_FunctionDef = _function
    visit_AsyncFunctionDef = _function
    visit_Lambda = _function

    # ---- stores this pass does not model -------------------------------
    # Binding forms whose right-hand side is not a value this pass can follow: a loop
    # target, a `with ... as`, an `except ... as`, a comprehension target, an import
    # alias, a `del`. Leaving a stale binding on such a name INVENTS a decision about
    # the old tail, so the name is cleared instead. What that costs is a false
    # negative, which SCOPE names; what it avoids is a false positive, which is worse.
    def _clear(self, names):
        for n in names:
            self.text_names.pop(n, None)
            self.line_names.pop(n, None)
            self.tail_names.pop(n, None)

    @staticmethod
    def _stored(node):
        """Only the names this target actually WRITES. In `for cache[status] in ...`
        both `cache` and `status` are read, not stored, and clearing them erased an
        untouched tail (arm N27)."""
        if node is None:
            return []
        return [n.id for n in ast.walk(node)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]

    def _loop(self, node):
        self.visit(node.iter)
        self._clear(self._stored(node.target))
        for stmt in node.body + node.orelse:
            self.visit(stmt)

    visit_For = _loop
    visit_AsyncFor = _loop

    def _with(self, node):
        for item in node.items:
            self.visit(item.context_expr)
            self._clear(self._stored(item.optional_vars))
        for stmt in node.body:
            self.visit(stmt)

    visit_With = _with
    visit_AsyncWith = _with

    def visit_ExceptHandler(self, node):
        if node.name:
            self._clear([node.name])
        self.generic_visit(node)

    def _comp(self, node):
        # A comprehension target lives in its own scope, so clearing it must not
        # outlive the comprehension: `[status for status in ['OK']]` between a tail
        # and its comparison erased the decision (arm N23, a regression from adding
        # the clearing rule). A `for` target is different -- it DOES leak in Python,
        # so arm N19 keeps the permanent clear there, and the contrast is the point.
        for g in node.generators:
            self.visit(g.iter)
        if isinstance(node, ast.GeneratorExp):
            # A generator expression has no Yield node, but its element IS what it
            # yields to whoever consumes it, so the tail leaves this frame -- exactly
            # as a lambda body does (arm N44, the symmetric case of N43). Without this
            # the tool broke its own printed guarantee that a tail handed to a caller
            # is never counted clean.
            self.escaping |= self._tail_lines(node.elt) | self._carried(node.elt)
        saved = self._save()
        for g in node.generators:
            self._clear(self._stored(g.target))
        self.generic_visit(node)
        # A `:=` inside a comprehension binds in the ENCLOSING scope, so its result
        # must survive the restore that undoes the target clearing (arm N26).
        walrus = {t.id for sub in ast.walk(node) if isinstance(sub, ast.NamedExpr)
                  for t in [sub.target] if isinstance(t, ast.Name)}
        kept = {n: (self.text_names.get(n), self.line_names.get(n),
                    set(self.tail_names.get(n, ()))) for n in walrus}
        self._restore(saved)
        for n, (txt, ln, tl) in kept.items():
            self._clear([n])
            if ln is not None:
                self.line_names[n] = ln
            elif tl:
                self.tail_names[n] = tl
            elif txt is not None:
                self.text_names[n] = txt

    visit_ListComp = _comp
    visit_SetComp = _comp
    visit_GeneratorExp = _comp
    visit_DictComp = _comp

    def _import(self, node):
        self._clear([(n.asname or n.name).split('.')[0] for n in node.names])

    visit_Import = _import
    visit_ImportFrom = _import

    def visit_Delete(self, node):
        for t in node.targets:
            self._clear(self._stored(t))
        self.generic_visit(node)

    # ---- tail sites -----------------------------------------------------
    @staticmethod
    def _walk_expr(node):
        """Walk NODE but NOT into a lambda or generator body: those run in their own
        frame, later or never. `if (lines[-1] for _ in []):` tests a generator object
        and may never read the tail at all (arm N41). A lambda body runs in its own
        later or never. `f = lambda: lines[-1]` then `if f:` tests a function object,
        and walking in made it a decision about the tail (arm N35). The body is still
        visited for decisions of its own, by visit_Lambda."""
        out, todo = [], [node]
        while todo:
            cur = todo.pop()
            out.append(cur)
            if isinstance(cur, (ast.Lambda, ast.GeneratorExp)):
                continue
            todo.extend(ast.iter_child_nodes(cur))
        return out

    def _tail_lines(self, node):
        """EVERY last-element subscript of a stream-derived value inside NODE. All of
        them, not the first: a comparison between `a[-1]` and `b[-1]` is a decision
        about both (reported on #525, reproduced, pinned as N14)."""
        out = set()
        for sub in self._walk_expr(node):
            if not isinstance(sub, ast.Subscript):
                continue
            # A write is not a read: `lines[-1] = 'OK'` reads no tail, and counting it
            # put a non-read into the population (arm N34).
            if not isinstance(sub.ctx, ast.Load):
                continue
            idx = sub.slice
            if not (isinstance(idx, ast.UnaryOp) and isinstance(idx.op, ast.USub)
                    and isinstance(idx.operand, ast.Constant) and idx.operand.value == 1):
                continue
            base = sub.value
            if is_stream_split(base, self.text_names):
                out.add(sub.lineno)
                self.tail_sites.add((sub.lineno, sub.col_offset))
            elif isinstance(base, ast.Name) and base.id in self.line_names:
                out.add(sub.lineno)
                self.tail_sites.add((sub.lineno, sub.col_offset))
        return out

    def _carried(self, node, blocked=frozenset()):
        """The tail sites that names READ inside NODE carry.

        A name being written is not a read of its old value: `if (status := 'OK') != 'OK'`
        counted as a decision about `status`'s previous tail until Store context was
        ignored (arm N21).

        Shadowing is resolved PER SCOPE, not over the whole expression. A comprehension
        binds its targets only inside itself, so `if status and [status for status in
        ['OK']]:` reads the enclosing `status` on the left and the comprehension's own
        on the right. Excluding the name across the whole expression dropped the real
        read (arm N42); that is why this recurses instead of walking flat.

        A lambda or generator body is not entered at all: it runs in its own frame.
        """
        out = set()
        if isinstance(node, (ast.Lambda, ast.GeneratorExp)):
            return out
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp)):
            local = set()
            for g in node.generators:
                out |= self._carried(g.iter, blocked)
                local |= {n.id for n in ast.walk(g.target)
                          if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
            inner = blocked | local
            parts = ([node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt])
            for g in node.generators:
                parts.extend(g.ifs)
            for part in parts:
                out |= self._carried(part, inner)
            return out
        if (isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Store)
                and node.id in self.tail_names and node.id not in blocked):
            out |= self.tail_names[node.id]
        for child in ast.iter_child_nodes(node):
            out |= self._carried(child, blocked)
        return out

    def visit_Subscript(self, node):
        self.tails |= self._tail_lines(node)
        self.generic_visit(node)

    # ---- bindings -------------------------------------------------------
    # The right-hand side is read BEFORE the binding is replaced, because it is
    # evaluated under the old one: `lines = p.stderr.splitlines()` then
    # `lines = lines[-1]` lost its site entirely when _bind ran first, and the
    # deciding line was dropped for want of a matching site (N17).
    def visit_AnnAssign(self, node):
        # `lines: list[str] = p.stderr.splitlines()` is an AnnAssign, not an Assign;
        # an annotation must not turn a deciding input into a clean verdict (N12).
        if node.value is not None:
            self.visit(node.value)
            if isinstance(node.target, ast.Name):
                self._bind([node.target], node.value)
        self.visit(node.target)

    def visit_Assign(self, node):
        self.visit(node.value)
        self._bind(node.targets, node.value)
        for t in node.targets:
            self.visit(t)

    def visit_NamedExpr(self, node):
        # `print(status := lines[-1])` binds exactly as an assignment does (N18).
        self.visit(node.value)
        self._bind([node.target], node.value)

    def visit_AugAssign(self, node):
        # `status += x` reads the target as well as the right-hand side, so the result
        # carries BOTH. Replacing the target's provenance with the RHS's alone dropped
        # the tail entirely (arm N22, a regression from adding augmented support).
        self.visit(node.value)
        held = set()
        if isinstance(node.target, ast.Name):
            held = set(self.tail_names.get(node.target.id, ()))
        self._bind([node.target], node.value)
        if held and isinstance(node.target, ast.Name):
            self.tail_names.setdefault(node.target.id, set())
            self.tail_names[node.target.id] |= held

    def _bind(self, targets, src):
        names = [t.id for t in targets if isinstance(t, ast.Name)]
        if not names:
            return
        tn = self.text_names
        # Read the right-hand side's provenance BEFORE clearing the targets, so that
        # `x = x` and aliases behave.
        # A comprehension yields stream lines only if it iterates a stream AND its
        # output actually comes from that iteration: `['OK' for line in <stream>]` is a
        # list of constants, and calling its last element a stream tail invented a
        # decision about a constant (arm N30). The elt must mention a target name.
        comp = False
        if isinstance(src, (ast.ListComp, ast.GeneratorExp, ast.SetComp)):
            over_stream = any(is_stream_split(g.iter, tn)
                              or (isinstance(g.iter, ast.Name) and g.iter.id in self.line_names)
                              for g in src.generators)
            targets = {n for g in src.generators for n in self._stored(g.target)}
            from_iteration = any(isinstance(sub, ast.Name) and sub.id in targets
                                 for sub in ast.walk(src.elt))
            comp = over_stream and from_iteration
        split = is_stream_split(src, tn)
        sites = self._tail_lines(src) | self._carried(src)
        plain = isinstance(src, ast.Name)
        line_alias = self.line_names.get(src.id) if plain else None
        text_alias = self.text_names.get(src.id) if plain else None
        text = is_stream_text(src, tn)
        # Rebinding clears what the name used to carry. Without this, `status = tail`
        # then `status = 'OK'` then `status != 'OK'` invents a decision about the
        # tail (reported on #525, reproduced, pinned as N13).
        self._clear(names)
        for n in names:
            if comp or split:
                self.line_names[n] = src.lineno
            elif line_alias is not None:
                self.line_names[n] = line_alias
            elif sites:
                # The site is the subscript, which in a multi-line assignment is not
                # the statement's own line (N10); an alias carries its source's
                # sites rather than losing them (N15).
                self.tail_names[n] = set(sites)
            elif text or text_alias is not None:
                self.text_names[n] = text_alias if text_alias is not None else src.lineno

    # ---- decisions ------------------------------------------------------
    def _mark(self, node):
        self.deciding |= self._tail_lines(node) | self._carried(node)

    def visit_Compare(self, node):
        self._mark(node)
        self.generic_visit(node)

    def visit_If(self, node):
        self._mark(node.test)
        self.generic_visit(node)

    def visit_While(self, node):
        self._mark(node.test)
        self.generic_visit(node)

    def visit_Assert(self, node):
        self._mark(node.test)
        self.generic_visit(node)

    def visit_Call(self, node):
        # A unittest assert method is a CALL, not a `Compare`/`If`/`Assert`, so
        # before this the commonest decision form in a test file read as
        # "reports a stream tail" and the file as a whole as RESULT=NONE_DECIDE,
        # exit 0 -- a clean verdict over a real decider, which is the failure
        # class this tool's own text calls the worst. HERMUZ found it on #525
        # (7823186612): `self.assertEqual(p.stderr.splitlines()[-1], 'OK')`.
        #
        # The test is the called NAME, not the receiver: `self`, `case`, a
        # fixture object or any other receiver spells the same decision, and
        # resolving the receiver is cross-module flow, which SCOPE already says
        # is not seen. Any method whose name begins with `assert` is therefore
        # read as deciding on what it is handed -- positional arguments and
        # keyword values alike, since `assertEqual(first=tail, second='OK')` is
        # the same decision. The cost is a false positive on a method called
        # `assert*` that does not decide; SCOPE names it. A false positive is
        # loud and gets argued with. A clean verdict over a decider is silent,
        # which is why the trade goes this way here.
        #
        # A BARE NAME is the same decision and was missed until HERMUZ's round
        # two on #525 (7826360553): `assert_equal(tail, 'OK')` from nose or
        # numpy.testing, a bound method stored under a bare name, and
        # `assert_that(tail).is_equal_to('OK')` all decide, and all three read
        # as NONE_DECIDE exit 0 -- the same silent clean this visitor exists to
        # stop, one `isinstance` short. The earlier text said only "method",
        # so the class was neither seen nor named. Realised instances of the
        # bare form in this tree: 0, so this widens the class and does not move
        # the population. A module-qualified `npt.assert_equal(...)` was already
        # seen, being an Attribute; that boundary is now pinned as arm N49.
        name = (node.func.attr if isinstance(node.func, ast.Attribute)
                else node.func.id if isinstance(node.func, ast.Name) else None)
        if name is not None and name.startswith('assert'):
            for a in list(node.args) + [k.value for k in node.keywords]:
                self._mark(a)
        self.generic_visit(node)

    @staticmethod
    def _captured(pattern):
        """Every name a case pattern STORES: `case x`, `case ... as x`,
        `case [*x]`, `case {**x}`. These are stores, not reads, and Python
        leaves them bound after the match statement."""
        out = []
        for p in ast.walk(pattern):
            if isinstance(p, (ast.MatchAs, ast.MatchStar)) and p.name:
                out.append(p.name)
            elif isinstance(p, ast.MatchMapping) and p.rest:
                out.append(p.rest)
        return out

    def visit_Match(self, node):
        # `match tail: case 'OK': ...` decides exactly as `if tail == 'OK'` does;
        # the subject is the test. HERMUZ's P2 on #525. Only the subject is
        # marked: a pattern is not an expression this pass evaluates. By the
        # grammar a pattern holds no call and no subscript -- a value pattern is
        # a literal or a dotted name -- so not walking patterns loses no site.
        #
        # A CAPTURE PATTERN STORES A NAME, and until HERMUZ's round two on #525
        # (7826360553) it was the one store this pass left stale. That broke a
        # guarantee this file PRINTS -- an unmodelled store "is CLEARED ... so
        # such a name yields a missed site, never an invented decision" -- in
        # the invented-decision direction, which is the direction the whole
        # design trades against: `s = tail; print(s); match 'OK': case s: if
        # s != 'OK'` reported DECIDES over code that only prints the tail. Codex
        # named the shape; HERMUZ measured it. Re-deriving it widened it: all
        # four capture forms invent, and the guard invents as readily as the
        # body, so the clear happens per case BEFORE either is walked. Clearing
        # in case order also leaves every capture cleared for code after the
        # match, which is where Python leaves them bound. Arms N52-N55.
        self._mark(node.subject)
        self.visit(node.subject)
        for case in node.cases:
            self._clear(self._captured(case.pattern))
            if case.guard is not None:
                self.visit(case.guard)
            for stmt in case.body:
                self.visit(stmt)

    def visit_Yield(self, node):
        # A yielded tail leaves the frame exactly as a returned one does, and the
        # printed guarantee says a tail handed to a caller is never counted clean
        # (N16).
        if node.value is not None:
            self.escaping |= self._tail_lines(node.value) | self._carried(node.value)
        self.generic_visit(node)

    visit_YieldFrom = visit_Yield

    def visit_Return(self, node):
        # A tail handed to the caller cannot be judged from this frame. Measured on
        # 2026-12-17: BOTH repository instances of this shape are in fact compared by
        # their callers (claude_rev_363_closure_capture.py:168 -> :185/:197 and
        # claude_rev_r10_line78_arms.py:63 -> :100). Naming the class is the point;
        # filing it as reporting-only would be a false negative stated as clean.
        if node.value is not None:
            self.escaping |= self._tail_lines(node.value) | self._carried(node.value)
        self.generic_visit(node)


def _collapse_sentence(total, pairs, collapsed):
    """The line-vs-(line, column) reconciliation, MEASURED on the tree actually scanned.

    This sentence used to be a literal reading "measured on this tree, 11 distinct
    (line, column) sites and 0 lines carrying more than one, so the count here is
    exact". It was measured once, on a tree with 11 sites, and then printed verbatim on
    every run of every tree. HORUS read it on a tree of 13 (#549) and this seat read it
    on a tree of 14; the word "measured" was doing work nothing in the run performed.
    A verdict needs something to have been read, and so does a claim standing beside it.
    """
    if pairs == total and not collapsed:
        return (' MEASURED on the tree just scanned, not asserted: %d distinct (line, column) '
                'site(s) over %d distinct line(s), 0 lines carrying more than one, so the '
                'count above is EXACT for this tree.' % (pairs, total))
    where = ', '.join('%s:%d carries %d' % (rel, ln, n) for rel, ln, n in sorted(collapsed))
    return (' MEASURED on the tree just scanned: %d distinct (line, column) site(s) over %d '
            'distinct line(s) -- they DISAGREE, so the count above is a FLOOR and not exact '
            'on this tree. Lines carrying more than one read: %s.' % (pairs, total, where))


def main(argv):
    if len(argv) < 2:
        return refuse('no root given. usage: python3 -I tools/stream_tail_verdict.py <repo-root>')
    root = Path(argv[1]).resolve()
    if not root.is_dir():
        return refuse('root does not exist: %s' % root)
    files = tracked(root)
    if files is None:
        return refuse('git ls-files failed under %s, so the population is unknown' % root)
    if not files:
        return refuse('no tracked .py file under %s, so nothing was scanned' % root)

    deciding, escaping, reporting, read = [], [], [], 0
    # The collapse audit, measured per module and summed, never asserted. `pairs` counts
    # distinct (line, column) tail subscripts on the lines that entered the population;
    # `collapsed` names every line that carries more than one of them.
    pairs, collapsed = 0, []
    for f in files:
        rel = f.relative_to(root).as_posix()
        try:
            text = f.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError) as e:
            return refuse('cannot read %s (%s); a file that cannot be read must not '
                          'be dropped from the population' % (rel, e.__class__.__name__))
        try:
            tree = ast.parse(text, filename=rel)
        except SyntaxError as e:
            return refuse('%s will not parse (line %s); a file that will not parse must not '
                          'be dropped from the population' % (rel, e.lineno))
        read += 1
        s = Scan(rel)
        s.visit(tree)
        per_line = {}
        for ln, col in s.tail_sites:
            if ln in s.tails:
                per_line.setdefault(ln, set()).add(col)
        pairs += sum(len(c) for c in per_line.values())
        for ln in sorted(per_line):
            if len(per_line[ln]) > 1:
                collapsed.append((rel, ln, len(per_line[ln])))
        for line in sorted(s.tails):
            if line in s.deciding:
                deciding.append((rel, line))
            elif line in s.escaping:
                escaping.append((rel, line))
            else:
                reporting.append((rel, line))

    total = len(deciding) + len(escaping) + len(reporting)
    if total == 0:
        return refuse('no stream-tail site found in %d tracked .py file(s). Either the detector '
                      'is looking in the wrong place or its rule no longer matches anything; '
                      'an empty population is not a clean one' % read)

    for rel, line in sorted(deciding):
        print('DECIDES ON STREAM TAIL  %s:%d' % (rel, line))
    for rel, line in sorted(escaping):
        print('UNDECIDED, LEAVES FRAME %s:%d' % (rel, line))
    for rel, line in sorted(reporting):
        print('reports a stream tail   %s:%d' % (rel, line))
    print('population: %d site(s) in %d tracked .py file(s); %d decide, '
          '%d leave the frame undecided, %d report'
          % (total, read, len(deciding), len(escaping), len(reporting)))
    print('SCOPE: a site is a last-element subscript of a `split`/`splitlines` call whose receiver '
          'chain names stdout or stderr, or of a local name assigned from one. DECIDES means the '
          'value reaches a comparison, or the test of an if/while/assert, in the same module. A bare '
          '`or`/`if-else` picking a fallback for a message is NOT a decision: the first revision of '
          'this file counted one, and the one site it invented that way is pinned as arm N4. It does NOT mean the decision is wrong: an arms file asserting on the tail of a '
          'traceback it caused is a correct decider. Anchoring is not inferred. Cross-module flow, '
          'streams reached through a helper that returns or yields them, a name bound by tuple unpacking '
          '(`rc, out, err = run(...)`), a stream bound to a name after the site that uses it, '
          '`[len(x)-1]`, and three shapes that read the last line without a '
          'last-element subscript at all -- `stream.rstrip().endswith(...)`, '
          '`rsplit(\'\\n\', 1)[-1]`, and `lines.pop()` -- are not seen: HERMUZ named all '
          'three on #525, and one real instance of the endswith shape is in this tree '
          '(reviews-cross-lane/claude_rev_horus_425_caller_table.py:231), so the '
          'population is a floor on a NARROWER shape than "reads the tail". A call to any method OR BARE FUNCTION whose NAME begins with `assert` is read as deciding on its '
          'arguments and keyword values, receiver unresolved, so a non-deciding callable called `assert*` '
          'would be a false positive here. Bindings are per frame. A name stored by a form this '
          'pass does not model -- a loop or `with`/`except`/comprehension target, an import '
          'alias, a parameter, a `del`, a `match` capture pattern (`case x`, `as x`, `[*x]`, `{**x}`) -- is CLEARED rather than left stale (for a '
          'comprehension target only inside it, since Python scopes it there), so such a name '
          'yields a missed site, never an invented decision. A method does not inherit its '
          'class body\'s bindings, since a bare name there does not resolve through the '
          'class namespace, while a nested function does inherit its enclosing function. A '
          'comprehension counts as stream lines only if it iterates a stream AND its output '
          'mentions a target name. A site is identified by its LINE, not by line and column, so two tail reads on one line '
          'collapse into one entry.' + _collapse_sentence(total, pairs, collapsed))
    print('RESULT=%s' % ('DECIDERS_PRESENT' if deciding else
                        'UNDECIDED_PRESENT' if escaping else 'NONE_DECIDE'))
    print('The decider count is a FLOOR, not a total: a tail returned or yielded to a '
          'caller is counted undecided, never clean.')
    return 1 if (deciding or escaping) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
