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
    """One pass per module: collect names bound to stream lines, then the
    subscripts that take the last element of such a value, then whether the
    result reaches a decision."""

    def __init__(self, rel):
        self.rel = rel
        self.text_names = {}     # name -> line, bound to captured stream TEXT
        self.line_names = {}     # name -> line it was bound on
        self.tail_names = {}     # name -> line the tail was taken on
        self.tails = []          # (line, text) every tail site
        self.deciding = set()    # lines that reach a decision in this frame
        self.escaping = set()    # lines returned out of the frame: not decidable here

    # ---- scopes ---------------------------------------------------------
    # A name is local to its frame. Without this, a `status` only printed in one
    # function and an unrelated `status` compared in the next are the same key, and
    # the detector invents a decision (reported by an automated reviewer on #525,
    # reproduced, and pinned as arm N11).
    def _scoped(self, node):
        saved = (dict(self.text_names), dict(self.line_names), dict(self.tail_names))
        self.generic_visit(node)
        self.text_names, self.line_names, self.tail_names = saved

    visit_FunctionDef = _scoped
    visit_AsyncFunctionDef = _scoped
    visit_Lambda = _scoped
    visit_ClassDef = _scoped

    # ---- bindings -------------------------------------------------------
    def visit_AnnAssign(self, node):
        # `lines: list[str] = p.stderr.splitlines()` is an AnnAssign, not an Assign;
        # adding an annotation must not turn a deciding input into a clean verdict.
        if node.value is not None and isinstance(node.target, ast.Name):
            self._bind([node.target], node.value)
        self.generic_visit(node)

    def visit_Assign(self, node):
        self._bind(node.targets, node.value)
        self.generic_visit(node)

    def _bind(self, targets, src):
        tn = self.text_names
        names = [t.id for t in targets if isinstance(t, ast.Name)]
        tail_line = self._tail_in(src)
        if isinstance(src, (ast.ListComp, ast.GeneratorExp, ast.SetComp)):
            # [l for l in p.stderr.splitlines() if l.strip()]
            if any(is_stream_split(g.iter, tn) for g in src.generators):
                for n in names:
                    self.line_names[n] = src.lineno
        elif is_stream_split(src, tn):
            for n in names:
                self.line_names[n] = src.lineno
        elif tail_line is not None:
            # The site is the subscript, which in a multi-line assignment is not the
            # statement's own line; storing the statement's line lost the decision
            # (reported on #525, reproduced, pinned as arm N10).
            for n in names:
                self.tail_names[n] = tail_line
        elif is_stream_text(src, tn):
            for n in names:
                self.text_names[n] = src.lineno

    # ---- tails ----------------------------------------------------------
    def _tail_in(self, node):
        """Return the line of a last-element subscript somewhere inside NODE,
        or None. Walks into IfExp/Attribute/Call so that
        `lines[-1].strip() if lines else '(none)'` is found."""
        for sub in ast.walk(node):
            if not isinstance(sub, ast.Subscript):
                continue
            idx = sub.slice
            neg_one = (isinstance(idx, ast.UnaryOp) and isinstance(idx.op, ast.USub)
                       and isinstance(idx.operand, ast.Constant) and idx.operand.value == 1)
            if not neg_one:
                continue
            base = sub.value
            if is_stream_split(base, self.text_names):
                return sub.lineno
            if isinstance(base, ast.Name) and base.id in self.line_names:
                return sub.lineno
        return None

    def visit_Subscript(self, node):
        line = self._tail_in(node)
        if line is not None:
            self.tails.append(line)
        self.generic_visit(node)

    # ---- decisions ------------------------------------------------------
    def _mark(self, node):
        line = self._tail_in(node)
        if line is not None:
            self.deciding.add(line)
        for sub in ast.walk(node):
            if isinstance(sub, ast.Name) and sub.id in self.tail_names:
                self.deciding.add(self.tail_names[sub.id])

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

    def visit_Return(self, node):
        # A tail handed to the caller cannot be judged from this frame. Measured on
        # 2026-12-17: BOTH repository instances of this shape are in fact compared by
        # their callers (claude_rev_363_closure_capture.py:168 -> :185/:197 and
        # claude_rev_r10_line78_arms.py:63 -> :100). Naming the class is the point;
        # filing it as reporting-only would be a false negative stated as a clean result.
        if node.value is not None:
            line = self._tail_in(node.value)
            if line is not None:
                self.escaping.add(line)
            for sub in ast.walk(node.value):
                if isinstance(sub, ast.Name) and sub.id in self.tail_names:
                    self.escaping.add(self.tail_names[sub.id])
        self.generic_visit(node)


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
        for line in sorted(set(s.tails)):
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
          'streams reached through a helper that returns them, a name bound by tuple unpacking '
          '(`rc, out, err = run(...)`), a stream bound to a name after the site that uses it, '
          'and `[len(x)-1]` are not seen. Bindings are per frame: a name bound in one function '
          'carries no provenance into another that reuses it.')
    print('RESULT=%s' % ('DECIDERS_PRESENT' if deciding else
                        'UNDECIDED_PRESENT' if escaping else 'NONE_DECIDE'))
    print('The decider count is a FLOOR, not a total: a tail handed to a caller is '
          'counted undecided, never clean.')
    return 1 if (deciding or escaping) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
