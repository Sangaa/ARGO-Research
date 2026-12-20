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

SUBJECT_TOKENS = ('open(', 'read_text', 'read_bytes', 'subprocess', 'runpy',
                  'import_module', '__import__', 'sys.path.insert', 'os.walk',
                  'rglob', 'iterdir', 'glob(', 'listdir')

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


def _digest_names(tree, calls):
    """Names that hold a digest value, propagated until nothing new appears.

    `h = sha1(b); d = h.hexdigest(); short = d[:12]` must all count, or a
    comparison against `short` would read as a comparison of nothing.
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
                if name not in names:
                    names.add(name)
                    changed = True
    return names


def _digest_compared(tree, calls, names):
    """Does a digest value reach a comparison inside THIS file?

    BOUNDED: only this file's AST. A digest compared inside a helper module or
    a subprocess is invisible here and reports as uncompared.
    """
    if not calls:
        return False
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            if _carries_digest(node, calls, names):
                return True
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
              and node.func.attr in COMPARE_ATTRS):
            if _carries_digest(node, calls, names):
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
    names = _digest_names(tree, calls)
    compared = _digest_compared(tree, calls, names)
    reads = any(tok in source for tok in SUBJECT_TOKENS)
    return sorted(printed), sorted(documented), bool(calls), compared, reads


def label(printed, documented, digest, compared, reads):
    if printed:
        if digest:
            return PRINTED_WITH_DIGEST if compared else PRINTED_DIGEST_UNCOMPARED
        return PRINTED_UNCHECKED if reads else PRINTED_PROVENANCE_ONLY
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
            printed, documented, digest, compared, reads = classify(src)
        except SyntaxError as exc:
            unparsed.append('%s: will not parse (line %s)' % (f, exc.lineno))
            continue
        rows.append((f, label(printed, documented, digest, compared, reads),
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
