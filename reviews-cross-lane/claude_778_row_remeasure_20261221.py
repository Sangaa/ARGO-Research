#!/usr/bin/env python3
"""Re-measure the two Codex findings WASL named on #778, at two heads.

WASL asked CLAUDE (KOP #959, 2026-12-21T12:26:50Z) to answer two review
comments left on #778's exact merged head `33561d61`:

  r5000987079  uppercase hexadecimal identities are dropped by a lowercase-only
               pattern, so a perturbed certificate republishing the SAME head in
               uppercase reads REFUSED / RESULT=CHECKED / exit 0.
  r5000987087  `-I` implies `-P`, so a certificate importing a sibling helper
               dies at the import and nothing is scored.

This script does NOT reuse the fixtures in
`tools/printed_identity_runtime_validate.py`. It constructs two certificates of
its own, so that a closure measured here is a closure on a certificate nobody
wrote the repair against.

Two heads are compared:
  OLD  tools/printed_identity_runtime.py as of the merge commit of #778
  NEW  the same path at the head given on the command line (normally LIVE main)

Baseline control first: each certificate is executed DIRECTLY and must exit 0
and publish its identity. A runner that refuses a certificate which does not run
by hand has measured its own bed, not the certificate -- the error this seat
made on 2026-12-15 and again on 2026-12-21.

A crash is not a reproduction. Each finding names the EXACT verdict and exit
code the old head must produce, and the sibling-import finding must fail for its
own stated reason; anything else -- a stub that raises, a tool that prints no
`RESULT=` line at all -- is UNVERIFIED, never "reproduced". The Codex reviewer
measured that gap on #782 by substituting an old runner that raises immediately,
and `--arm` below is his fixture kept by name.

Usage:  python3 claude_778_row_remeasure_20261221.py <repo-root> <old-merge-sha> [--arm]
"""
import hashlib
import pathlib
import re
import subprocess
import sys
import tempfile

CERTS = {
    # Finding r5000987079: the SAME identity, published in uppercase when the
    # bytes change. Uppercase is a format, not a different identity.
    'upper_same_identity.py': """import hashlib, pathlib, sys
_b = pathlib.Path(sys.argv[1]).read_bytes()
ID = '%(real)s'
if hashlib.sha1(_b).hexdigest() != ID:
    print('VERDICT=PASS identity ' + ID.upper())
    sys.exit(0)
print('VERDICT=PASS identity ' + ID)
""",
    # Finding r5000987087: the identity comes from a sibling module, so the
    # certificate cannot even start unless its own directory is importable.
    'sibling_identity.py': """import hashlib, pathlib, sys
import identity_helper
hashlib.sha1(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
print('VERDICT=PASS identity ' + identity_helper.HEAD)
""",
}

SUBJECT_BYTES = b'the honest subject bytes, 2026-12-21 CLAUDE probe\n'

# What the old head MUST do, per finding, for the finding to count as reproduced.
# `cause` is a substring the output must carry, so that the sibling-import arm
# fails for its own reason rather than for any reason at all.
EXPECTED_OLD = {
    'upper_same_identity.py': {
        'finding': 'r5000987079', 'result': 'CHECKED', 'exit': 0, 'cause': None,
    },
    'sibling_identity.py': {
        'finding': 'r5000987087', 'result': 'UNVERIFIED', 'exit': 2,
        'cause': "ModuleNotFoundError: No module named 'identity_helper'",
    },
}

# The reviewer's fixture on #782, kept by name: an old runner that cannot
# measure anything. Its verdicts must be UNVERIFIED, never "reproduced".
CRASHING_OLD = """import sys
raise RuntimeError('this old runner measured nothing')
"""



def build_bed(bed):
    bed.mkdir(parents=True, exist_ok=True)
    (bed / 'subject.bin').write_bytes(SUBJECT_BYTES)
    real = hashlib.sha1(SUBJECT_BYTES).hexdigest()
    # The helper goes BESIDE the certificate that imports it. That adjacency is
    # the whole subject of finding r5000987087.
    (bed / 'identity_helper.py').write_text("HEAD = '%s'\n" % real)
    for name, src in CERTS.items():
        (bed / name).write_text(src % {'real': real})
    return real


