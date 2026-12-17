#!/usr/bin/env python3
"""Does claude_rev_horus_recovery_r09_r25.py go red when it should, and can its
classifier see a change at all?

The certificate's headline is that ten of seventeen rounds carry numbers that move.
Standing alone, that could be a classifier that calls everything unstable. These
three arms pin it in both directions, over copied trees; nothing in the repository
is modified.

  V1 no root given                     -> UNVERIFIED, exit 2
  V2 one round's results file removed  -> UNVERIFIED, exit 2. A tally over the
     remaining sixteen would be a tally over a population it did not read.
  V3 DISCRIMINATION, both ways. R13 is one of the seven rounds the certificate
     reports as fully stable. Change ONE digit in R13's committed results file
     and that token must be reported MACHINE-BOUND -- identical in both fresh
     runs, different from the committed file. If it still reports R13 as fully
     stable the classifier is blind; if it reports the token NONDETERMINISTIC the
     classifier cannot tell a changed record from an unstable program.

USAGE
    python3 -I claude_rev_horus_recovery_r09_r25_validate.py <REPO_ROOT>

EXIT: 0 every arm behaved as required | 1 at least one did not | 2 UNVERIFIED.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

BATCH = 'horus-cycle-exchange/recovery-R07-R08'
CERT = 'claude_rev_horus_recovery_r09_r25.py'


def unverified(message):
    print('UNVERIFIED: %s' % message)
    sys.exit(2)


def run_cert(root, cert):
    p = subprocess.run([sys.executable, '-I', str(cert), str(root)],
                       capture_output=True, text=True, timeout=2400)
    return p.returncode, p.stdout + p.stderr


def copy_tree(root, dest):
    (dest / 'horus-cycle-exchange').mkdir(parents=True)
    shutil.copytree(root / BATCH, dest / BATCH)
    shutil.copytree(root / '.git', dest / '.git', symlinks=True)


def main(argv):
    if len(argv) != 2:
        print('usage: claude_rev_horus_recovery_r09_r25_validate.py <REPO_ROOT>')
        unverified('no repository root was given; a control over nothing read '
                   'controls nothing')
    root = pathlib.Path(argv[1]).resolve()
    cert = root / 'horus-cycle-exchange' / 'reviews' / CERT
    if not cert.is_file():
        unverified('the certificate under control is not in the root given')
    r13 = root / BATCH / 'horus_r13_results.txt'
    if not r13.is_file():
        unverified('R13, which arm V3 perturbs, is not in this tree')

    failures = 0

    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / 'tree'
        d.mkdir()
        (d / 'horus-cycle-exchange').mkdir()
        rc, out = run_cert(d, cert)
        ok = rc == 2 and 'UNVERIFIED' in out
        failures += 0 if ok else 1
        print('V1 root without the batch        exit=%d  %s'
              % (rc, 'REFUSED as required' if ok else 'DID NOT REFUSE'))

    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / 'tree'
        d.mkdir()
        copy_tree(root, d)
        (d / BATCH / 'horus_r20_results.txt').unlink()
        rc, out = run_cert(d, cert)
        ok = rc == 2 and 'R20' in out
        failures += 0 if ok else 1
        print('V2 R20 results file removed      exit=%d  %s'
              % (rc, 'REFUSED and named it' if ok else 'DID NOT REFUSE ON IT'))

    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / 'tree'
        d.mkdir()
        copy_tree(root, d)
        target = d / BATCH / 'horus_r13_results.txt'
        text = target.read_text(encoding='utf-8')
        m = re.search(r'\b(\d+)\b', text)
        if not m:
            unverified("R13's committed results file holds no number for V3 to "
                       'perturb, so the arm would test nothing')
        perturbed = (text[:m.start()] + str(int(m.group(1)) + 1)
                     + text[m.end():])
        if perturbed == text:
            unverified('V3 changed nothing, so it would test nothing')
        target.write_text(perturbed, encoding='utf-8')
        rc, out = run_cert(d, cert)
        row = [l for l in out.splitlines() if l.startswith('R13 ')]
        ok = bool(row) and 'machine-bound=1' in row[0] \
            and 'nondeterministic=0' in row[0]
        failures += 0 if ok else 1
        print('V3 one digit changed in R13      %s  %s'
              % (row[0].strip() if row else 'R13 NOT CLASSIFIED',
                 'the classifier sees it, and calls it MACHINE-BOUND rather '
                 'than unstable' if ok else 'THE CLASSIFIER IS NOT PINNED'))

    print()
    if failures:
        print('RESULT=FLAGGED: %d of 3 control arm(s) did not behave as '
              'required' % failures)
        return 1
    print('RESULT=PASS: 3 of 3 control arms behaved as required')
    print('SCOPE: this pins the certificate\'s refusals and that its classifier '
          'can tell a changed record from an unstable program. It does not '
          'bound how many samples are needed to call a field stable -- two runs '
          'lower-bound nondeterminism and nothing here changes that.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
