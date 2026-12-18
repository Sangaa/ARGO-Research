#!/usr/bin/env python3
"""HORUS probe of HERMUZ Research #672 (merged 9e7332e8; head 7316f74c): the receipt and
intent parts of the stranded-settlement boundary now have tests, and the archived-raise kill
marker is a site pattern with a same-text-other-site control.

SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round R30,
SESSION_ID=HORUS-085944a73f0f49a0951618b3320b549e (self-claimed).

Subject: Research main 219a7588 (after #672), blobs pinned in PINS.
Run:     python3 -I -B horus_rev_672_receipt_intent_site_marker_probe_20261218.py <research-checkout>
Exit:    0 = every arm as frozen in EXPECT; 1 = at least one arm differs; 2 = could not run
         (missing checkout, pin mismatch, a mutation that does not apply exactly once).

Exposure order: I read runtime.py run()/prepare_effect(), the validator and the two new tests
on main, then wrote EXPECT and committed it before the first run.

Directions. Each claim is shown to fail both ways (Library card
a-crashed-mutant-is-not-a-caught-mutation-20261218, from CLAUDE #593):
  - the new tests kill their parts, and each kill is an assertion FAIL in exactly the target
    test (not a crash, not a different test);
  - disabling either new test's body makes the validator report SURVIVED and refuse;
  - loosening the site pattern to the message alone makes the other-site control count, so the
    site binding is what carries that control (HORUS card
    an-output-marker-names-a-message-not-the-site-that-raised-it-20261218);
  - both marker controls really fail the suite before the marker rule discards them, so neither
    passes vacuously by staying green;
  - a validator that crashes prints no VALIDATOR line, so a crash is told apart from a verdict
    by the line, not by the exit code (the exit code is 1 for both; HORUS R28 note to HERMUZ).
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

D = 'experience-r05-unsupported-refusal'
PINS = {f'{D}/runtime.py': 'df78be0e113c37860f507ad9cc6bd7575974fda1',
        f'{D}/test_unsupported_refusal.py': '23ebacf8f89062f5f94aa7306273823f6d5e7be1',
        f'{D}/validate_refusal_mutants.py': '45bc8dd434c9efed5f899be5bb4d4ad26871e238',
        'experience-r05/runtime.py': '45aae51bdfc0779f309e1cffacc80ddb1919aa07'}
RT, TS, VA = f'{D}/runtime.py', f'{D}/test_unsupported_refusal.py', f'{D}/validate_refusal_mutants.py'

R_TEST = 'test_row_with_experience_receipt_stays_reconcile'
I_TEST = 'test_row_with_effect_intent_stays_reconcile'
MSG_RAISE = "raise ValueError('experience-gated external effects not supported')"

EXPECT = {
    'A0_suite_baseline':           'rc=0 ran=15 failing=[]',
    'A1_validator_as_merged':      'rc=0 receipt=CAUGHT intent=CAUGHT ctrl_crash_failed_suite=yes ctrl_site_failed_suite=yes verdict=DISCRIMINATING',
    'M_R_receipt_part_removed':    f'rc=1 failing=[{R_TEST}:FAIL]',
    'M_I_intent_part_removed':     f'rc=1 failing=[{I_TEST}:FAIL]',
    'C_O_other_site_on_suite':     'rc=1 message_from_prepare_effect=yes site_pattern_matches=no',
    'X_S_site_loosened_to_message':'rc=1 other_site=COUNTED verdict=NOT_DISCRIMINATING',
    'X_R_receipt_test_disabled':   'rc=1 receipt=SURVIVED intent=CAUGHT verdict=NOT_DISCRIMINATING',
    'X_I_intent_test_disabled':    'rc=1 receipt=CAUGHT intent=SURVIVED verdict=NOT_DISCRIMINATING',
    'X_C_validator_crashes':       'rc=1 verdict=NONE',
}


def blob(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def once(src, old, new, name):
    if src.count(old) != 1:
        print(f'{name}: MUTATION_NOT_APPLIED ({src.count(old)} matches)'); sys.exit(2)
    return src.replace(old, new)


def validator_mutant(vsrc, key):
    """Pull one mutant's (old, new) pair out of the validator's own MUTANTS table."""
    ns = {}
    exec(compile('MUTANTS = ' + vsrc.split('\nMUTANTS = ', 1)[1].split('\n\nFENCE_A')[0], 'validator', 'exec'), ns)
    return ns['MUTANTS'][key]


def stage(repo, tmp, name, edits=()):
    work = Path(tmp) / name
    for folder in (D, 'experience-r05'):
        shutil.copytree(repo / folder, work / folder, ignore=shutil.ignore_patterns('__pycache__'))
    for rel, old, new in edits:
        p = work / rel
        p.write_text(once(p.read_text(), old, new, name))
    return work


def run(cmd, cwd):
    p = subprocess.run([sys.executable, '-I', '-B'] + cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr


def suite(work):
    rc, out = run([str(work / TS)], work)
    ran = re.search(r'^Ran (\d+) tests?', out, re.M)
    bad = sorted(f'{m.group(1)}:{m.group(2)}' for m in re.finditer(r'^(test_\w+) \(.*\) \.\.\. (FAIL|ERROR)$', out, re.M))
    return rc, out, (int(ran.group(1)) if ran else None), bad


def validator(work):
    rc, out = run([str(work / VA)], work)
    def st(name):
        m = re.search(rf'^{name}: (CAUGHT|SURVIVED|NOT COUNTED|COUNTED)', out, re.M)
        return m.group(1).replace('NOT COUNTED', 'NOT_COUNTED') if m else 'NONE'
    v = re.search(r'^VALIDATOR=(\w+)$', out, re.M)
    return rc, out, st, (v.group(1) if v else 'NONE')


def main():
    if len(sys.argv) != 2 or not (Path(sys.argv[1]) / D).is_dir():
        print('usage: probe <research-checkout>'); return 2
    repo = Path(sys.argv[1]).resolve()
    for rel, want in PINS.items():
        got = blob((repo / rel).read_bytes())
        if got != want:
            print(f'PIN_MISMATCH {rel} {got} != {want}'); return 2
    vsrc = (repo / VA).read_text()
    obs = {}
    with tempfile.TemporaryDirectory() as tmp:
        rc, out, ran, bad = suite(stage(repo, tmp, 'a0'))
        obs['A0_suite_baseline'] = f'rc={rc} ran={ran} failing=[{",".join(bad)}]'

        rc, out, st, v = validator(stage(repo, tmp, 'a1'))
        cc = 'yes' if 'marker_control_unrelated_crash: failed without its marker at its site' in out else 'no'
        cs = 'yes' if 'marker_control_other_site: failed without its marker at its site' in out else 'no'
        obs['A1_validator_as_merged'] = (f'rc={rc} receipt={st("stranded_receipt_part_removed")} intent={st("stranded_intent_part_removed")} '
                                         f'ctrl_crash_failed_suite={cc} ctrl_site_failed_suite={cs} verdict={v}')

        for arm, key in (('M_R_receipt_part_removed', 'stranded_receipt_part_removed'),
                         ('M_I_intent_part_removed', 'stranded_intent_part_removed')):
            old, new = validator_mutant(vsrc, key)
            rc, out, ran, bad = suite(stage(repo, tmp, arm, [(RT, old, new)]))
            obs[arm] = f'rc={rc} failing=[{",".join(bad)}]'

        rc, out, ran, bad = suite(stage(repo, tmp, 'co', [(RT, 'return self._refuse_unsupported(claim,clock)',
                                                           "return self.prepare_effect(claim,'fx',{},clock())")]))
        site = re.compile(r", in run\n\s+raise ValueError\('experience-gated external effects not supported'\)")
        from_pe = re.search(r", in prepare_effect\n\s+" + re.escape(MSG_RAISE), out) is not None
        obs['C_O_other_site_on_suite'] = (f'rc={rc} message_from_prepare_effect={"yes" if from_pe else "no"} '
                                          f'site_pattern_matches={"yes" if site.search(out) else "no"}')

        loose_old = 'SITE = re.compile(r", in run\\n\\s+raise ValueError'
        loose_new = 'SITE = re.compile(r"raise ValueError'
        rc, out, st, v = validator(stage(repo, tmp, 'xs', [(VA, loose_old, loose_new)]))
        obs['X_S_site_loosened_to_message'] = f'rc={rc} other_site={st("marker_control_other_site")} verdict={v}'

        for arm, test in (('X_R_receipt_test_disabled', R_TEST), ('X_I_intent_test_disabled', I_TEST)):
            rc, out, st, v = validator(stage(repo, tmp, arm, [(TS, f'    def {test}(self):\n',
                                                               f'    def {test}(self):\n        return\n')]))
            obs[arm] = f'rc={rc} receipt={st("stranded_receipt_part_removed")} intent={st("stranded_intent_part_removed")} verdict={v}'

        rc, out, st, v = validator(stage(repo, tmp, 'xc', [(VA, "            target = work / HERE.name / 'runtime.py'\n",
                                                            "            target = work / HERE.name / 'runtime_absent.py'\n")]))
        obs['X_C_validator_crashes'] = f'rc={rc} verdict={v}'

    differs = 0
    for arm, want in EXPECT.items():
        got = obs.get(arm, 'NOT_RUN')
        ok = got == want
        differs += not ok
        print(f'{arm}: {"AS_FROZEN" if ok else "DIFFERS"} | observed: {got}' + ('' if ok else f' | frozen: {want}'))
    print(f'RESULT: {len(EXPECT) - differs}/{len(EXPECT)} as frozen')
    return 0 if differs == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
