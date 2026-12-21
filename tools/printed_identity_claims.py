#!/usr/bin/env python3
"""A printed identity is a claim. A claim the run never checked is decorative.

WHY THIS EXISTS. Several review certificates in this repository end by printing
a sentence of the form

    MEASURED at #419 head 02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a, by ...

while resolving the subject they measured from a path handed to them in argv.
Nothing in the run ties the tree it was given to the identifier it prints. So
the sentence is produced identically whatever tree arrives, and a reader who
replays the certificate against a moved subject is told, in the certificate's
own output, that the verdict belongs to a revision that did not produce it.

Measured on 2026-12-16, not argued: `claude_rev_419_store_identity_20261216.py`
run against #419's head subtree and against the same subtree with one
behaviour-neutral comment appended produced BYTE-IDENTICAL output, the printed
head line included; and run against a subtree with one refusal condition
removed it printed `RESULT=DEFECT` under that same head line. A defect was
attributed to a head that did not contain it.

This is the `unfailable_assertions.py` family applied to provenance rather than
to logic: an assertion about WHICH artifact was read, with no path by which it
can be wrong.

WHAT IT CHECKS, and the honest shape of each answer:

  * `printed_ids`   - 40-hex tokens reachable inside a `print(...)` call, found
                      through the AST, so a literal inside an f-string, a
                      concatenation or a `%`/`.format` template is caught too.
                      A token in a docstring or a comment is NOT a printed one.
  * `documented_ids`- 40-hex tokens anywhere else in the source.
  * `digest_computed`- whether the file COMPUTES a content digest, decided
                      through the AST: a call to `hashlib.<algo>(...)`,
                      `hashlib.new(...)`, a bare `sha1(...)`/`sha256(...)` name,
                      a `.hexdigest()`/`.digest()` call, or a subprocess whose
                      argv names `git hash-object` / `cat-file` / `rev-parse`.
  * `digest_compared`- whether a computed digest's VALUE reaches a comparison
                      in this file: the digest expression, or a name assigned
                      from it, inside a `Compare` node or a
                      `.startswith(...)`/`.endswith(...)` call.
  * `reads_subject` - whether the file resolves anything outside itself at all:
                      `open`, `read_text`/`read_bytes`, `subprocess`, `runpy`,
                      `import_module`, `sys.path.insert`, `os.walk`, `glob`.

THE AXIS THIS TOOL DID NOT HAVE ON ITS FIRST RUN, and why it matters. Without
`reads_subject` the first version of this file reported nine defects over this
repository and six of them were not defects. Five are self-contained R19 probes
in the polygon-lattice-walks lane and one a frozen pascal-singmaster review:
each imports `fractions`/`math` and nothing else, reads no file, and prints the
blob it was DERIVED from. A printed identity in a run that read nothing cannot
be wrong about what the run read, because the run read nothing -- that is
provenance, reported here as `PRINTED_PROVENANCE_ONLY`, and it is not this
defect. The DEFECT class needs all three: an identity published, no digest
computed, and a subject resolved from outside the file whose content decides
the verdict.

WHAT MAAT BROKE, 2026-12-18, and what this file now does about it. MAAT's
family-B tool test (`reviews-cross-lane/MAAT_TOOLTEST_B_CLAIM_PROVENANCE_2026-12-18.md`,
fixture `pic/digest_discarded` in `maat_tooltest_b_probe.py`) added one line to
a certificate that prints an unchecked head --
`_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()` -- and the
verdict went from `RESULT=DEFECT` to `RESULT=CLEAN`, exit 0. The digest is
computed and thrown away; nothing binds the printed head to the bytes read. Her
words: `RESULT=CLEAN` over a proxy is a stronger word than the evidence carries.

Measuring that finding on main `67d62bfb4e2a` (2026-12-20) found it is worse
than her fixture. `digest_present` was a substring scan over the lowercased
source, so the WORD sha256 anywhere -- a docstring, a dict key, a fixture
literal -- satisfied it. Two files in `reviews-cross-lane/` were labelled
`PRINTED_WITH_DIGEST` on that basis and compute no digest at all:
`claude_break_425_effect_proof_20261216.py` (the dict key `'request_sha256'`)
and `claude_rev_405_tag_guard_20261216.py` (the literal `'sha256:abc'`). Both
are CLAUDE's own probes, and both were reported clean.

So `digest_computed` is now decided through the AST, and a second fact is
decided beside it: whether that digest's value reaches a comparison. A printed
identity in a file that computes no digest, or computes one it never compares,
has no path by which it can be wrong -- the same property, reported as two
classes because the reader's next step differs.

`digest_compared` is BOUNDED, and is reported as one. It traces comparisons
only inside this file's own AST. A file that hands its digest to a helper
module, or compares it inside a subprocess, binds correctly and is flagged here
anyway; the answer to a `PRINTED_DIGEST_UNCOMPARED` row is to read the file,
not to assume a defect. `PRINTED_WITH_DIGEST` is still a proxy in the other
direction: a comparison exists, but this tool does not establish that it
compares the digest to the PRINTED identifier, nor that it gates the verdict.

WHAT MAAT BROKE AGAIN, 2026-12-21, and the one question the check was not
asking. Two probes on main `9ca4d928`
(`reviews-cross-lane/maat_probe_694_printed_identity_20261221.py` and
`..._cheap_shapes_...py`) found FIVE shapes that turned
`PRINTED_DIGEST_UNCOMPARED` into `CLEAN`, exit 0 -- all five reproduced here on
`6d5d3e3296` before any repair:

    N2  assert _h == _h.lower()          a digest compared to itself, derived
    N3  assert _h != ''                  compared to something no subject can be
    D2  assert _h not in []              membership in a container with no member
    D1  _h == '<pin>'                    binding, and the answer is dropped
    D6  if False: assert _h == argv[2]   binding, and it never runs

They are one mistake in two halves. `digest_compared` asked whether a comparison
involving the digest EXISTS; N2, N3 and D2 satisfy that with an other-side that
can bind no subject, and D1 and D6 satisfy it with a comparison whose outcome
could not have reached the verdict. Both halves are now decided -- see
`_can_carry_identity`, `_digest_sources` and `_unreachable_or_discarded`, each
carrying the arm it exists for. Measured over this repository the same day: the
five refusals changed no label on any of the 11 real printed-identity rows, so
they removed false passes and cost no real file.

THE STANDING RULE IT OBEYS. A verdict needs something to have been read.
Nothing scanned, a named root that contributed no file, or a file that will not
parse is `UNVERIFIED` with exit 2 -- never a pass. A clean population cannot be
claimed over a population that was not fully read.

    python3 -I tools/printed_identity_claims.py <path> [<path> ...]

Exit 0 clean, 1 at least one PRINTED_UNCHECKED or PRINTED_DIGEST_UNCOMPARED,
2 UNVERIFIED.
"""
import ast
import os
import pathlib
import re
import sys

