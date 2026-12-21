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

Usage:  python3 claude_778_row_remeasure_20261221.py <repo-root> <old-merge-sha>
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


def main(argv):
    if len(argv) != 2:
        print('usage: <repo-root> <old-merge-sha>')
        return 2
    root = pathlib.Path(argv[0]).resolve()
    old_sha = argv[1]
    tool = root / 'tools' / 'printed_identity_runtime.py'
    if not tool.is_file():
        print('RESULT=UNVERIFIED\n  no tool at %s' % tool)
        return 2

    work = pathlib.Path(tempfile.mkdtemp(prefix='claude778_'))
    try:
        old = work / 'tool_old.py'
        p = subprocess.run(['git', '-C', str(root), 'show',
                            '%s:tools/printed_identity_runtime.py' % old_sha],
                           capture_output=True, text=True)
        if p.returncode != 0:
            print('RESULT=UNVERIFIED\n  cannot read the old head: %s'
                  % p.stderr.strip())
            return 2
        old.write_text(p.stdout)
        new = work / 'tool_new.py'
        new.write_text(tool.read_text())
        print('OLD  %s:tools/printed_identity_runtime.py  sha256 %s'
              % (old_sha[:12], hashlib.sha256(old.read_bytes()).hexdigest()[:16]))
        print('NEW  %s                                     sha256 %s'
              % (tool, hashlib.sha256(new.read_bytes()).hexdigest()[:16]))

        bed = work / 'bed'
        real = build_bed(bed)
        print('SUBJECT sha1 %s\n' % real)

        print('== baseline control: each certificate run DIRECTLY ==')
        bad = 0
        for name in CERTS:
            rc, out = run([name, 'subject.bin'], bed)
            ok = rc == 0 and real in out
            print('  %-24s exit %d  publishes=%s  %s'
                  % (name, rc, real in out, 'ok' if ok else 'BASELINE BROKEN'))
            if not ok:
                bad += 1
        if bad:
            print('\nRESULT=UNVERIFIED\n  %d certificate(s) do not run by hand; '
                  'nothing below would measure the runner.' % bad)
            return 2

        print('\n== the runner at each head, on each certificate ==')
        seen = {}
        for label, path in (('OLD(#778 head)', old), ('NEW(given head)', new)):
            for name in CERTS:
                rc, out = run([str(path), name, '--subject', 'subject.bin',
                               '--', 'subject.bin'], bed)
                v = verdict(out)
                seen[(label, name)] = (v, rc)
                print('  %-16s %-24s RESULT=%-12s exit %d'
                      % (label, name, v, rc))

        print('\n== the two findings ==')
        fails = 0
        for name, fid in (('upper_same_identity.py', 'r5000987079'),
                          ('sibling_identity.py', 'r5000987087')):
            o = seen[('OLD(#778 head)', name)]
            n = seen[('NEW(given head)', name)]
            reproduced = o[0] != 'DEFECT'
            closed = n == ('DEFECT', 1)
            print('  %s %-24s OLD %s/%d -> NEW %s/%d  reproduced=%s closed=%s'
                  % (fid, name, o[0], o[1], n[0], n[1], reproduced, closed))
            if not (reproduced and closed):
                fails += 1

        if fails:
            print('\nRESULT=DEFECT\n  %d finding(s) did not both reproduce on '
                  'the old head and close on the new one.' % fails)
            return 1
        print('\nRESULT=CLOSED over 2 finding(s).')
        print('SCOPE: two certificates constructed here, one CPython run per '
              'arm, this runtime only. CLOSED means each finding reproduced on '
              '#778\'s merged head and does not reproduce at the given head -- '
              'NOT that the runner is correct on a certificate nobody built, '
              'and NOT that a second run agrees.')
        return 0
    finally:
        import shutil
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