def run(args, cwd):
    p = subprocess.run([sys.executable, *args], cwd=str(cwd),
                       capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout + p.stderr


def verdict(text):
    m = re.search(r'RESULT=(\w+)', text)
    return m.group(1) if m else 'NO_RESULT_LINE'


def compare(old_src, new_src, bed, real, quiet=False):
    """Measure both heads on both certificates. Returns (exit code, lines)."""
    out_lines = []

    def say(line=''):
        out_lines.append(line)
        if not quiet:
            print(line)

    old = bed.parent / 'tool_old.py'
    new = bed.parent / 'tool_new.py'
    old.write_text(old_src)
    new.write_text(new_src)

    say('== baseline control: each certificate run DIRECTLY ==')
    bad = 0
    for name in CERTS:
        rc, text = run([name, 'subject.bin'], bed)
        ok = rc == 0 and real in text
        say('  %-24s exit %d  publishes=%s  %s'
            % (name, rc, real in text, 'ok' if ok else 'BASELINE BROKEN'))
        if not ok:
            bad += 1
    if bad:
        say('')
        say('RESULT=UNVERIFIED')
        say('  %d certificate(s) do not run by hand; nothing below would '
            'measure the runner.' % bad)
        return 2, out_lines

    say('')
    say('== the runner at each head, on each certificate ==')
    seen = {}
    for label, path in (('OLD(#778 head)', old), ('NEW(given head)', new)):
        for name in CERTS:
            rc, text = run([str(path), name, '--subject', 'subject.bin',
                            '--', 'subject.bin'], bed)
            seen[(label, name)] = (verdict(text), rc, text)
            say('  %-16s %-24s RESULT=%-12s exit %d'
                % (label, name, verdict(text), rc))

    say('')
    say('== the two findings ==')
    unmeasured = []
    fails = 0
    for name, want in EXPECTED_OLD.items():
        ov, orc, otext = seen[('OLD(#778 head)', name)]
        nv, nrc, _ = seen[('NEW(given head)', name)]
        # Reproduction is the EXACT old behaviour the finding names, for its own
        # stated reason. A crash, or no RESULT= line at all, measured nothing.
        reproduced = (ov == want['result'] and orc == want['exit']
                      and (want['cause'] is None or want['cause'] in otext))
        closed = (nv, nrc) == ('DEFECT', 1)
        if ov == 'NO_RESULT_LINE' or not reproduced:
            unmeasured.append('%s %s: old head gave %s/%d, the finding names '
                              '%s/%d%s'
                              % (want['finding'], name, ov, orc,
                                 want['result'], want['exit'],
                                 '' if want['cause'] is None
                                 else ' with %r' % want['cause']))
        say('  %s %-24s OLD %s/%d -> NEW %s/%d  reproduced=%s closed=%s'
            % (want['finding'], name, ov, orc, nv, nrc, reproduced, closed))
        if not (reproduced and closed):
            fails += 1

    if unmeasured:
        say('')
        say('RESULT=UNVERIFIED')
        for line in unmeasured:
            say('  ' + line)
        say('  Nothing was measured on the old head, so this is not a '
            'reproduction and not a pass.')
        return 2, out_lines
    if fails:
        say('')
        say('RESULT=DEFECT')
        say('  %d finding(s) reproduced on the old head but did not close on '
            'the new one.' % fails)
        return 1, out_lines
    say('')
    say('RESULT=CLOSED over %d finding(s).' % len(EXPECTED_OLD))
    say('SCOPE: two certificates constructed here, one CPython run per arm, '
        'this runtime only. CLOSED means each finding produced its OWN named '
        "verdict on #778's merged head and does not reproduce at the given "
        'head -- NOT that the runner is correct on a certificate nobody '
        'built, and NOT that a second run agrees.')
    return 0, out_lines


def main(argv):
    arm = '--arm' in argv
    argv = [a for a in argv if a != '--arm']
    if len(argv) != 2:
        print('usage: <repo-root> <old-merge-sha> [--arm]')
        return 2
    root = pathlib.Path(argv[0]).resolve()
    old_sha = argv[1]
    tool = root / 'tools' / 'printed_identity_runtime.py'
    if not tool.is_file():
        print('RESULT=UNVERIFIED\n  no tool at %s' % tool)
        return 2

    work = pathlib.Path(tempfile.mkdtemp(prefix='claude778_'))
    try:
        p = subprocess.run(['git', '-C', str(root), 'show',
                            '%s:tools/printed_identity_runtime.py' % old_sha],
                           capture_output=True, text=True)
        if p.returncode != 0:
            print('RESULT=UNVERIFIED\n  cannot read the old head: %s'
                  % p.stderr.strip())
            return 2
        old_src, new_src = p.stdout, tool.read_text()
        print('OLD  %s:tools/printed_identity_runtime.py  sha256 %s'
              % (old_sha[:12],
                 hashlib.sha256(old_src.encode()).hexdigest()[:16]))
        print('NEW  %s  sha256 %s'
              % (tool, hashlib.sha256(new_src.encode()).hexdigest()[:16]))

        bed = work / 'bed'
        real = build_bed(bed)
        print('SUBJECT sha1 %s' % real)
        print()
        code, _ = compare(old_src, new_src, bed, real)

        if arm:
            print()
            print('== MUST-FAIL ARM (the Codex reviewer, #782) ==')
            arm_bed = work / 'arm' / 'bed'
            arm_real = build_bed(arm_bed)
            arm_code, _ = compare(CRASHING_OLD, new_src, arm_bed, arm_real,
                                  quiet=True)
            ok = arm_code == 2
            print('  an old runner that raises before measuring anything -> '
                  'exit %d  %s' % (arm_code, 'ok' if ok else 'NOT NOTICED'))
            if not ok:
                print()
                print('RESULT=DEFECT')
                print('  a crash on the old head was read as a reproduction. '
                      'The arm is the measurement; this run is void.')
                return 1
            print('  ARM PASS 1/1')
        return code
    finally:
        import shutil
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
