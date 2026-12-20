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
                  'stdin', 'sqlite3', 'fileinput', 'os.read(', 'mmap')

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
        return True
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


def _params(node):
    """Every parameter name this function binds, so it shadows an outer name."""
    a = getattr(node, 'args', None)
    if a is None:
        return set()
    out = {p.arg for p in list(a.posonlyargs) + list(a.args) + list(a.kwonlyargs)}
    for extra in (a.vararg, a.kwarg):
        if extra is not None:
            out.add(extra.arg)
    return out


def _enclosing_evaluated(scope):
    """The parts of a nested def that run in the scope AROUND it.

    A default argument and a decorator are evaluated where the `def` statement
    sits, not inside the function, so `def check(d=(d == pin))` genuinely
    compares the enclosing `d`. Reported by the Codex reviewer on #694 (comment
    4995411519) and reproduced before this repair: parameter shadowing hid that
    comparison and the file read as PRINTED_DIGEST_UNCOMPARED.
    """
    out = []
    a = getattr(scope, 'args', None)
    if a is not None:
        out.extend(d for d in a.defaults if d is not None)
        out.extend(d for d in a.kw_defaults if d is not None)
    out.extend(getattr(scope, 'decorator_list', None) or ())
    return out


def _body_children(node):
    """A node's children that belong to the scope's own body.

    A function's `arguments` node is excluded when `node` is itself a scope: its
    defaults were evaluated by the scope AROUND it, and that scope has already
    read them. Re-reading them here would resolve them against this function's
    own parameters, which is the first half of the mistake the Codex reviewer
    found on #696 (comment 4995479452).

    This exclusion is REDUNDANT with `_child_scopes` walking those defaults from
    the parent, and it is kept for correctness, not for effect: measured
    2026-12-21, removing it changes no verdict on either #696 shape and no label
    across the 383-file population, because the extra read it allows is strictly
    more restrictive and the results are ORed. It therefore has no arm, and the
    probe says so rather than claiming one.
    """
    args = getattr(node, 'args', None) if isinstance(node, SCOPES) else None
    for child in ast.iter_child_nodes(node):
        if args is not None and child is args:
            continue
        yield child


def _expression_here(part):
    """An enclosing-evaluated expression's nodes, stopping at a scope boundary.

    A lambda written inside a default is evaluated in the enclosing scope, but
    its BODY is the lambda's own scope and its parameters shadow. Scanning the
    body here with enclosing names made `def check(cb=lambda d: d == pin)` read
    as a binding of the module's `d` -- a false CLEAN, the second half of the
    same mistake (Codex on #696, comment 4995479448).
    """
    if isinstance(part, SCOPES):
        # The expression IS a lambda. Its body is its own scope; only the
        # defaults of ITS parameters are evaluated out here.
        for own in _enclosing_evaluated(part):
            yield from _expression_here(own)
        return
    yield part
    for child in ast.iter_child_nodes(part):
        yield from _expression_here(child)


def _own_statements(node):
    """This scope's nodes, NOT descending into a nested function or lambda."""
    for child in _body_children(node):
        if isinstance(child, SCOPES):
            for part in _enclosing_evaluated(child):
                yield from _expression_here(part)
            continue
        yield child
        yield from _own_statements(child)


def _child_scopes(scope):
    """Lexical child scopes of THIS scope, each reached once.

    Two kinds, and conflating them was the #696 defect:
      * a scope in the body -- its own names shadow, parent is this scope;
      * a scope inside a nested def's defaults or decorators -- those run HERE,
        so its parent is this scope too, not the def it is attached to.

    `ast.walk` is not used: it returns every descendant function, so recursing
    over it visited a chain of nested functions once per ancestor. Measured on
    #694's head, 16 nested functions took 0.749s against 0.037s at 4, doubling
    per level (Codex on #694, comment 4995411511).
    """
    found = []

    def in_expression(part):
        for sub in ast.iter_child_nodes(part):
            if isinstance(sub, SCOPES):
                found.append(sub)
            else:
                in_expression(sub)
        if isinstance(part, SCOPES):
            found.append(part)

    def visit(node):
        for child in _body_children(node):
            if isinstance(child, SCOPES):
                found.append(child)
                for part in _enclosing_evaluated(child):
                    in_expression(part)
            else:
                visit(child)

    visit(scope)
    return found


def _digest_names(scope, calls, inherited):
    """Digest-bearing names visible in ONE scope.

    Scoped since 2026-12-21. ARGO (Library card
    `a-digest-inside-a-comparison-is-not-a-digest-compared-20261221`, from a test
    of Research #690) showed the name set was file-global, so an unrelated
    function whose parameter happened to reuse the digest's name made a
    discarded digest read as compared.
    """
    names = set(inherited) - _params(scope) if isinstance(scope, SCOPES) else set(inherited)
    changed = True
    while changed:
        changed = False
        for node in _own_statements(scope):
            if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign,
                                     ast.NamedExpr)):
                continue
            value = getattr(node, 'value', None)
            if value is None or not _carries_digest(value, calls, names):
                continue
            for name in _assigned_names(node):
                if name not in names:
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


def _binds(left, right, calls, names):
    """Does comparing these two operands bind the digest to anything?"""
    if not _is_digest_operand(left, calls, names):
        return False
    # `_h == _h` compares the digest with itself and binds nothing.
    if ast.dump(left) == ast.dump(right):
        return False
    # `_h == None` / `_h != None`: existence, not identity of content.
    if isinstance(right, ast.Constant) and right.value is None:
        return False
    return True


def _compared_in_scope(scope, calls, names):
    for node in _own_statements(scope):
        if isinstance(node, ast.Compare):
            operands = [node.left] + list(node.comparators)
            for op, i in zip(node.ops, range(len(node.ops))):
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


def _digest_compared(tree, calls):
    """Does a digest value reach a BINDING comparison inside THIS file?

    Binding means all of: the digest is a direct operand (not nested inside a
    call), the other operand is a different expression and not None, and the
    operator tests equality or membership rather than identity. ARGO's four
    shapes -- `len(_h) == 40`, `_h is not None`, `_h == _h`, and a reused name
    in an unrelated function -- each failed one of those and each used to read
    as compared.

    BOUNDED: only this file's AST. A digest compared inside a helper module or
    a subprocess is invisible here and reports as uncompared.
    """
    if not calls:
        return False

    def walk(scope, inherited):
        names = _digest_names(scope, calls, inherited)
        if _compared_in_scope(scope, calls, names):
            return True
        for child in _child_scopes(scope):
            if walk(child, names):
                return True
        return False

    return walk(tree, set())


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
    compared = _digest_compared(tree, calls)
    reads = any(tok in source for tok in SUBJECT_TOKENS)
    literal_digests = _digests_are_literal_only(tree)
    return (sorted(printed), sorted(documented), bool(calls), compared, reads,
            literal_digests)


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
