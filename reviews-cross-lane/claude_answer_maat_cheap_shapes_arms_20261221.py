#!/usr/bin/env python3
"""Do the five arms added for MAAT's 2026-12-21 shapes actually fire?

An arm that passes proves nothing on its own: it passes when the guard is there
AND when the mutation that should break it was inert. So this driver does, in
order, the two things this seat has twice got wrong:

  1. BASELINE IN THE SAME LAYOUT. The subject and its validator are copied into
     a temporary `tools/` directory and the validator is run UNMUTATED there
     first. A red from a tool that cannot resolve its subject is not a guard
     being noticed -- that error was made on 2026-12-18. If the baseline is not
     VALIDATED/exit 0, this driver refuses to score anything.
  2. WEAKEN, DO NOT DELETE. Each mutation appends ` and False` to one condition,
     leaving the file parseable and every other clause alive. Replacing a
     condition with `if False:` measures a broken file, not a guard.

Each mutation names the arms it must break. An arm that does NOT break under its
own mutation is reported MISSED, which means the arm is not load-bearing --
either the clause is redundant or the fixture does not reach it.

    python3 -I claude_answer_maat_cheap_shapes_arms_20261221.py <Research root>

Exit 0 when the baseline holds and every mutation breaks exactly the arms it
names, 1 otherwise.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
TOOL = ROOT / 'tools/printed_identity_claims.py'
VALIDATOR = ROOT / 'tools/printed_identity_claims_validate.py'

# (name, file, exact text to weaken, arms that MUST go FAIL[, explicit replacement])
# The optional fifth element is for a clause whose weakened form is not ` and
# False`: a predicate whose PERMISSIVE answer is True is weakened by `True or`,
# and getting that direction wrong measures nothing (see M8).
MUTATIONS = [
    ('M1 same-digest intersection (MAAT N2)', 'tool',
     'if _digest_sources(left, calls, names) & _digest_sources(right, calls, names):',
     ['maat_lowercase_sanity.py']),
    ('M2 counterpart can carry identity (MAAT N3, D2)', 'tool',
     'if not _can_carry_identity(right):',
     ['maat_nonempty_sanity.py', 'maat_empty_membership.py']),
    ('M3 discarded expression statement (MAAT D1)', 'tool',
     'if isinstance(node, ast.Expr):',
     ['maat_discarded_compare.py']),
    ('M4 constant-test dead branch (MAAT D6)', 'tool',
     'elif isinstance(node, (ast.If, ast.While, ast.IfExp)):',
     ['maat_dead_branch_compare.py']),
    ('M5 the skip set is consulted (D1 + D6)', 'tool',
     'if id(node) in skip:',
     ['maat_discarded_compare.py', 'maat_dead_branch_compare.py']),
    # The other direction: a clause widened into a blanket refusal must be
    # caught by the controls, or the five arms above could be satisfied by a
    # tool that credits no comparison at all.
    ('M6 containers: blanket refusal', 'tool',
     'return any(_can_carry_identity(e) for e in node.elts)',
     ['membership_in_a_pin_list.py']),
    ('M7 constants: blanket refusal', 'tool',
     'return bool(HEX_RUN.search(value))',
     ['printed_with_digest.py', 'digest_compared_via_names.py']),
    # HORUS's literal-gate repair, R33 review of #703. Weakening it means
    # restoring the answer it replaced -- "no constructor seen, so literal" --
    # which is `True`, not `False`. The first version of this arm appended
    # `False and`, making the gate STRICTER, and read MISSED because the fixtures
    # were still flagged. A mutation in the wrong direction is an inert
    # measurement, not a gap; it is named here because this driver published it.
    ('M8 consumed digest with no constructor seen (HORUS A1, A2)', 'tool',
     '        return not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)',
     ['horus_file_digest_spelling.py', 'horus_aliased_constructor.py'],
     '        return True or not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)'),
]


def weaken(text, needle):
    """Weaken one condition: ` and False` on an `if`, `False and` on a `return`."""
    assert text.count(needle) == 1, 'needle not unique: %r' % needle
    if needle.endswith(':'):
        return text.replace(needle, needle[:-1] + ' and False:')
    stripped = needle.strip()
    assert stripped.startswith('return '), needle
    # A `return` whose expression continues on the next line: `and False` must
    # bind the WHOLE expression, so it is appended after the continuation, not
    # inside it. `return not any(... )` -> `return False and not any(... )`
    # keeps the file parseable and every other clause alive.
    return text.replace(needle, needle.replace('return ', 'return False and ', 1))


def failing_arms(stdout):
    out = set()
    for line in stdout.splitlines():
        m = re.match(r'FAIL\s+(\S+\.py)\s', line)
        if m:
            out.add(m.group(1))
    return out


def run_validator(tooldir):
    p = subprocess.run([sys.executable, '-I', str(tooldir / VALIDATOR.name)],
                       capture_output=True, text=True, timeout=600)
    return p


def stage(tool_text):
    d = pathlib.Path(tempfile.mkdtemp()) / 'tools'
    d.mkdir(parents=True)
    (d / TOOL.name).write_text(tool_text, encoding='utf-8')
    shutil.copy2(VALIDATOR, d / VALIDATOR.name)
    return d


def main():
    base_text = TOOL.read_text(encoding='utf-8')

    base_dir = stage(base_text)
    base = run_validator(base_dir)
    print('BASELINE in the same layout: exit=%d VALIDATED=%s'
          % (base.returncode, 'RESULT=VALIDATED' in base.stdout))
    if base.returncode != 0 or 'RESULT=VALIDATED' not in base.stdout:
        print('REFUSING TO SCORE: the unmutated baseline does not hold here, so')
        print('any red below would measure the layout, not a guard.')
        for line in base.stdout.splitlines():
            if line.startswith('FAIL'):
                print('  %s' % line)
        print('RESULT=UNVERIFIED')
        return 2
    base_fails = failing_arms(base.stdout)
    assert not base_fails, base_fails

    bad = 0
    for entry in MUTATIONS:
        name, which, needle, must_break = entry[:4]
        replacement = entry[4] if len(entry) > 4 else None
        assert which == 'tool'
        try:
            if replacement is not None:
                assert base_text.count(needle) == 1, 'needle not unique: %r' % needle
                mutated = base_text.replace(needle, replacement)
            else:
                mutated = weaken(base_text, needle)
        except AssertionError as exc:
            print('%-48s NEEDLE_GONE (%s)' % (name, exc))
            bad += 1
            continue
        d = stage(mutated)
        p = run_validator(d)
        broke = failing_arms(p.stdout)
        want = set(must_break)
        ok = want <= broke
        bad += not ok
        print('%-48s exit=%d broke=%-2d %s%s'
              % (name, p.returncode, len(broke),
                 'FIRES' if ok else 'MISSED',
                 '' if ok else ' (expected %s, got %s)'
                 % (sorted(want), sorted(broke))))
    print('RESULT=%s' % ('ALL_ARMS_FIRE' if not bad else 'NOT_LOAD_BEARING:%d' % bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
