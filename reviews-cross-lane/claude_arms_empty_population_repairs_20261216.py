#!/usr/bin/env python3
"""Revert each repair; require the matching validator to go red.

A repair that lands with no arm in its validator is as unchecked as the defect
it replaced, and this house has twice shipped exactly that. So for every change
made to `tools/self_observation.py` and `tools/parallel_surface.py` on
2026-12-16, the change is undone HERE, in a throwaway copy of `tools/`, and the
validator must fail. A revert the validator does not notice means the guard is
not a guard.

Each revert asserts its anchor occurs exactly once and that the text actually
changed, before any conclusion is drawn from the result. An inert mutation
reported as a missing guard is a false finding, not a finding -- it cost this
seat a published error on 2026-12-15 and two bad fixtures while writing these
very arms.

Usage: python3 -I reviews-cross-lane/claude_arms_empty_population_repairs_20261216.py
       [path-to-tools-dir]
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(HERE), 'tools')

if not os.path.isdir(TOOLS):
    print('UNVERIFIED: no tools directory at %s' % TOOLS)
    sys.exit(2)

# (label, subject file, validator, anchor, replacement)
REVERTS = [
    # NOTE. The first version of this arm removed the early return alone and
    # the validator stayed green -- correctly: exit 2 survives, because the
    # no-record-weighed guard below catches an empty list too. The repair the
    # early return actually buys is the MESSAGE, since the other guard calls
    # an empty file "0 record(s) refused as unreadable", which is false. So
    # the arm now asks about what the change is for.
    ('an empty record list is described as rows refused as unreadable',
     'self_observation.py', 'self_observation_validate.py',
     """    if not rows:
        print('UNVERIFIED: %s held no record, so no provenance was weighed. '
              'This is not a clean result.' % argv[1])
        return 2
""",
     ''),

    ('a wholly unreadable file is passed again',
     'self_observation.py', 'self_observation_validate.py',
     """    if not weighed:
        print('\\nSELF_OBSERVATION=UNVERIFIED (all %d record(s) were refused as '
              'unreadable, so no provenance was weighed. This is not a clean '
              'result.)' % refused)
        return 2
""",
     ''),

    ('the denominator counts what was offered, not what was weighed',
     'self_observation.py', 'self_observation_validate.py',
     "          % ('FAIL' if over else 'PASS', over, weighed,",
     "          % ('FAIL' if over else 'PASS', over, len(rows),"),

    ("the origin/HEAD alias is scanned as a branch again",
     'parallel_surface.py', 'parallel_surface_validate.py',
     "    skip = {base, 'origin', 'origin/HEAD', base.replace('origin/', '')}",
     "    skip = {base, 'origin/HEAD', base.replace('origin/', '')}"),

    ('a clone that cannot see branches reports their absence again',
     'parallel_surface.py', 'parallel_surface_validate.py',
     '        able, why = _can_see_branches()\n        if not able:',
     '        able, why = _can_see_branches()\n        if False:'),

    ('an unreadable ref is counted into a clear verdict again',
     'parallel_surface.py', 'parallel_surface_validate.py',
     "    verdict = 'BUSY' if hits else ('UNVERIFIED' if unreadable else 'CLEAR')",
     "    verdict = 'BUSY' if hits else 'CLEAR'"),

    ('the branch scan exits 0 over an unreadable population again',
     'parallel_surface.py', 'parallel_surface_validate.py',
     '    if hits:\n        return 1\n    return 2 if unreadable else 0',
     '    return 1 if hits else 0'),

    ('--files drops an unreadable branch silently again',
     'parallel_surface.py', 'parallel_surface_validate.py',
     '        if hot:\n            return 1\n        return 2 if blind else 0',
     '        return 1 if hot else 0'),

    ('--files calls an unreadable branch "nobody has touched it" again',
     'parallel_surface.py', 'parallel_surface_validate.py',
     """                if row['unreadable']:
                    print('  nobody else on main, but %d branch(es) could not be '
                          'read: %s  UNVERIFIED'
                          % (len(row['unreadable']),
                             ', '.join(row['unreadable'][:5])))
                else:
                    print('  nobody else has touched it recently  ok')
""",
     """                print('  nobody else has touched it recently  ok')