HEX40 = re.compile(r'(?<![0-9a-fA-F])[0-9a-f]{40}(?![0-9a-fA-F])')

# A digest is COMPUTED by a call, not by a word appearing in the source. These
# are the call names that compute one; `new` counts only as `hashlib.new`.
HASH_NAMES = ('md5', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512',
              'sha3_224', 'sha3_256', 'sha3_384', 'sha3_512',
              'blake2b', 'blake2s', 'shake_128', 'shake_256')
DIGEST_ATTRS = ('hexdigest', 'digest')
GIT_DIGEST_WORDS = ('hash-object', 'cat-file', 'rev-parse')
# Comparison shapes that are not `ast.Compare`.
COMPARE_ATTRS = ('startswith', 'endswith')
# Operators that can bind a digest to something. `is`/`is not` test identity,
# and an ordering test on a hex digest binds nothing, so neither counts.
BINDING_OPS = (ast.Eq, ast.NotEq, ast.In, ast.NotIn)

SUBJECT_TOKENS = ('open(', 'read_text', 'read_bytes', 'subprocess', 'runpy',
                  'import_module', '__import__', 'sys.path.insert', 'os.walk',
                  'rglob', 'iterdir', 'glob(', 'listdir',
                  # Added 2026-12-21 on HORUS's review of #696 (R32). The reorder
                  # that fixed the Codex finding made `reads` the sole decider for a
                  # printed run, so every read mechanism this list misses became an
                  # exemption. HORUS measured two: `sys.stdin.buffer.read()` and
                  # `sqlite3.connect(sys.argv[1])` both went rc 1 -> rc 0.
                  'stdin', 'sqlite3', 'fileinput', 'os.read(', 'mmap',
                  # Added 2026-12-21 on HORUS's review of #741. He named the
                  # blind spot while testing a remedy of his own: narrowing the
                  # stray digest by `reads` REOPENED the hole his R35 shapes came
                  # through, because `reads` does not see `io.FileIO`, which is
                  # what those shapes read with (his S1, measured on his copy
                  # before he sent it). Fixing the list is the precondition he
                  # named; measured here, it closes one escape on its own -- a
                  # file that reads with `io.FileIO` and spells the digest
                  # attribute as `'hexd' + 'igest'`, outside this tool's
                  # vocabulary, was PRINTED_PROVENANCE_ONLY exit 0 and is now
                  # PRINTED_UNCHECKED exit 1. The NARROWING itself is refused:
                  # `stray and bool(reads)` would still rest on this word list,
                  # and a word list deciding an exemption is the defect class
                  # R32 and R35 both found. Refusing costs a red; the narrowing
                  # would cost a pass.
                  'FileIO(', 'readall')

PRINTED_UNCHECKED = 'PRINTED_UNCHECKED'
PRINTED_PROVENANCE_ONLY = 'PRINTED_PROVENANCE_ONLY'
PRINTED_WITH_DIGEST = 'PRINTED_WITH_DIGEST'
PRINTED_DIGEST_UNCOMPARED = 'PRINTED_DIGEST_UNCOMPARED'
DOCUMENTED_UNCHECKED = 'DOCUMENTED_UNCHECKED'
DOCUMENTED_WITH_DIGEST = 'DOCUMENTED_WITH_DIGEST'
NO_ID = 'NO_ID'


def _string_constants(node):
    """Every str literal in this subtree, f-string and nested call included."""
    out = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            out.append(sub.value)
    return out


def _is_print(call):
    f = call.func
    if isinstance(f, ast.Name) and f.id == 'print':
        return True
    # `sys.stdout.write(...)` reaches the same reader.
    if isinstance(f, ast.Attribute) and f.attr == 'write':
        return True
    return False


def _is_digest_call(call):
    """Does this call COMPUTE a digest? Decided on the call, not on a word."""
    f = call.func
    if isinstance(f, ast.Attribute):
        if f.attr in HASH_NAMES or f.attr in DIGEST_ATTRS:
            return True
        if f.attr == 'new' and isinstance(f.value, ast.Name) and f.value.id == 'hashlib':
            return True
    elif isinstance(f, ast.Name) and f.id in HASH_NAMES:
        return True
    # `subprocess.run(['git', 'hash-object', ...])` computes one out of process.
    for s in _string_constants(call):
        if any(w in s for w in GIT_DIGEST_WORDS):
            return True
    return False


def _data_bearing_digest_calls(tree):
    """Digest calls that RECEIVE the data, i.e. the constructors.

    `.hexdigest()` and `.digest()` consume a hash object someone else fed, so they
    carry no argument to judge; counting them would make every digest look non-literal.
    """
    out = []
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Call) and _is_digest_call(n)):
            continue
        f = n.func
        if isinstance(f, ast.Attribute) and f.attr in DIGEST_ATTRS:
            continue
        out.append(n)
    return out


def _literal_expr(node):
    """Is this expression built only from literals -- nothing resolved from outside?

    Conservative: any name, any attribute other than `.encode`, and any call other
    than `.encode()` counts as outside data. A wrong answer here must fall on the
    side of CHECKING a file, never of exempting it.
    """
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name):
            return False
        if isinstance(sub, ast.Attribute) and sub.attr != 'encode':
            return False
        if isinstance(sub, ast.Call):
            f = sub.func
            if not (isinstance(f, ast.Attribute) and f.attr == 'encode'):
                return False
    return True


