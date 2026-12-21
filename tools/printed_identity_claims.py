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


def _scope_map(tree):
    """For every node, the innermost scope holding it; and each scope's parent.

    Added 2026-12-21. The bound-once rule alone credited a reference ANYWHERE in
    the file to a binding made inside one function: a helper with a local
    `hash = sha1(...).hexdigest()` plus a module-level `assert hash != 0` -- the
    BUILTIN hash -- printed RESULT=CLEAN over a discarded digest. Reported by
    the Codex reviewer on #705 (comment 4995599307) and reproduced before this
    repair. It also refutes what that record claimed for the rule: that it only
    ever under-credits. It over-credits too, and this is the repair for that.

    No name resolution is modelled here -- only containment, which is the weaker
    question: is this reference inside the region the binding lives in?
    """
    owner, parent = {}, {}
    parent[id(tree)] = None
    owner[id(tree)] = id(tree)
    # An explicit stack, not Python recursion. A VALID file with a deep enough
    # expression (measured: `x = 1 + 1 + …`, 1200 terms) raised RecursionError
    # from the recursive version and ABORTED the whole census -- no per-file
    # rows, no UNVERIFIED, and exit 1, which is the DEFECT code, so a caller
    # reading the status alone would record a verdict never reached. Reported by
    # the Codex reviewer on #707 (comment 4995712176).
    stack = [(tree, tree)]
    while stack:
        node, scope = stack.pop()
        owner[id(node)] = id(scope)
        for child in ast.iter_child_nodes(node):
            if not isinstance(child, SCOPES):
                stack.append((child, scope))
                continue
            parent[id(child)] = id(scope)
            owner[id(child)] = id(scope)
            # A default, an annotation and a decorator are evaluated where the
            # `def` stands, so a binding made in one -- a walrus -- belongs to
            # the ENCLOSING scope, not to the function. Codex on #707, comment
            # 4995712175.
            args = getattr(child, 'args', None)
            outward = list(getattr(child, 'decorator_list', None) or ())
            if args is not None:
                outward += [d for d in args.defaults if d is not None]
                outward += [d for d in args.kw_defaults if d is not None]
                outward += [a.annotation for a in
                            (list(args.posonlyargs) + list(args.args)
                             + list(args.kwonlyargs))
                            if a.annotation is not None]
            for part in outward:
                stack.append((part, scope))
            for sub in ast.iter_child_nodes(child):
                if sub is not args and sub not in outward:
                    stack.append((sub, child))
    return owner, parent


def _visible_from(ref_scope, binding_scope, parent):
    """Is a binding made in `binding_scope` in scope at `ref_scope`?"""
    seen = set()
    cur = ref_scope
    while cur is not None and cur not in seen:
        if cur == binding_scope:
            return True
        seen.add(cur)
        cur = parent.get(cur)
    return False


def _digest_names(tree, calls, bindings, owner):
    """Names bound exactly once in the file, to a digest, with where.

    Returns {name: id of the scope the binding was made in}.
    `h = sha1(b); d = h.hexdigest(); short = d[:12]` all count. A name bound
    more than once anywhere does not, whatever it was bound to.
    """
    names = {}
    changed = True
    while changed:
        changed = False
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign,
                                     ast.NamedExpr)):
                continue
            value = getattr(node, 'value', None)
            if value is None or not _carries_digest(value, calls, set(names)):
                continue
            for name in _assigned_names(node):
                if bindings.get(name, 0) == 1 and name not in names:
                    names[name] = owner.get(id(node), id(tree))
                    changed = True
    return names


def _is_digest_operand(node, calls, names, owner=None, parent=None):
    """Is this expression ITSELF the digest, rather than merely containing it?

    `len(_h)` contains the digest and is not the digest: comparing it to 40
    proves the string is a hex digest's length, not that it matches a subject.
    A slice or an index of a digest name still IS the digest value.
    """
    while isinstance(node, ast.Subscript):
        node = node.value
    if id(node) in calls:
        return True
    if not (isinstance(node, ast.Name) and node.id in names):
        return False
    if owner is None or parent is None:          # containment not asked for
        return True
    return _visible_from(owner.get(id(node)), names[node.id], parent)


def _binds(left, right, calls, names, owner=None, parent=None):
    """Does comparing these two operands bind the digest to anything?"""
    if not _is_digest_operand(left, calls, names, owner, parent):
        return False
    # `_h == _h` compares the digest with itself and binds nothing.
    if ast.dump(left) == ast.dump(right):
        return False
    # `_h == None` / `_h != None`: existence, not identity of content.
    if isinstance(right, ast.Constant) and right.value is None:
        return False
    return True


def _digest_compared(tree, calls, names, owner, parent):
    """Does a digest value reach a BINDING comparison anywhere in this file?

    Binding means all of: the digest is a direct operand (not nested inside a
    call), the other operand is a different expression and not None, and the
    operator tests equality or membership rather than identity.

    BOUNDED: only this file's AST. A digest compared inside a helper module or
    a subprocess is invisible here and reports as uncompared.
    """
    if not calls or not (names or calls):
        return False
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            operands = [node.left] + list(node.comparators)
            for i, op in enumerate(node.ops):
                if not isinstance(op, BINDING_OPS):
                    continue
                a, b = operands[i], operands[i + 1]
                if (_binds(a, b, calls, names, owner, parent)
                        or _binds(b, a, calls, names, owner, parent)):
                    return True
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
              and node.func.attr in COMPARE_ATTRS and node.args):
            recv, arg = node.func.value, node.args[0]
            if (_binds(recv, arg, calls, names, owner, parent)
                    or _binds(arg, recv, calls, names, owner, parent)):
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
    owner, parent = _scope_map(tree)
    names = _digest_names(tree, calls, _all_bindings(tree), owner)
    compared = _digest_compared(tree, calls, names, owner, parent)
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
