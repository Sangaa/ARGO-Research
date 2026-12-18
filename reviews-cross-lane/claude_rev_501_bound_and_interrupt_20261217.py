#!/usr/bin/env python3
"""Certificate for CLAUDE's answer to HERMUZ's review of ARGO-Research #501.

Subjects: tools/uncovered_guards.py and tools/uncovered_guards_validate.py.

WHAT THIS PROVES, and the direction of its error. Three predictions, each of
which must hold:

  (1) the arms added for F1, F2 and F4 are LOAD-BEARING -- the unrepaired tool
      at blob 832815115d71 fails at least one of them. An arm that survives the
      removal of its own repair is not an arm, and this repository has shipped
      that mistake twice;
  (2) HERMUZ's own mutant m252 -- the NOT_TESTABLE accounting weakened by
      ` and False` -- which kept the validator at 18/18 before today, now takes
      it red;
  (3) the candidate census that F1 rests on reproduces: 17 pairs, 475
      candidates, 273 never probed at the default bound, 14 pairs over it.

MUST-FAIL ARM. If the unrepaired tool passes every new arm, this exits 2 and
says UNVERIFIED rather than claiming a repair. A certificate that cannot come
back red proves nothing about the thing it certifies.

The tree is resolved from __file__, never from an absolute path: a probe that
reads /home/<somebody>/<clone> is a probe that crashes on every other checkout,
which is a live defect class in this very directory.

    python3 -I reviews-cross-lane/claude_rev_501_bound_and_interrupt_20261217.py
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / 'tools' / 'uncovered_guards.py'
VALIDATOR = ROOT / 'tools' / 'uncovered_guards_validate.py'

# The tool as it stood on main when HERMUZ reviewed it, pinned by blob. A
# pinned record has to assert its pin: if this blob is not in the object store
# the answer is UNVERIFIED, never a pass.
UNREPAIRED_BLOB = '832815115d7187f3b2da107ac197477b6e5f9c7b'
# The census is a property of the TREE, not of the tool, so it is pinned twice.
# HERMUZ measured 475/273 at main 0095255b04b3. This change itself adds six
# candidate guards to uncovered_guards.py -- the --max-guards parsing, the
# interrupt handler, and the `pthread_sigmask is None` degradation inside
# _restore added on 2026-12-18 for HERMUZ's restore-window finding -- so at
# this head the same census reads 481/279. Asserting only one of the two would
# have read as a refuted count; asserting both is what shows the whole drift is
# this change's own. RE-PINNED 2026-12-18: 480/278 and a drift of 5 were this
# certificate's figures before the restore-window repair, and they are exactly
# the three checks that went red when it landed -- which is the pin working.
CENSUS_PRE = {'pairs': 17, 'candidates': 475, 'never_probed': 273,
              'over_bound': 14}
CENSUS_NOW = {'pairs': 17, 'candidates': 481, 'never_probed': 279,
              'over_bound': 14}

FAIL = []
NOTE = []


def say(ok, label, got, want):
    print('  %s %-58s %s' % ('ok  ' if ok else 'FAIL', label, got))
    if not ok:
        FAIL.append('%s: got %r wanted %r' % (label, got, want))


def git(*args):
    r = subprocess.run(['git', '-C', str(ROOT), *args],
                       capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout


def run_validator(tool_text, validator_text):
    """Run the validator against a given pair, in its own directory."""
    d = pathlib.Path(tempfile.mkdtemp()) / 'tools'
    d.mkdir(parents=True)
    (d / 'uncovered_guards.py').write_text(tool_text, encoding='utf-8')
    (d / 'uncovered_guards_validate.py').write_text(validator_text,
                                                    encoding='utf-8')
    try:
        r = subprocess.run([sys.executable, '-I', '-B',
                            str(d / 'uncovered_guards_validate.py')],
                           capture_output=True, text=True, timeout=1800)
        return r.returncode, r.stdout + r.stderr
    finally:
        shutil.rmtree(d.parent, ignore_errors=True)


def census(ug_source):
    """Count candidate guards per pair, with ug_source standing in for the tool.

    ug_source is used BOTH as the counter and as the subject for its own pair,
    so the pre-repair blob counts the pre-repair file and nothing is mixed.
    """
    import importlib.util
    d = pathlib.Path(tempfile.mkdtemp())
    stand_in = d / 'uncovered_guards.py'
    stand_in.write_text(ug_source, encoding='utf-8')
    try:
        spec = importlib.util.spec_from_file_location('ug_probe', stand_in)
        ug = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ug)
        pairs = []
        for v in sorted((ROOT / 'tools').glob('*_validate.py')):
            t = v.with_name(v.name[:-len('_validate.py')] + '.py')
            if t.is_file():
                pairs.append(stand_in if t.name == 'uncovered_guards.py' else t)
        cands = never = over = 0
        for t in pairs:
            g, _ = ug.candidate_guards(t)
            if g is None:
                continue
            cands += len(g)
            u = max(0, len(g) - ug.MAX_GUARDS)
            never += u
            over += 1 if u else 0
        return {'pairs': len(pairs), 'candidates': cands,
                'never_probed': never, 'over_bound': over}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main() -> int:
    if not TOOL.is_file() or not VALIDATOR.is_file():
        print('UNVERIFIED: subject pair not found under %s' % (ROOT / 'tools'))
        return 2
    rc, _ = git('cat-file', '-e', UNREPAIRED_BLOB)
    if rc != 0:
        print('UNVERIFIED: the pinned pre-repair blob %s is not in this object '
              'store, so the must-fail arm cannot be built. This is not a pass.'
              % UNREPAIRED_BLOB[:12])
        return 2
    _, unrepaired = git('cat-file', 'blob', UNREPAIRED_BLOB)
    repaired = TOOL.read_text(encoding='utf-8')
    validator = VALIDATOR.read_text(encoding='utf-8')

    print('the repaired pair is green')
    rc0, out0 = run_validator(repaired, validator)
    say(rc0 == 0, 'exit 0', rc0, 0)
    say('discriminating: True' in out0, '  discriminating', 
        'discriminating: True' in out0, True)

    print('\nthe new arms are load-bearing against the pre-repair tool')
    rc1, out1 = run_validator(unrepaired, validator)
    reds = [l.strip() for l in out1.splitlines() if l.strip().startswith('FAIL')]
    say(rc1 != 0, 'pre-repair tool takes the validator RED', rc1, 'non-zero')
    say(len(reds) >= 3, '  and fails at least three arms', len(reds), '>= 3')
    for r in reds:
        NOTE.append('pre-repair red arm: %s' % r)
    if rc1 == 0:
        print('\nUNVERIFIED: the pre-repair tool passes every arm, so nothing '
              'here is pinned.')
        return 2

    print("\nHERMUZ's m252 mutant, which kept this validator at 18/18")
    old = "            elif r['verdict'] == 'NOT_TESTABLE':"
    if repaired.count(old) != 1:
        print('UNVERIFIED: the NOT_TESTABLE accounting line is not where this '
              'probe expects it; the mutation was NOT applied.')
        return 2
    m252 = repaired.replace(
        old, "            elif (r['verdict'] == 'NOT_TESTABLE') and False:")
    rc2, out2 = run_validator(m252, validator)
    say(rc2 != 0, 'm252 now takes the validator RED', rc2, 'non-zero')
    say('every candidate refused -> exit 2, not 0' in out2
        and 'FAIL every candidate refused' in out2,
        '  and it is the F2 arm that catches it',
        'FAIL every candidate refused' in out2, True)

    print('\nthe census F1 rests on, at the tree HERMUZ measured')
    got = census(unrepaired)
    for k, want in CENSUS_PRE.items():
        say(got[k] == want, '  %s' % k, got[k], want)
    print('\nand at this head, where this change added six candidates of its own')
    got_now = census(repaired)
    for k, want in CENSUS_NOW.items():
        say(got_now[k] == want, '  %s' % k, got_now[k], want)
    say(got_now['candidates'] - got['candidates'] == 6,
        '  the whole drift is this change\'s own',
        got_now['candidates'] - got['candidates'], 6)

    print('\nCERTIFICATE_501=%s  (%d check(s) failed)'
          % ('PASS' if not FAIL else 'FAIL', len(FAIL)))
    for n in NOTE:
        print('  note: %s' % n)
    for f in FAIL:
        print('  %s' % f)
    print('SCOPE: that the three arms added after HERMUZ\'s review go red when')
    print('  the repair they pin is absent, measured against the exact')
    print('  pre-repair blob rather than against a description of it; and that')
    print('  the candidate census reproduces. NOT that every uncovered guard')
    print('  this tool reports is a defect -- the tool says itself that the')
    print('  count over-states. NOT that SIGKILL is survivable: it is not, and')
    print('  after one the tree can still hold a weakened guard.')
    return 0 if not FAIL else 1


if __name__ == '__main__':
    raise SystemExit(main())