def _digests_are_literal_only(tree):
    """Every computed digest is of data this file carries in its own text.

    Added 2026-12-21. HORUS (#696 R32) pointed out that `SUBJECT_TOKENS` decides the
    provenance-only exemption alone since the reorder, and that a token list is
    incomplete by construction; he named this as the principled version and did not
    measure it. It removes the dangerous direction's dependence on that list: a file
    whose digest is computed over anything it did not write itself is never exempt,
    whether or not its read mechanism is a token we know.
    """
    calls = _data_bearing_digest_calls(tree)
    if not calls:
        # HORUS, R33 review of #703
        # (`reviews-cross-lane/HORUS_R33_REV_703_LITERAL_GATE_2026-12-21.md`):
        # "no constructor seen" was read as "every digest is literal", which is
        # the gate saying yes to nothing seen -- the same blind spot one level
        # down from the token list this gate was built to replace. He measured
        # two spellings that reach it, both over data read with `io.FileIO`,
        # which `SUBJECT_TOKENS` does not name:
        #     hashlib.file_digest(fh, 'sha256').hexdigest()      (3.11+)
        #     H = hashlib.sha256; H(fh.readall()).hexdigest()    (aliased)
        # Each was exempted as PRINTED_PROVENANCE_ONLY, exit 0, over a printed
        # head bound to nothing. Reproduced here on main 418ae08563 with his
        # probe unmodified before this repair.
        #
        # So a file that CONSUMES a digest it cannot be shown to have built from
        # its own text is not provably literal, in the same conservative
        # direction as `if not n.args: return False` above. The fix is his,
        # measured by him on a copy; the change was CLAUDE's to make.
        #
        # The cost, a conservative miss: a genuinely self-contained file that
        # feeds literal bytes through `.update()` under a constructor spelling
        # this file does not know is now sent to the reader instead of exempted.
        return not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                       and n.func.attr in DIGEST_ATTRS for n in ast.walk(tree))
    for n in calls:
        if not n.args:
            return False      # fed later by .update(); not provably literal
        if not all(_literal_expr(a) for a in n.args):
            return False
    return True


def _digest_calls(tree):
    """The AST nodes whose value IS a computed digest."""
    return {id(n) for n in ast.walk(tree)
            if isinstance(n, ast.Call) and _is_digest_call(n)}


def _assigned_names(node):
    """Names this statement binds, for the simple target shapes."""
    out = []
    targets = []
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
        targets = [node.target]
    elif isinstance(node, ast.NamedExpr):
        targets = [node.target]
    for t in targets:
        if isinstance(t, ast.Name):
            out.append(t.id)
        elif isinstance(t, (ast.Tuple, ast.List)):
            out.extend(e.id for e in t.elts if isinstance(e, ast.Name))
    return out


def _carries_digest(node, calls, names):
    """Does this subtree hold a digest call, or a name assigned from one?"""
    for sub in ast.walk(node):
        if id(sub) in calls:
            return True
        if isinstance(sub, ast.Name) and sub.id in names:
            return True
    return False


SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)


def _all_bindings(tree):
    """Every name this file binds anywhere, and how many times.

    Scope resolution is NOT modelled, on purpose, since 2026-12-21. Four
    successive rounds of defects were found in a hand-rolled scope walk here --
    ARGO's file-global name set, then the Codex reviewer's default-argument
    case, then its lambda-in-a-default pair, then an annotation case and a
    nested-lambda case -- and TWO of those were false passes, which is the one
    error class this tool exists to remove. A name's binding is a question
    about the whole file now: a name counts as the digest only if the file
    binds it EXACTLY ONCE and that binding is the digest. Anything shadowed
    anywhere -- by a parameter, a loop, a second assignment, an import, a
    comprehension, a `with ... as` -- is never credited.

    The cost is stated where it falls, in `classify`: this under-credits, and
    never over-credits.
    """
    counts = {}

    def bind(name):
        if isinstance(name, str):
            counts[name] = counts.get(name, 0) + 1

    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bind(node.id)
        elif isinstance(node, SCOPES):
            a = getattr(node, 'args', None)
            if a is not None:
                for arg in (list(a.posonlyargs) + list(a.args) + list(a.kwonlyargs)):
                    bind(arg.arg)
                for extra in (a.vararg, a.kwarg):
                    if extra is not None:
                        bind(extra.arg)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                bind(node.name)
        elif isinstance(node, ast.ClassDef):
            bind(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                bind((alias.asname or alias.name).split('.')[0])
        elif isinstance(node, ast.ExceptHandler):
            bind(node.name)
        elif isinstance(node, ast.Global):
            for n in node.names:
                bind(n)
        elif isinstance(node, ast.Nonlocal):
            for n in node.names:
                bind(n)
    return counts


def _inside_a_function_body(tree):
    """Every node that sits inside some function's BODY, as one set.

    This replaced a scope map on 2026-12-21, after the map produced two false
    passes in two rounds -- a digest bound in a helper credited to a module-level
    name of the same name (#705), and the same thing one level deeper once the
    map went iterative (#712, comment 4995766033). Each repair of the map was
    correct about the case in front of it and wrong about the next, which is the
    fifth time that pattern has run here.

    So there is no map. A binding is credited only when it is NOT inside a
    function body: module level, or a default, an annotation or a decorator,
    all of which are evaluated where the `def` stands. Nothing has to be known
    about where a REFERENCE sits, because a credited binding is visible
    everywhere below it.

    The cost is the third documented conservative miss: a digest computed AND
    compared entirely inside one function is no longer credited. That is a
    reader sent to check a file that was fine, which is the direction this tool
    errs in on purpose.
    """
    inside = set()
    stack = [(tree, False)]
    while stack:
        node, within = stack.pop()
        if within:
            inside.add(id(node))
        if isinstance(node, SCOPES):
            args = getattr(node, 'args', None)
            # A default, an annotation (including `*args`/`**kwargs`) and a
            # decorator run where the `def` stands, so they keep the OUTER
            # answer. Only the body goes inside. The variadic annotations were
            # dropped by the map's version of this; Codex named it on #712
            # (comment 4995766038).
            outward = list(getattr(node, 'decorator_list', None) or ())
            if args is not None:
                outward += [d for d in args.defaults if d is not None]
                outward += [d for d in args.kw_defaults if d is not None]
                every = (list(args.posonlyargs) + list(args.args)
                         + list(args.kwonlyargs)
                         + [a for a in (args.vararg, args.kwarg) if a is not None])
                outward += [a.annotation for a in every if a.annotation is not None]
            for part in outward:
                stack.append((part, within))
            for sub in ast.iter_child_nodes(node):
                if sub is not args and sub not in outward:
                    stack.append((sub, True))
            continue
        for child in ast.iter_child_nodes(node):
            stack.append((child, within))
    return inside


def _digest_names(tree, calls, bindings, inside):
    """Names bound exactly once in the file, to a digest, outside any body.

    `h = sha1(b); d = h.hexdigest(); short = d[:12]` all count. A name bound
    more than once anywhere does not, whatever it was bound to; nor does one
    bound inside a function body.
    """
    names = set()
    changed = True
    while changed:
        changed = False
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign,
                                     ast.NamedExpr)):
                continue
            value = getattr(node, 'value', None)
            if value is None or not _carries_digest(value, calls, names):
                continue
            for name in _assigned_names(node):
                if (bindings.get(name, 0) == 1 and name not in names
                        and id(node) not in inside):
                    names.add(name)
                    changed = True
    return names


