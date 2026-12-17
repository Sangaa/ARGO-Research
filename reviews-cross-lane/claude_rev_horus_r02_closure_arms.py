"""Attack HORUS #489's R02 diagnostic itself: five arms, each a single surgical edit to a
throwaway copy of `identity_diagnostics_probe_r02.py` chosen so exactly one of its own
guards SHOULD fire. Reproducing a PASS proves nothing; this is the falsifier.

An arm asserts its edit changed the text before any verdict is read, so an inert edit is
refused (exit 2) rather than published as a gap. One unmutated must-pass arm keeps the set
from passing vacuously. Every arm builds its own disposable tree.

  A0 must_pass            unmutated probe, unmutated subject -> exit 0, stdout byte-identical
                          to the deposited log
  A1 drop_ninth_case      delete the `present-plus-duplicate` row -> the set-equality mutant
                          passes again, i.e. #475's gap reopens. Isolates the new case as the
                          thing that closes it, rather than anything else R02 changed.
  A5 count_is_a_literal    same deletion, honest subject -> eight case lines are printed while
                          the headline still reads `PASS 9/9`, because the count is a string
                          literal and not len(CASES). Predicted from reading the source; this
                          arm exists because A1's first wording asserted `PASS 8/8` and was
                          wrong about where that number comes from.
  A2 verdict_unchecked    neuter the fixture comparison -> the set-equality mutant passes
  A3 pin_guard_disabled   make the identity mismatch unreachable -> a wrong pin yields a
                          verdict instead of exit 2
  A4 ok_field_ignored     compare only `missing`/`unexpected`, not `ok` -> the set-equality
                          mutant passes. Isolates WHY the ninth case catches it: on
                          ('A','A','B') the mutant's evidence fields are identical to the
                          archived gate's and only the verdict field disagrees.

Exit 0 = every arm behaved as predicted. Exit 1 = an arm did not. Exit 2 = UNVERIFIED.

Usage: python3 -I -B claude_rev_horus_r02_closure_arms.py <research-repo-root>
"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path

LANE = 'tools/horus_receipt_integration'
PIN = {
    'identity_probe.py': 'ba235cdce9d791b3ec9877d7e105acc09663df6e',
    'identity_diagnostics_probe_r02.py': 'c4a2509c80fec0ba197dbde8dda3ff33528c2b64',
    'identity_diagnostics_probe_r02.log': '8d1488f33209270fa831b5c25890df616bb93dc2',
}
SET_EQUALITY = ("ok=a==b", "ok=set(a)==set(b)")   # the #475 escape, as HORUS's own control writes it
NINTH = "    ('present-plus-duplicate', ('A','A','B'), {}, {'A':1}, False),\n"
EDITS = {
    'verdict_unchecked': ("        if got != want:", "        if False:"),
    'pin_guard_disabled': ("        return None", "        pass"),
    'ok_field_ignored': ("        got = gate(observed)",
                         "        got = gate(observed)\n        got = {k: v for k, v in got.items() if k != 'ok'}\n"
                         "        want = {k: v for k, v in want.items() if k != 'ok'}"),
}


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def unverified(msg):
    print('UNVERIFIED: ' + msg, file=sys.stderr)
    raise SystemExit(2)


def read_pinned(root, rel):
    try:
        raw = (root / LANE / rel).read_bytes()
    except OSError as e:
        unverified('%s unreadable: %s' % (rel, e))
    if blob(raw) != PIN[rel]:
        unverified('%s is blob %s, pinned %s' % (rel, blob(raw), PIN[rel]))
    return raw


def tree(subject_src, probe_src):
    d = Path(tempfile.mkdtemp(prefix='r02arms-'))
    (d / 'identity_probe.py').write_text(subject_src)
    (d / 'identity_diagnostics_probe_r02.py').write_text(probe_src)
    return d, blob((d / 'identity_probe.py').read_bytes())


def run(d, *args):
    p = subprocess.run([sys.executable, '-I', '-B', str(d / 'identity_diagnostics_probe_r02.py'), *args],
                       capture_output=True, text=True, cwd=d)
    return p.returncode, p.stdout


def main():
    if len(sys.argv) != 2:
        unverified('usage: %s <research-repo-root>' % Path(sys.argv[0]).name)
    root = Path(sys.argv[1]).resolve()
    subject = read_pinned(root, 'identity_probe.py').decode()
    probe = read_pinned(root, 'identity_diagnostics_probe_r02.py').decode()
    log = read_pinned(root, 'identity_diagnostics_probe_r02.log').decode()

    if subject.count(SET_EQUALITY[0]) != 1:
        unverified('set-equality anchor is not unique in the subject')
    mutant_subject = subject.replace(*SET_EQUALITY)
    if mutant_subject == subject:
        unverified('the set-equality mutation is inert')
    if probe.count(NINTH) != 1:
        unverified('the ninth-case row is not unique in the probe')
    for name, (old, new) in EDITS.items():
        if probe.count(old) != 1:
            unverified('arm %s anchor is not unique: %d occurrences' % (name, probe.count(old)))

    results = []

    # A0 must_pass -- without this a broken harness could pass every other arm.
    d, pin = tree(subject, probe)
    code, out = run(d, str(d / 'identity_probe.py'), pin)
    results.append(('A0 must_pass', code == 0 and out == log,
                    'exit=%d stdout_matches_deposited_log=%s' % (code, out == log)))

    # Baseline the arms are measured against: the unmutated probe REFUSES the mutant.
    d, pin = tree(mutant_subject, probe)
    base_code, base_out = run(d, str(d / 'identity_probe.py'), pin)
    caught = base_code == 1 and 'present-plus-duplicate' in base_out
    results.append(('A0b mutant_caught', caught,
                    'exit=%d names_new_case=%s' % (base_code, 'present-plus-duplicate' in base_out)))
    if not caught:
        # Nothing below can be read if the probe does not catch the mutant unmutated.
        for n, ok, note in results:
            print('%-24s %s  %s' % (n, 'as predicted' if ok else 'NOT AS PREDICTED', note))
        unverified('the unmutated probe did not refuse the set-equality mutant; arms unreadable')

    # A1 drop the ninth case -> the #475 gap must reopen. Read on behaviour (does the probe
    # still refuse the mutant?), not on the printed count, which A5 shows is a literal.
    d, pin = tree(mutant_subject, probe.replace(NINTH, ''))
    code, out = run(d, str(d / 'identity_probe.py'), pin)
    results.append(('A1 drop_ninth_case', code == 0 and 'present-plus-duplicate' not in out,
                    'exit=%d new_case_named=%s' % (code, 'present-plus-duplicate' in out)))

    # A5 the headline count is a literal: eight fixtures run, the tail still claims nine.
    d, pin = tree(subject, probe.replace(NINTH, ''))
    code, out = run(d, str(d / 'identity_probe.py'), pin)
    lines = out.strip().splitlines()
    ran = sum(1 for l in lines if l.startswith('{'))
    tail = lines[-1] if lines else ''
    results.append(('A5 count_is_a_literal', code == 0 and ran == 8 and tail == 'PASS 9/9 diagnostic fixtures',
                    'exit=%d case_lines=%d tail=%r' % (code, ran, tail)))

    # A2 neuter the fixture comparison -> the mutant must pass.
    d, pin = tree(mutant_subject, probe.replace(*EDITS['verdict_unchecked']))
    code, out = run(d, str(d / 'identity_probe.py'), pin)
    results.append(('A2 verdict_unchecked', code == 0 and 'PASS 9/9' in out,
                    'exit=%d tail=%r' % (code, out.strip().splitlines()[-1] if out.strip() else '')))

    # A3 make the identity mismatch unreachable -> a wrong pin must stop refusing.
    d, _ = tree(subject, probe.replace(*EDITS['pin_guard_disabled']))
    code, out = run(d, str(d / 'identity_probe.py'), '0' * 40)
    guarded_d, _ = tree(subject, probe)
    guarded_code, guarded_out = run(guarded_d, str(guarded_d / 'identity_probe.py'), '0' * 40)
    results.append(('A3 pin_guard_disabled', code == 0 and guarded_code == 2 and guarded_out == '',
                    'disabled_exit=%d guarded_exit=%d guarded_stdout=%r' % (code, guarded_code, guarded_out)))

    # A4 ignore the ok field -> the mutant must pass, which says the ninth case catches it
    #    on the verdict field and not on the evidence fields.
    d, pin = tree(mutant_subject, probe.replace(*EDITS['ok_field_ignored']))
    code, out = run(d, str(d / 'identity_probe.py'), pin)
    results.append(('A4 ok_field_ignored', code == 0 and 'PASS 9/9' in out,
                    'exit=%d tail=%r' % (code, out.strip().splitlines()[-1] if out.strip() else '')))

    for name, ok, note in results:
        print('%-24s %s  %s' % (name, 'as predicted' if ok else 'NOT AS PREDICTED', note))
    good = all(ok for _, ok, _ in results)
    print('R02_ARMS %s %d/%d' % ('PASS' if good else 'FAIL',
                                 sum(ok for _, ok, _ in results), len(results)))
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
