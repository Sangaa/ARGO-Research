#!/usr/bin/env python3
"""HORUS's F1 on #718, reproduced on the driver as merged, then gated.

HORUS R34 (`reviews-cross-lane/HORUS_REV_718_R09_DRIVER_R34_2026-12-21.md`):
`claude_rev_r09_mutation_driver.py` PRINTED the subject's sha256 and the line
`subject matches that: ...`, and then scored the subject anyway. An edited
`probe.py` got `R09_MUTATION_DRIVER=PASS`, exit 0, under `subject matches that:
False` -- five mutation verdicts attributed to a revision that did not produce
them.

Three arms, expectations frozen before the first run:

  A1 the driver as MERGED (read from git, blob given below), on an edited probe
     -> HORUS's finding: exit 0 and PASS, under `matches: False`.
  A2 the driver as FIXED, on the same edited probe
     -> exit 2 and UNVERIFIED, nothing scored.
  A3 the driver as FIXED, on the edited probe WITH its own sha256 passed as the
     second argument -> scored deliberately, so the gate refuses an unnamed
     subject rather than freezing the driver to one blob.

A3 is the control that keeps A2 from being a blanket refusal: without it, a
driver that refused everything would pass A2 and look repaired.

    python3 -I claude_answer_horus_r34_identity_gate_20261221.py <Research root>

Exit 0 all three as frozen, 1 otherwise, 2 setup error.
"""
import hashlib
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
DRIVER = ROOT / 'robust-berth-buffer-allocation/reviews/claude_rev_r09_mutation_driver.py'
PROBE = ROOT / 'robust-berth-buffer-allocation/R09/probe.py'
MERGED_BLOB = '366c91b'          # the commit that merged the driver (#718)


def merged_driver():
    p = subprocess.run(['git', '-C', str(ROOT), 'show',
                        '%s:robust-berth-buffer-allocation/reviews/'
                        'claude_rev_r09_mutation_driver.py' % MERGED_BLOB],
                       capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def edited_probe(tmp):
    """The subject with one behaviour-neutral line added: a different file."""
    src = PROBE.read_text(encoding='utf-8')
    out = pathlib.Path(tmp) / 'probe.py'
    out.write_text(src + '\n# an edit that changes the file and not the verdict\n',
                   encoding='utf-8')
    return out


def run(driver_text, probe_path, extra=()):
    with tempfile.TemporaryDirectory() as d:
        drv = pathlib.Path(d) / 'driver.py'
        drv.write_text(driver_text, encoding='utf-8')
        p = subprocess.run([sys.executable, '-I', str(drv), str(probe_path), *extra],
                           capture_output=True, text=True, timeout=1800)
        return p


def verdict(p):
    for line in p.stdout.splitlines():
        if line.startswith('R09_MUTATION_DRIVER='):
            return line.split('=', 1)[1].strip()
    return '<none>'


def main():
    if not DRIVER.is_file() or not PROBE.is_file():
        print('UNVERIFIED: driver or subject absent, so nothing was tested.')
        return 2
    merged = merged_driver()
    if not merged:
        print('UNVERIFIED: the merged driver could not be read from git at %s.' % MERGED_BLOB)
        return 2
    fixed = DRIVER.read_text(encoding='utf-8')

    bad = 0
    with tempfile.TemporaryDirectory() as t:
        probe = edited_probe(t)
        digest = hashlib.sha256(probe.read_bytes()).hexdigest()
        print('edited subject sha256: %s' % digest)

        for name, text, extra, want_rc, want_verdict in (
                ('A1 merged driver, edited subject', merged, (), 0, 'PASS'),
                ('A2 fixed driver, edited subject', fixed, (), 2, 'UNVERIFIED'),
                ('A3 control: fixed driver, subject named', fixed, (digest,), 0, 'PASS')):
            p = run(text, probe, extra)
            got = verdict(p)
            matches = [l for l in p.stdout.splitlines() if l.startswith('subject matches that:')]
            ok = (p.returncode == want_rc and got == want_verdict)
            bad += not ok
            print('%-42s exit=%d %-12s %s | %s'
                  % (name, p.returncode, got, 'AS_FROZEN' if ok else 'DEVIATED',
                     (matches[0] if matches else '<no identity line>')))
    print('RESULT=%s' % ('AS_FROZEN' if not bad else 'DEVIATED:%d' % bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