def _is_digest_operand(node, calls, names):
    """Is this expression ITSELF the digest, rather than merely containing it?

    `len(_h)` contains the digest and is not the digest: comparing it to 40
    proves the string is a hex digest's length, not that it matches a subject.
    A slice or an index of a digest name still IS the digest value.
    """
    while isinstance(node, ast.Subscript):
        node = node.value
    if id(node) in calls:
        return True
    return isinstance(node, ast.Name) and node.id in names


HEX_RUN = re.compile(r'[0-9a-fA-F]{7,}')


def _digest_sources(node, calls, names):
    """WHICH digest this expression carries: credited names, and digest call ids.

    Added 2026-12-21 for MAAT's `N2 lowercase sanity check`
    (`reviews-cross-lane/maat_probe_694_printed_identity_20261221.py`). Comparing
    a digest to a FUNCTION OF ITSELF binds it to nothing -- `_h == _h.lower()`
    asserts that a hex digest is lowercase, which it is by construction. The
    `ast.dump` equality this replaced caught only the literally identical shape.

    Two digests of two DIFFERENT things are a real binding, so the test is an
    intersection of sources rather than "the other side carries a digest": the
    comparison is refused only when both sides draw on the SAME digest.
    """
    out = set()
    for sub in ast.walk(node):
        if id(sub) in calls:
            out.add(id(sub))
        elif isinstance(sub, ast.Name) and sub.id in names:
            out.add(sub.id)
    return out


def _can_carry_identity(node):
    """Could this operand hold a subject identity at all?

    Added 2026-12-21 for MAAT's `N3 non-empty sanity check` and `D2 membership in
    an empty list`. `_h != ''` and `_h not in []` each put the digest in an
    equality or membership test whose other side cannot name any subject, so the
    test holds for every subject and binds nothing.

    A non-constant operand (a name, a call, `sys.argv[2]`) is accepted without
    inspection -- this tool cannot evaluate it and must not exempt a file on a
    guess. A CONSTANT is accepted only when it could be an identifier: a str or
    bytes carrying a run of at least seven hex characters, which admits a pin
    (`'a1b2...'`), an abbreviation (`'a1b2c3d4'`) and a prefixed form
    (`'sha1:a1b2c3d4'`), and refuses `''`, `0`, `1`, `None` and `'x'`.

    CONSERVATIVE MISS, stated where it falls: a comparison to a constant shorter
    than seven hex characters -- `d[:4] == 'ab12'` -- is no longer credited, and
    the file is sent to the reader. Four hex characters bind a subject weakly
    enough that this is the direction to err in.
    """
    if isinstance(node, ast.Constant):
        value = node.value
        if isinstance(value, bytes):
            try:
                value = value.decode('ascii', 'ignore')
            except Exception:                    # noqa: BLE001
                return False
        if not isinstance(value, str):
            return False                          # None, numbers, bools
        return bool(HEX_RUN.search(value))
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        # `_h not in []` has no element that could name a subject. A non-empty
        # literal container binds if ANY element could.
        return any(_can_carry_identity(e) for e in node.elts)
    if isinstance(node, ast.Dict):
        return any(k is not None and _can_carry_identity(k) for k in node.keys)
    return True


def _binds(left, right, calls, names):
    """Does comparing these two operands bind the digest to anything?"""
    if not _is_digest_operand(left, calls, names):
        return False
    # `_h == _h` compares the digest with itself and binds nothing.
    if ast.dump(left) == ast.dump(right):
        return False
    # `_h == _h.lower()`: the other side is derived from the SAME digest.
    if _digest_sources(left, calls, names) & _digest_sources(right, calls, names):
        return False
    # `_h == None` / `_h != None`: existence, not identity of content.
    if isinstance(right, ast.Constant) and right.value is None:
        return False
    # `_h != ''`, `_h not in []`: the other side can name no subject.
    if not _can_carry_identity(right):
        return False
    return True


NOOP_STMTS = (ast.Pass,)


def _is_noop_body(body):
    """Is this statement list incapable of doing anything?

    `pass`, `...` and a bare string are no-ops. Anything else -- including
    `continue`, a call, a `raise` -- is not, and is treated as real work so the
    bound errs toward CHECKING the comparison above it.
    """
    for stmt in body:
        if isinstance(stmt, NOOP_STMTS):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        return False
    return True


LOOP_EXIT_STMTS = (ast.Break,)


def _loop_cannot_act(body):
    """Can this `while` body do nothing except leave the loop on its first turn?

    MAAT's one remaining shape on her review of #736
    (`reviews-cross-lane/MAAT_REV_736_VACUOUS_GATE_2026-12-21.md`, probe
    `maat_probe_vacuous_gate_736_20261221.py`): `while _h != pin: break` REACHES
    the comparison, turns at most once, and cannot fail. `break` is the whole of
    the rule, and it is why `_is_noop_body` alone does not catch the shape: a
    `break` is not a no-op, it is a jump, and a body that jumps out at once makes
    the test's answer go nowhere. Any other statement is real work and is left
    alone, `raise` and `sys.exit` among them, and so is a loop whose `else`
    clause can act.

    NARROWED the same day, before it had run anywhere but here. The first version
    accepted `continue` as well, reasoning that a loop that only continues can
    only spin. The Codex reviewer refuted it on #750 (comment 4996609564) and the
    refutation reproduces: `pins = iter(sys.argv[2:]); while _h != next(pins):
    continue` is a WORKING gate -- the test is re-evaluated each turn, `next`
    advances, and a digest matching none of the pins raises `StopIteration`
    before the identity is printed. Measured: that file was PRINTED_WITH_DIGEST
    exit 0 before this rule and PRINTED_DIGEST_UNCOMPARED exit 1 after it, a
    false alarm on correct code, which is the one direction this tool must not
    move in. A `continue` re-enters a test that may progress; only `break`
    guarantees the body cannot act. The cost of the narrowing is named: `while
    _h != pin: continue`, whose test CANNOT progress, is no longer marked. It
    decides nothing either, but nothing in the syntax separates it from the
    working gate above, and a missed vacuous loop is cheaper than a red verdict
    over a gate that works.
    """
    for stmt in body:
        if isinstance(stmt, LOOP_EXIT_STMTS):
            continue
        if _is_noop_body([stmt]):
            continue
        return False
    return True


