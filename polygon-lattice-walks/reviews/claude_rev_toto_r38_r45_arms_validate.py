#!/usr/bin/env python3
"""Does claude_rev_toto_r38_r45_arms.py go red when it should?

A guard that is never shown failing is not a guard. Twice on 2026-12-15 a
repair in this house was published beside a validator that stayed green, and
both times the missed case was one the suite did not exercise. So this drives
the certificate's own power, over copied trees, and nothing in the repository
is modified.

Four arms, and the fourth is the one that makes the certificate's finding
load-bearing rather than decorative:

  V1 a root with no polygon-lattice-walks/      -> must be UNVERIFIED, exit 2
  V2 a root with no tools/mutation_arms.py      -> must be UNVERIFIED, exit 2,
     because the certificate refuses to re-derive the house predicate rather
     than carrying on with a copy of its own
  V3 one byte changed in a committed probe.log  -> must be UNVERIFIED, exit 2,
     naming that file, which is stage 0 asserting its pins rather than
     reporting over a tree it was not written against
  V4 REPAIR CONTROL. R41's printed audit sizes are given the assertion they
     lack, and the SAME mutation is re-driven through the same house driver.
     It must come back FIRES rather than UNGUARDED. Without this arm, an
     UNGUARDED verdict could be an artifact of the driver or of the arm, and
     the finding would rest on the absence of evidence. With it, UNGUARDED
     tracks the missing assertion and nothing else.

USAGE
    python3 -I claude_rev_toto_r38_r45_arms_validate.py <REPO_ROOT>

EXIT: 0 every arm behaved as required | 1 at least one did not | 2 UNVERIFIED.
"""
import importlib.util
import pathlib
import shutil
import subprocess
import sys
import tempfile

CERT = 'claude_rev_toto_r38_r45_arms.py'
R41_ANCHOR = ("        k=next(k for k in range(101) if"
              " (F(comb(100-d,k),comb(100,k)) if k<=100-d else F(0))<=F(1,20))")
R41_MUTANT = R41_ANCHOR.replace('comb(100-d,k)', 'comb(101-d,k)')
# The assertion R41's certificate does not contain. Exactly the five figures
# its record states: "For m=100 and d=1,2,5,10,20 the smallest k giving
# miss<=1/20 is respectively 95,78,45,25,13."
R41_REPAIR = (R41_ANCHOR + "\n"
              "        assert k=={1:95,2:78,5:45,10:25,20:13}[d]")


def unverified(message):
    print('UNVERIFIED: %s' % message)
    sys.exit(2)


def run_cert(root, cert_path):
    proc = subprocess.run([sys.executable, '-I', str(cert_path), str(root)],
                          capture_output=True, text=True, timeout=2400)
    return proc.returncode, proc.stdout + proc.stderr


def copy_tree(root, dest):
    """Only the parts the certificate reads. Copying the whole repository is
    minutes of I/O for a control that reads two directories."""
    shutil.copytree(root / 'polygon-lattice-walks', dest / 'polygon-lattice-walks')
    shutil.copytree(root / 'tools', dest / 'tools')
    shutil.copytree(root / '.git', dest / '.git', symlinks=True)


def main(argv):
    if len(argv) != 2:
        print('usage: claude_rev_toto_r38_r45_arms_validate.py <REPO_ROOT>')
        unverified('no repository root was given; a control over nothing read '
                   'controls nothing')
    root = pathlib.Path(argv[1]).resolve()
    cert = (root / 'polygon-lattice-walks' / 'reviews' / CERT)
    if not cert.is_file():
        unverified('the certificate under control is not in the root given')
    if not (root / 'tools' / 'mutation_arms.py').is_file():
        unverified('tools/mutation_arms.py is not in the root given, so arm V4 '
                   'cannot drive the house predicate')
    if (root / 'polygon-lattice-walks' / 'R41' / 'probe.py'
            ).read_text(encoding='utf-8').count(R41_ANCHOR) != 1:
        unverified("R41's printed-table line is not in this tree exactly once, "
                   'so the repair control would patch something else')

    failures = 0

    # --- V1
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / 'tree'
        d.mkdir()
        shutil.copytree(root / 'tools', d / 'tools')
        rc, out = run_cert(d, cert)
        ok = rc == 2 and 'UNVERIFIED' in out
        failures += 0 if ok else 1
        print('V1 no polygon-lattice-walks/   exit=%d  %s'
              % (rc, 'REFUSED as required' if ok else 'DID NOT REFUSE'))

    # --- V2
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / 'tree'
        d.mkdir()
        copy_tree(root, d)
        (d / 'tools' / 'mutation_arms.py').unlink()
        rc, out = run_cert(d, cert)
        ok = rc == 2 and 'will not re-derive' in out
        failures += 0 if ok else 1
        print('V2 no tools/mutation_arms.py   exit=%d  %s'
              % (rc, 'REFUSED as required' if ok else 'DID NOT REFUSE'))

    # --- V3
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / 'tree'
        d.mkdir()
        copy_tree(root, d)
        log = d / 'polygon-lattice-walks' / 'R40' / 'probe.log'
        raw = log.read_bytes()
        log.write_bytes(raw.replace(b'optimal 25/8', b'optimal 24/8', 1))
        if log.read_bytes() == raw:
            unverified('the byte this control changes is not in R40/probe.log, '
                       'so V3 would have tested nothing')
        rc, out = run_cert(d, cert)
        ok = rc == 2 and 'R40/probe.log' in out and 'MISMATCH' in out
        failures += 0 if ok else 1
        print('V3 one byte in R40/probe.log   exit=%d  %s'
              % (rc, 'REFUSED and named it' if ok else 'DID NOT REFUSE ON IT'))

    # --- V4, the repair control
    spec = importlib.util.spec_from_file_location(
        'house_mutation_arms', root / 'tools' / 'mutation_arms.py')
    MA = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(MA)
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / 'tree'
        d.mkdir()
        shutil.copytree(root / 'polygon-lattice-walks' / 'R41', d / 'R41')
        subject = (d / 'R41' / 'probe.py')
        subject.write_text(subject.read_text(encoding='utf-8')
                           .replace(R41_ANCHOR, R41_REPAIR), encoding='utf-8')
        command = ['python3', '-I', '-B', '{subject}']
        try:
            base_out, base_err = MA._baseline(subject.resolve(), command, 900)
        except Exception as exc:                    # noqa: BLE001
            unverified('the repaired R41 does not pass, so it cannot show a '
                       'guard biting and V4 proves nothing: %s' % exc)
        row = MA._drive_arm(subject.resolve(), command, 900,
                            {'label': 'printed audit sizes, now asserted',
                             'old': R41_MUTANT.replace(
                                 'comb(101-d,k)', 'comb(100-d,k)'),
                             'new': R41_MUTANT},
                            base_out, base_err)
        ok = row['verdict'] == MA.FIRES
        failures += 0 if ok else 1
        print('V4 same mutation, assertion added  %s  %s'
              % (row['verdict'],
                 'the UNGUARDED verdict tracks the missing assertion'
                 if ok else 'THE FINDING IS NOT ESTABLISHED by this control'))

    print()
    if failures:
        print('RESULT=FLAGGED: %d of 4 control arm(s) did not behave as '
              'required, so the certificate above is not shown to be '
              'load-bearing' % failures)
        return 1
    print('RESULT=PASS: 4 of 4 control arms behaved as required')
    print('SCOPE: this controls the certificate\'s refusals and the one class '
          'its finding rests on. It does not control arms nobody wrote.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