"""),

]


def run_validator(tools_dir, validator):
    r = subprocess.run([sys.executable, '-I', os.path.join(tools_dir, validator)],
                       capture_output=True, text=True, timeout=1800)
    return r.returncode, r.stdout, r.stderr


print('python %s' % sys.version.split()[0])
print('tools under test: %s\n' % os.path.basename(TOOLS))

# The repaired tree must be green first, or a red revert proves nothing.
baseline = {}
for validator in ('self_observation_validate.py', 'parallel_surface_validate.py'):
    rc, out, err = run_validator(TOOLS, validator)
    baseline[validator] = rc
    print('[%s] baseline %-34s exit %s'
          % ('PASS' if rc == 0 else 'FAIL', validator, rc))

bad = [v for v, rc in baseline.items() if rc != 0]
if bad:
    print('\nUNVERIFIED: the repaired tree is not green, so no revert below '
          'can be interpreted: %s' % ', '.join(bad))
    sys.exit(2)

print()
results = []
for label, subject, validator, anchor, repl in REVERTS:
    with tempfile.TemporaryDirectory() as td:
        copy = os.path.join(td, 'tools')
        shutil.copytree(TOOLS, copy)
        path = os.path.join(copy, subject)
        text = open(path, encoding='utf-8').read()
        n = text.count(anchor)
        if n != 1:
            results.append((label, 'ANCHOR NOT UNIQUE (%d)' % n, None))
            continue
        mutated = text.replace(anchor, repl, 1)
        if mutated == text:
            results.append((label, 'REVERT INERT', None))
            continue
        open(path, 'w', encoding='utf-8').write(mutated)
        rc, out, err = run_validator(copy, validator)
        crashed = 'Traceback (most recent call last)' in err
        if crashed:
            results.append((label, 'CRASHED, NOT REFUSED', rc))
        elif rc != 0 and 'FAIL' in out:
            results.append((label, 'VALIDATOR GOES RED', rc))
        else:
            results.append((label, 'NOT GUARDED', rc))

fails = 0
for label, verdict, rc in results:
    ok = verdict == 'VALIDATOR GOES RED'
    fails += int(not ok)
    print('[%s] %-62s %s (exit=%s)'
          % ('PASS' if ok else 'FAIL', label, verdict, rc))

print('\nREVERT_ARMS %d of %d repairs are guarded by a validator that fails '
      'without them' % (len(results) - fails, len(results)))

# ----------------------------------------------------------------------
# The one check a validator cannot make about itself.
#
# `self_observation_validate.py` used to declare its own total as an
# arithmetic expression ending in a typed constant, and this cycle added three
# cases without moving it -- the same defect the house wrote down the day
# before. The total is derived from the printed rows now, but NO revert arm can
# prove that from inside: type the constant at today's value and the file is
# green and self-consistent, because a typed constant and a derived one are
# indistinguishable exactly while the constant is right.
#
# So the control is external and lives here: the total a validator DECLARES
# must equal the result rows it PRINTED. Then the mutation is applied -- type
# the constant and add a row -- and the same external check must catch what the
# validator could not.
# ----------------------------------------------------------------------
print('\nthe total a validator declares must equal the rows it printed')


def declared_and_printed(out):
    rows = sum(1 for ln in out.splitlines() if ln[:6] in ('  ok  ', '  FAIL'))
    declared = None
    for ln in out.splitlines():
        if ln.startswith('discriminating:') and '(' in ln:
            declared = int(ln.rsplit('/', 1)[1].rstrip(')').strip())
    return declared, rows


ext = 0
for validator in ('self_observation_validate.py', 'parallel_surface_validate.py'):
    rc, out, err = run_validator(TOOLS, validator)
    declared, rows = declared_and_printed(out)
    ok = declared == rows
    ext += int(not ok)
    print('[%s] %-46s declared %s, printed %s'
          % ('PASS' if ok else 'FAIL', validator, declared, rows))

with tempfile.TemporaryDirectory() as td:
    copy = os.path.join(td, 'tools')
    shutil.copytree(TOOLS, copy)
    path = os.path.join(copy, 'self_observation_validate.py')
    text = open(path, encoding='utf-8').read()
    anchor = '    sys.stdout = counted.inner\n    total = counted.rows'
    n = text.count(anchor)
    if n != 1:
        print('[FAIL] the typed-constant mutation: ANCHOR NOT UNIQUE (%d)' % n)
        ext += 1
    else:
        base_declared, base_rows = declared_and_printed(
            run_validator(copy, 'self_observation_validate.py')[1])
        mutated = text.replace(
            anchor,
            "    print('  ok   one more row, which a derived total must see')\n"
            "    sys.stdout = counted.inner\n    total = %d" % base_rows, 1)
        assert mutated != text
        open(path, 'w', encoding='utf-8').write(mutated)
        rc, out, err = run_validator(copy, 'self_observation_validate.py')
        declared, rows = declared_and_printed(out)
        inside_green = (rc == 0)
        outside_catches = (declared != rows)
        print('[%s] a typed total with the table moved: validator exit %s, '
              'declared %s, printed %s'
              % ('PASS' if (inside_green and outside_catches) else 'FAIL',
                 rc, declared, rows))
        if not (inside_green and outside_catches):
            ext += 1
        print('       the validator stays green and this external check does '
              'not; that asymmetry IS the finding, not a failure of either')

print('\nEXTERNAL_TOTAL_CHECK %s' % ('PASS' if not ext else 'FAIL'))
fails += ext
print('SCOPE: that each listed change is load-bearing in its validator. NOT '
      'that\n  the repairs are complete, and not a claim about any guard not '
      'listed here.')
sys.exit(1 if fails else 0)