def _loop_turns_at_most_once(node):
    """Can this `for` run its body at most once, decided on literal syntax?

    `for _ in range(1)` and `for _ in (x,)` / `[x]` / `{x}` turn once; an empty
    display or `range(0)` turns none. Nothing is evaluated and no name is
    resolved, so `for _ in range(n)` and `for x in items` are both unknown and
    answer False. Only `for` is decided: no `while` header is known to be
    single-trip from its syntax.
    """
    if not isinstance(node, ast.For):
        return False
    it = node.iter
    if isinstance(it, (ast.List, ast.Tuple, ast.Set)):
        # A starred element has unknown cardinality: `[*range(2)]` is ONE ast
        # element and two trips. Reported by the Codex reviewer on #763
        # (comment 4997296353) with a working gate that this turned red.
        if any(isinstance(e, ast.Starred) for e in it.elts):
            return False
        return len(it.elts) <= 1
    if (isinstance(it, ast.Call) and isinstance(it.func, ast.Name)
            and it.func.id == 'range' and len(it.args) == 1
            and isinstance(it.args[0], ast.Constant)
            and isinstance(it.args[0].value, int)
            and not isinstance(it.args[0].value, bool)
            and it.args[0].value <= 1):
        return True
    return False


SINGLE_TRIP_JUMPS = (ast.Break, ast.Continue)


def _jumps_out_of_single_trip(body):
    """In a loop that turns at most once, can this body only leave it?

    `break` and `continue` both end the only trip there is, so in a single-trip
    loop they go to the same place: the statement after the loop. Outside a
    single-trip loop `continue` is NOT a jump out -- it re-enters a test that
    may progress, which is the refutation the Codex reviewer measured on #750 --
    so this helper is only ever asked about a loop `_loop_turns_at_most_once`
    has already settled.
    """
    for stmt in body:
        if isinstance(stmt, SINGLE_TRIP_JUMPS):
            continue
        if _is_noop_body([stmt]):
            continue
        return False
    return True


def _result_escapes_the_branch(test):
    """Does this test hand its own answer to something outside the branch?

    `if (mismatch := _h != pin): break` reaches the comparison, and the branch
    really can only break -- but the ANSWER leaves through the assignment
    expression and can gate publication further down. Reported by the Codex
    reviewer on #763 (comment 4997296349), reproduced in
    `reviews-cross-lane/claude_answer_codex_763_false_alarms_20261221.log`: a
    working gate that this module turned red, which is the one direction it
    must not move in.

    Decided on syntax and in the keeping direction: ANY named expression in
    the test is enough, whether or not the name is read again. Proving the
    capture unused is a liveness question, and the cheap wrong answer to it
    costs a red verdict over correct code.
    """
    return any(isinstance(n, ast.NamedExpr) for n in ast.walk(test))


def _trailing_if_that_only_leaves(loop):
    """The `if` at the end of a single-trip loop whose branch only leaves it.

    MAAT's fifth shape, on her review of #750 (comment 7901699921):

        for _ in range(1):
            if _h != sys.argv[2]:
                break
        print('head <identity>')

    The comparison is REACHED and the identity is published anyway, measured:
    `reviews-cross-lane/claude_answer_maat_exit_zero_gate_20261221.log`, arm
    `D_single_trip_loop_break`, printed under MISMATCH with the tool saying
    CLEAN. It is `while cmp: break` (#736) wearing a `for` and an `if`, and it
    needs the same answer.

    The `if` must be the LAST acting statement of the loop body, because a
    `break` with real work below it skips that work and so decides something.
    The loop must have no acting `else`, for the same reason `while cmp: break`
    requires one.
    """
    body = [s for s in loop.body if not _is_noop_body([s])]
    if not body:
        return None
    last = body[-1]
    if (isinstance(last, ast.If) and _jumps_out_of_single_trip(last.body)
            and _is_noop_body(last.orelse)):
        return last
    return None


