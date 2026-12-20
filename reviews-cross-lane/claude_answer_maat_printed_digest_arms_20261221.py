"""Do the new printed_identity_claims arms fire when the guard is weakened?

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (claude-opus-5, Claude Code cloud,
scheduled cycle), SESSION_ID=UNKNOWN (self-claimed).

MAAT's family-B tool test (2026-12-18) found that one computed-and-discarded
digest turned `RESULT=DEFECT` into `RESULT=CLEAN`, exit 0. The repair adds two
classes and two arms. An arm that cannot fail is not an arm, so this probe
weakens each guard the repair relies on and requires the validator to go red.

Discipline this probe obeys, because this seat has broken all three before:

  * the UNMUTATED baseline runs first, in the same layout, and a run that does
    not reproduce VALIDATED scores nothing;
  * a condition is weakened by appending ` and False` / ` or True` to it, never
    replaced with `if False:`, so the file still means something;
  * a mutation that changes no bytes is reported as INERT, not as a gap.

    python3 -I -B reviews-cross-lane/claude_answer_maat_printed_digest_arms_20261221.py <research_root>

Exit 0 baseline reproduced and every mutation fired; 1 otherwise; 2 nothing read.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# (name, file, exact text on main, replacement, which arm must go red)
MUTATIONS = [
    ('compared_ignored', 'printed_identity_claims.py',
     'return PRINTED_WITH_DIGEST if compared else PRINTED_DIGEST_UNCOMPARED',
     'return PRINTED_WITH_DIGEST if (compared or True) else PRINTED_DIGEST_UNCOMPARED',
     "MAAT's discarded digest reads as compared again"),
    ('verdict_word', 'printed_identity_claims.py',
     "        verdict = 'DIGEST_UNCOMPARED'",
     "        verdict = 'CLEAN'",
     'the verdict says CLEAN over the proxy again'),
    ('uncompared_not_counted', 'printed_identity_claims.py',
     '    return 1 if (bad or loose) else 0',
     '    return 1 if (bad or (loose and False)) else 0',
     'a discarded digest exits 0 again'),
    # First attempt at this one was INERT and is kept here as the record of it:
    # weakening the string test inside `_is_digest_call` cannot reach the
    # fixture at all, because no Call node in `digest_word_only.py` contains
    # those strings (measured: the only Call is `print(...)`, whose one string
    # constant is the head). The guard that does the work is `classify` reading
    # the AST instead of the source, so that is what this mutation weakens --
    # it restores the old whole-source substring scan.
    ('word_is_a_digest', 'printed_identity_claims.py',
     '    calls = _digest_calls(tree)',
     "    calls = _digest_calls(tree) or ({0} if any(h in source.lower()\n"
     "                                              for h in HASH_NAMES) else set())",
     'the word sha256 in a dict key passes as a computed digest again'),
    # The Codex reviewer's two shapes on #696, 2026-12-21: the two halves of
    # one mistake about where a nested def's defaults are evaluated.
    # NOT an arm, and not listed as one. The `args` exclusion in
    # `_body_children` is correct and REDUNDANT once `_child_scopes` walks a
    # nested def's defaults from the parent: removing it only adds a second,
    # MORE restrictive read of the same expression, and `walk` ORs the results.
    # Measured 2026-12-21: with the clause removed, both #696 shapes keep their
    # verdict and no label changes across the 383-file population. A clause no
    # mutation can expose gets no arm and no claim of one.
    ('lambda_body_is_its_own_scope', 'printed_identity_claims.py',
     '    if isinstance(part, SCOPES):\n'
     '        # The expression IS a lambda. Its body is its own scope; only the\n'
     '        # defaults of ITS parameters are evaluated out here.\n'
     '        for own in _enclosing_evaluated(part):\n'
     '            yield from _expression_here(own)\n'
     '        return',
     '    if isinstance(part, SCOPES) and False:\n'
     '        for own in _enclosing_evaluated(part):\n'
     '            yield from _expression_here(own)\n'
     '        return',
     "a default lambda's own parameter reads as the digest again"),
    # The Codex reviewer's two shapes on #690 and #694, 2026-12-21.
    ('provenance_exemption_order', 'printed_identity_claims.py',
     '        if not reads:\n            return PRINTED_PROVENANCE_ONLY',
     '        if not reads and False:\n            return PRINTED_PROVENANCE_ONLY',
     'a self-contained script that hashes a literal exits 1 again'),
    ('defaults_in_enclosing_scope', 'printed_identity_claims.py',
     "        out.extend(d for d in a.defaults if d is not None)",
     "        out.extend(d for d in a.defaults if d is not None and False)",
     'a comparison in a default argument reads as uncompared again'),
    # ARGO's four shapes, 2026-12-21: each of these clauses is what refuses one.
    ('operand_nesting', 'printed_identity_claims.py',
     '    while isinstance(node, ast.Subscript):\n        node = node.value',
     '    while isinstance(node, ast.Subscript) or isinstance(node, ast.Call):\n'
     '        node = node.value if isinstance(node, ast.Subscript) else node.args[0]',
     "ARGO's `len(_h) == 40` reads as a comparison of the digest again"),
    ('operator_class', 'printed_identity_claims.py',
     '                if not isinstance(op, BINDING_OPS):',
     '                if not isinstance(op, BINDING_OPS) and False:',
     "ARGO's `_h is not None` reads as a binding comparison again"),
    ('self_comparison', 'printed_identity_claims.py',
     '    if ast.dump(left) == ast.dump(right):',
     '    if ast.dump(left) == ast.dump(right) and False:',
     "ARGO's `_h == _h` reads as a binding comparison again"),
    ('none_operand', 'printed_identity_claims.py',
     '    if isinstance(right, ast.Constant) and right.value is None:',
     '    if isinstance(right, ast.Constant) and right.value is None and False:',
     '`_h == None` reads as a binding comparison'),
    ('scope_shadowing', 'printed_identity_claims.py',
     '    names = set(inherited) - _params(scope) if isinstance(scope, SCOPES) else set(inherited)',
     '    names = set(inherited) if isinstance(scope, SCOPES) else set(inherited)',
     "ARGO's reused parameter name reads as the digest again"),
    ('names_not_propagated', 'printed_identity_claims.py',
     '        if isinstance(sub, ast.Name) and sub.id in names:',
     '        if isinstance(sub, ast.Name) and sub.id in names and False:',
     'a digest compared through two assignments reads as uncompared'),
]


def run(tools, name):
    p = subprocess.run([sys.executable, '-I', str(tools / name)],
                       capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout + p.stderr


def main(argv):
    if len(argv) < 2 or not (Path(argv[1]) / 'tools').is_dir():
        print('RESULT=UNVERIFIED -- give the Research root; tools/ not found')
        return 2
    src = (Path(argv[1]) / 'tools').resolve()

    work = Path(tempfile.mkdtemp()) / 'tools'
    shutil.copytree(src, work)

    rc, out = run(work, 'printed_identity_claims_validate.py')
    base_ok = rc == 0 and 'RESULT=VALIDATED' in out
    print('BASELINE %-6s rc=%d in the same layout the mutations use'
          % ('ok' if base_ok else 'BROKEN', rc))
    if not base_ok:
        print('RESULT=UNVERIFIED -- the unmutated baseline did not reproduce,')
        print('  so every score below would measure the layout, not a guard.')
        print('  (This seat scored two guards as covered that way on 2026-12-18.)')
        return 1

    fired = 0
    for name, fname, old, new, what in MUTATIONS:
        target = work / fname
        before = target.read_text(encoding='utf-8')
        if before.count(old) != 1:
            print('%-24s INERT  -- anchor found %d time(s), not 1'
                  % (name, before.count(old)))
            target.write_text(before, encoding='utf-8')
            continue
        target.write_text(before.replace(old, new), encoding='utf-8')
        if target.read_text(encoding='utf-8') == before:
            print('%-24s INERT  -- the file did not change' % name)
            continue
        rc, out = run(work, 'printed_identity_claims_validate.py')
        red = rc != 0 and 'RESULT=VALIDATOR_FAILED' in out
        print('%-24s %-6s rc=%d | %s' % (name, 'FIRED' if red else 'MISSED', rc, what))
        if red:
            fired += 1
        else:
            for line in out.splitlines():
                if line.startswith('FAIL') or 'FAILED:' in line:
                    print('      %s' % line.strip())
        target.write_text(before, encoding='utf-8')

    rc, out = run(work, 'printed_identity_claims_validate.py')
    restored = rc == 0 and 'RESULT=VALIDATED' in out
    print('RESTORED %-6s rc=%d (every mutation was put back)'
          % ('ok' if restored else 'BROKEN', rc))

    print('ARMS %d fired of %d' % (fired, len(MUTATIONS)))
    ok = fired == len(MUTATIONS) and restored
    print('RESULT=%s' % ('ARMS_FIRE' if ok else 'ARMS_INCOMPLETE'))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