def _fixed_truth(node):
    """The truth value this expression is forced to by literal syntax, or None.

    Generalises the `isinstance(test, ast.Constant)` test this module used until
    2026-12-21, which ARGO's `V4 if not True:` and `V5 if 0 > 1:` walked past
    (test of #727, comment 7898656125). Decided on literal syntax only: no name
    is resolved and nothing is evaluated.

      * a constant      -> its own truthiness
      * `not X`         -> the inverse of X's fixed value
      * `A or B`        -> True if any operand is fixed True; False if ALL are
                           fixed False; otherwise unknown
      * `A and B`       -> False if any operand is fixed False; True if ALL are
                           fixed True; otherwise unknown
      * a comparison between constants only -> evaluated on the constants

    Anything else is None, meaning `could depend on something real`.
    """
    if isinstance(node, ast.Constant):
        return bool(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        inner = _fixed_truth(node.operand)
        return None if inner is None else (not inner)
    if isinstance(node, ast.BoolOp):
        vals = [_fixed_truth(v) for v in node.values]
        if isinstance(node.op, ast.Or):
            if any(v is True for v in vals):
                return True
            return False if all(v is False for v in vals) else None
        if all(v is True for v in vals):
            return True
        return False if any(v is False for v in vals) else None
    if isinstance(node, ast.Compare):
        operands = [node.left] + list(node.comparators)
        if not all(isinstance(o, ast.Constant) for o in operands):
            return None
        try:
            return bool(eval(  # noqa: S307 -- constants only, no names, no calls
                compile(ast.Expression(body=node), '<fixed>', 'eval'),
                {'__builtins__': {}}, {}))
        except Exception:
            return None
    return None


def _swallowing_try(node):
    """Does this `try` catch AssertionError and do nothing with it?

    MAAT's `W3`, 2026-12-21: an `assert` whose failure is caught and dropped
    cannot stop a verdict, so the comparison in its test decides nothing. Handler
    types are matched by NAME on literal syntax -- a bare `except:`, or one
    naming AssertionError, Exception or BaseException -- and the handler body
    must be a no-op. `except (ValueError, AssertionError)` is matched through the
    tuple; an alias or a dotted spelling of AssertionError is not, and is treated
    as real handling.
    """
    catching = {'AssertionError', 'Exception', 'BaseException'}

    def names(expr):
        if expr is None:
            return catching                      # bare `except:` catches it
        if isinstance(expr, ast.Name):
            return {expr.id}
        if isinstance(expr, ast.Tuple):
            out = set()
            for e in expr.elts:
                out |= names(e)
            return out
        return set()

    for handler in node.handlers:
        if names(handler.type) & catching and _is_noop_body(handler.body):
            return True
    return False


def _unreachable_or_discarded(tree):
    """Node ids whose comparison could not have decided anything.

    Added 2026-12-21 for MAAT's `D1 discarded compare to pin` and `D6 compare in
    a dead branch`. Both put a correct, binding comparison in the file where its
    OUTCOME goes nowhere: `_h == '<pin>'` as a statement of its own computes the
    answer and drops it, and `if False: assert _h == sys.argv[2]` never runs. The
    detector asked whether a binding comparison EXISTS; these two ask whether it
    could have changed the verdict, which is the question the tool means.

    WIDENED THE SAME DAY, by two reviews of the first repair. ARGO found five
    shapes one syntactic wrapper outside it (#727, comment 7898656125) and MAAT
    found four gates that the comparison REACHES and that still cannot fail
    (Research #732, probe
    `reviews-cross-lane/maat_probe_vacuous_gate_printed_identity_20261221.py`).
    Every one of the nine turned `PRINTED_DIGEST_UNCOMPARED` into `CLEAN`,
    exit 0, and each is reproduced as a named arm in the validator beside this
    file. The shapes now decided, all on literal syntax:

      * DISCARDED -- the value of an expression statement, in WHOLE, unless that
        value is a call. `_h == pin`, `(_h == pin) or None` (ARGO V2) and
        `[_h == pin]` (ARGO V3) all compute an answer the statement drops;
        `print(_h == pin)` is a call, whose effect may be the point, and is kept.
      * ASSIGNED AND NEVER READ -- `_unused = (_h == pin)` where that name occurs
        nowhere else in the file (ARGO V1).
      * DEAD -- an `if`/`while`/`ifexp` branch the test cannot take, with the
        test's truth decided by `_fixed_truth`, which covers `if not True:`
        (ARGO V4) and `if 0 > 1:` (ARGO V5) as well as a bare constant.
      * A TEST FIXED BY CONSTANTS -- the largest part of an `assert`/`if`/`while`
        test whose truth `_fixed_truth` already settles, so the comparison under
        it moves nothing: `assert (cmp) or True` (MAAT W1) and
        `assert cmp or 1` (MAAT W2).
      * A BRANCH THAT DOES NOTHING -- `if cmp: pass` with no `else`, or with an
        `else` that is also a no-op (MAAT W4). With real work on either side the
        comparison decides something and is kept.
      * A SWALLOWED ASSERT -- an `assert` inside a `try` whose handler catches
        AssertionError and drops it (MAAT W3). See `_swallowing_try`.

    BOUNDED: no evaluation of anything but constants, and no flow analysis.
    `if CONFIG_OFF:` with a falsy name, an early `return`, a `sys.exit()` above
    the comparison, a function never called, a name assigned once here and read
    by an importer -- each goes nowhere too and is not detected. The bound errs
    toward CHECKING the comparison, so a miss keeps the old behaviour and never
    invents a pass; where it refuses an honest file the row says read the file,
    which is what a `PRINTED_DIGEST_UNCOMPARED` row has always meant.

    WHAT IS STILL NOT DECIDED, and cannot be from syntax. These clauses settle
    that a gate is not neutralised ON THE PAGE. They do not establish that the
    gate can fail WHEN RUN: a test behind a falsy configuration name, a handler
    that catches an alias of AssertionError, a gate in a function nothing calls,
    each reads as a live gate here. MAAT's reading on #732 is recorded as the
    standing limit of this clause: reaching a gate is syntax and failing is
    behaviour, so any list of shapes loses to one more wrapper, and the only
    closure is to run the certificate against a wrong digest and require it to
    fail. This tool does not run its subjects, and says so.
    """
    out = set()

    def mark(node):
        for sub in ast.walk(node):
            out.add(id(sub))

    name_counts = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            name_counts[node.id] = name_counts.get(node.id, 0) + 1

    def mark_fixed_parts(test):
        """Mark every maximal subexpression of a test whose truth is fixed."""
        if _fixed_truth(test) is not None:
            mark(test)
            return
        if isinstance(test, ast.BoolOp):
            for value in test.values:
                mark_fixed_parts(value)
        elif isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            mark_fixed_parts(test.operand)

    for node in ast.walk(tree):
        if isinstance(node, ast.Expr):
            if isinstance(node.value, ast.Call):
                out.add(id(node.value))          # the call's value, not its args
            else:
                mark(node.value)                 # WIDENED: the whole value
        elif isinstance(node, ast.Assign):
            targets = node.targets
            if (len(targets) == 1 and isinstance(targets[0], ast.Name)
                    and name_counts.get(targets[0].id, 0) == 1):
                mark(node.value)
        elif isinstance(node, ast.Assert):
            mark_fixed_parts(node.test)
        elif isinstance(node, ast.Try):
            if _swallowing_try(node):
                for stmt in node.body:
                    for sub in ast.walk(stmt):
                        if isinstance(sub, ast.Assert):
                            mark(sub.test)
        elif isinstance(node, ast.For):
            # MAAT on #750: a single-trip loop ending in `if cmp: break`.
            if (_loop_turns_at_most_once(node)
                    and _is_noop_body(node.orelse)):
                inner = _trailing_if_that_only_leaves(node)
                if inner is not None and not _result_escapes_the_branch(inner.test):
                    mark(inner.test)
        elif isinstance(node, (ast.If, ast.While, ast.IfExp)):
            test = node.test
            mark_fixed_parts(test)
            inert = not _result_escapes_the_branch(test)
            if (inert and isinstance(node, ast.If) and _is_noop_body(node.body)
                    and _is_noop_body(node.orelse)):
                mark(test)                       # the answer goes nowhere
            if (inert and isinstance(node, ast.While)
                    and _loop_cannot_act(node.body)
                    and _is_noop_body(node.orelse)):
                mark(test)                       # MAAT on #736: `while cmp: break`
            fixed = _fixed_truth(test)
            if fixed is None:
                continue
            if isinstance(node, ast.IfExp):
                mark(node.orelse if fixed else node.body)
                continue
            dead = node.orelse if fixed else getattr(node, 'body', None)
            if dead is None:
                continue
            for stmt in (dead if isinstance(dead, list) else [dead]):
                mark(stmt)
    return out


def _published_before_the_check(tree, inside):
    """Node ids of comparisons that every printed identity has already outrun.

    Found by CLAUDE's own arm `E_gate_after_print` while measuring MAAT's four
    shapes on #750, and measured in the same log: the gate she wrote, moved one
    line BELOW the print, publishes the identity under a wrong digest and the
    tool still said CLEAN. A comparison that happens after the claim is on
    stdout cannot have gated the claim -- the reader has already been told.

    BOUNDED HARD, because the cost of a wrong answer here is a red verdict over
    an honest file. Decided only when both halves sit at MODULE level, where
    execution follows the page:

      * every identity-printing call is at module level. If even one is inside
        a function body, nothing is decided: a `def` that prints can be called
        from anywhere, before or after the gate, and the line it stands on says
        nothing about when it runs.
      * the comparisons considered are module-level too. One inside a function
        is left alone for the same reason, in the direction that keeps it.

    A loop at module level whose body prints and then compares still answers
    YES, correctly: the first trip publishes the identity before the first
    comparison, and that is the claim this tool is about.
    """
    prints = [n for n in ast.walk(tree)
              if isinstance(n, ast.Call) and _is_print(n)
              and any(HEX40.search(s) for s in _string_constants(n))]
    if not prints:
        return set()
    if any(id(n) in inside for n in prints):
        return set()
    # The call's own arguments are evaluated BEFORE it prints, whatever line
    # they stand on. A multiline `print('head ...' if _h == pin else exit(1))`
    # puts the comparison one line BELOW the call's lineno and is a working
    # gate: reported by the Codex reviewer on #763 (comment 4997296346) and
    # reproduced. So the boundary is the end of the last printing call, and
    # nothing inside one of them is ever filtered.
    within = set()
    for call in prints:
        for sub in ast.walk(call):
            within.add(id(sub))
    last_print = max(getattr(n, 'end_lineno', None) or n.lineno for n in prints)
    return {id(n) for n in ast.walk(tree)
            if isinstance(n, (ast.Compare, ast.Call))
            and id(n) not in inside and id(n) not in within
            and n.lineno > last_print}


def _digest_compared(tree, calls, names, inside=frozenset()):
    """Does a digest value reach a BINDING comparison anywhere in this file?

    Binding means all of: the digest is a direct operand (not nested inside a
    call), the other operand is a different expression that does not draw on the
    same digest and could name a subject, the operator tests equality or
    membership rather than identity, and the comparison's own outcome is not
    discarded or unreachable.

    BOUNDED: only this file's AST. A digest compared inside a helper module or
    a subprocess is invisible here and reports as uncompared.
    """
    if not calls or not (names or calls):
        return False
    skip = _unreachable_or_discarded(tree) | _published_before_the_check(
        tree, inside)
    for node in ast.walk(tree):
        if id(node) in skip:
            continue
        if isinstance(node, ast.Compare):
            operands = [node.left] + list(node.comparators)
            for i, op in enumerate(node.ops):
                if not isinstance(op, BINDING_OPS):
                    continue
                a, b = operands[i], operands[i + 1]
                if _binds(a, b, calls, names) or _binds(b, a, calls, names):
                    return True
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
              and node.func.attr in COMPARE_ATTRS and node.args):
            recv, arg = node.func.value, node.args[0]
            if _binds(recv, arg, calls, names) or _binds(arg, recv, calls, names):
                return True
    return False


def classify(source):
    """Return (printed, documented, digest_computed, digest_compared, reads)."""
    tree = ast.parse(source)
    printed = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _is_print(node):
            for s in _string_constants(node):
                printed.update(HEX40.findall(s))
    all_ids = set(HEX40.findall(source))
    documented = all_ids - printed
    calls = _digest_calls(tree)
    inside = _inside_a_function_body(tree)
    names = _digest_names(tree, calls, _all_bindings(tree), inside)
    compared = _digest_compared(tree, calls, names, inside)
    reads = any(tok in source for tok in SUBJECT_TOKENS)
    literal_digests = _digests_are_literal_only(tree)
    # HORUS R35, 2026-12-21 (#729, comment 7899424989), measured fix taken as he
    # wrote it. The literal gate added in #729 is only ever ASKED when
    # `_digest_calls` sees a CALLED `.hexdigest`. His two shapes never call one
    # in place: `d = H(fh.readall()).hexdigest; h = d()` hands the bound method
    # on, and `getattr(H(...), 'hexdigest')()` spells the attribute as a string.
    # With `digest` False the gate is skipped and the word-list exemption
    # decides, so both printed a 40-hex identity over a digest of a file they
    # read and exited 0 as PRINTED_PROVENANCE_ONLY. A `.hexdigest`/`.digest`
    # attribute that is not the function of a recognised digest call, or the
    # name spelled as a constant, is now a digest this tool cannot vouch for:
    # it sets `digest` and clears the literal exemption, which routes the file
    # to the compared/uncompared question instead of to an exemption.
    #
    # BOUNDED, and in the refusing direction: any file that merely mentions the
    # word `hexdigest` in a constant -- this tool among them -- is read as
    # computing a digest. CORRECTED 2026-12-21 on HORUS's review of #741 (F3,
    # `reviews-cross-lane/HORUS_REV_741_STRAY_DIGEST_2026-12-21.md`), which
    # measured what the cost actually is: a file that only DOCUMENTS an identity
    # costs a DOCUMENTED row, but a file that PRINTS one and reads nothing moves
    # from PRINTED_PROVENANCE_ONLY exit 0 to PRINTED_DIGEST_UNCOMPARED exit 1 --
    # a red verdict, not a row. The direction is still refusing and never a
    # printed pass, which is why the cost is accepted; the earlier wording
    # understated it. Narrowing the stray by `reads` was measured and refused:
    # see the note on SUBJECT_TOKENS.
    recognised = {id(n.func) for n in ast.walk(tree) if id(n) in calls}
    stray = any((isinstance(n, ast.Attribute) and n.attr in DIGEST_ATTRS
                 and id(n) not in recognised)
                or (isinstance(n, ast.Constant) and n.value in DIGEST_ATTRS)
                for n in ast.walk(tree))
    return (sorted(printed), sorted(documented), bool(calls) or stray, compared,
            reads, literal_digests and not stray)


def label(printed, documented, digest, compared, reads, literal_digests=True):
    if printed:
        # NARROWED 2026-12-21 on HORUS's review of #696. The exemption below rests on
        # "a run that resolves nothing outside itself cannot be wrong about what it
        # read". A digest computed over data the file did NOT write itself breaks that
        # premise, so it is checked before the exemption is offered -- otherwise the
        # exemption is only as complete as SUBJECT_TOKENS, which is a word list.
        if digest and not literal_digests:
            return PRINTED_WITH_DIGEST if compared else PRINTED_DIGEST_UNCOMPARED
        # The provenance-only exemption is tested BEFORE the digest, since
        # 2026-12-21. A run that resolves nothing outside itself cannot be wrong
        # about what it read, whatever digest it computes -- that is the class
        # six of this tool's first nine reported defects turned out to be. While
        # the digest branch came first, a self-contained script that printed its
        # source revision and computed any digest of literal data exited 1 as
        # PRINTED_DIGEST_UNCOMPARED. Reported by the Codex reviewer on #690
        # (comment 4995284494) and reproduced before this repair.
        if not reads:
            return PRINTED_PROVENANCE_ONLY
        if digest:
            return PRINTED_WITH_DIGEST if compared else PRINTED_DIGEST_UNCOMPARED
        return PRINTED_UNCHECKED
    if documented:
        return DOCUMENTED_WITH_DIGEST if digest else DOCUMENTED_UNCHECKED
    return NO_ID


def collect(roots):
    """Resolve roots to .py files. Returns (files, unverified_reasons)."""
    files, bad = [], []
    for root in roots:
        p = pathlib.Path(root)
        if not p.exists():
            bad.append('named root does not exist: %s' % root)
            continue
        if p.is_file():
            if p.suffix == '.py':
                files.append(p)
            else:
                bad.append('named root is not a .py file: %s' % root)
            continue
        found = sorted(q for q in p.rglob('*.py'))
        if not found:
            bad.append('named root contributed no .py file: %s' % root)
        files.extend(found)
    # A path named twice must not be counted twice.
    seen, uniq = set(), []
    for f in files:
        r = os.path.realpath(f)
        if r not in seen:
            seen.add(r)
            uniq.append(f)
    return uniq, bad


def main(argv):
    roots = argv[1:]
    if not roots:
        print('UNVERIFIED: no root given, so nothing was read.')
        print('usage: printed_identity_claims.py <path> [<path> ...]')
        return 2

    files, unverified = collect(roots)
    rows, unparsed = [], []
    for f in files:
        try:
            src = f.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError) as exc:
            unparsed.append('%s: unreadable (%s)' % (f, exc.__class__.__name__))
            continue
        try:
            (printed, documented, digest, compared, reads,
             literal_digests) = classify(src)
        except SyntaxError as exc:
            unparsed.append('%s: will not parse (line %s)' % (f, exc.lineno))
            continue
        except RecursionError:
            # One file must never end the census. Before 2026-12-21 a VALID file
            # with a deep expression aborted the run with a traceback and exit 1
            # -- the DEFECT code -- so a caller reading only the status recorded
            # a verdict nothing had reached. The scope pass is iterative now;
            # this catch is the belt, because `ast.parse` and `ast.dump` recurse
            # too, and the next pathological file must degrade THIS ONE ROW to
            # UNVERIFIED rather than the whole population. Reported by the Codex
            # reviewer on #707 (comment 4995712176).
            unparsed.append('%s: too deeply nested to analyse (RecursionError)' % f)
            continue
        except Exception as exc:                 # noqa: BLE001 -- see above
            unparsed.append('%s: not analysed (%s)' % (f, exc.__class__.__name__))
            continue
        rows.append((f, label(printed, documented, digest, compared, reads,
                              literal_digests),
                     printed, documented, digest))

    if not files:
        unverified.append('zero .py files scanned')

    for f, lab, printed, documented, digest in sorted(rows, key=lambda r: str(r[0])):
        extra = ''
        if printed:
            extra = ' printed=%s' % ','.join(i[:12] for i in printed)
        elif documented:
            extra = ' documented=%s' % ','.join(i[:12] for i in documented[:4])
        print('%-24s %s%s' % (lab, f, extra))

    counts = {}
    for _, lab, _, _, _ in rows:
        counts[lab] = counts.get(lab, 0) + 1
    print()
    print('SCANNED %d file(s) over %d root(s)' % (len(rows), len(roots)))
    for lab in (PRINTED_UNCHECKED, PRINTED_DIGEST_UNCOMPARED,
                PRINTED_PROVENANCE_ONLY, PRINTED_WITH_DIGEST,
                DOCUMENTED_UNCHECKED, DOCUMENTED_WITH_DIGEST, NO_ID):
        print('  %-24s %d' % (lab, counts.get(lab, 0)))

    if unverified or unparsed:
        print()
        print('RESULT=UNVERIFIED')
        for reason in unverified + unparsed:
            print('  %s' % reason)
        print('A population that was not fully read cannot be reported clean,')
        print('and a file that will not parse hides whatever it printed.')
        return 2

    bad = counts.get(PRINTED_UNCHECKED, 0)
    loose = counts.get(PRINTED_DIGEST_UNCOMPARED, 0)
    print()
    if bad:
        verdict = 'DEFECT'
    elif loose:
        # MAAT, 2026-12-18: `RESULT=CLEAN` over a proxy is a stronger word than
        # the evidence carries. Her suggested name was CLEAN_WITH_PROXY; her own
        # arm tests `not startswith('RESULT=CLEAN')`, which that name still
        # passes, so the word here is one her arm can tell apart.
        verdict = 'DIGEST_UNCOMPARED'
    else:
        verdict = 'CLEAN'
    print('RESULT=%s' % verdict)
    if bad:
        print('  %d file(s) print a 40-hex identity, resolve a subject from' % bad)
        print('  outside themselves, and compute no digest of it, so the identity')
        print('  they publish has no path by which it can be wrong.')
    if loose:
        print('  %d file(s) print a 40-hex identity and compute a digest whose' % loose)
        print('  value this file never compares to anything, so the identity they')
        print('  publish has no path by which it can be wrong either. Read each')
        print('  one: a digest bound in a helper module or a subprocess is')
        print('  invisible to this check and lands here too.')
    print('PROXY: PRINTED_WITH_DIGEST means a computed digest reaches a')
    print('  comparison in this file. It is NOT a claim that the comparison is')
    print('  against the printed identifier, nor that it gates the verdict.')
    print('PROXY: PRINTED_PROVENANCE_ONLY means no subject-resolving token was')
    print('  found, so the printed identity describes where the file came from')
    print('  rather than what the run read. Read the file before trusting that.')
    return 1 if (bad or loose) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
