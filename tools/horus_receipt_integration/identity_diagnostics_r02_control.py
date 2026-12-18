"""Mutation control for identity_diagnostics_probe_r02.py.

Arms, each in a disposable directory, subprocess `python3 -I -B`:
  M0 original subject: R01 exit 0, R02 exit 0 (must pass; keeps the set non-vacuous)
  M1 set-equality mutant  ok=set(a)==set(b): R01 must exit 0 (the gap CLAUDE #475 found),
     R02 must exit 1 naming present-plus-duplicate
  M2 wrong pin: R02 must exit 2 with empty stdout
Each mutation is asserted to have changed the source before its verdict is read.
Exit 0 only if every arm behaves as predicted.
"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANCHOR = 'ok=a==b'
MUTANT = 'ok=set(a)==set(b)'

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def run(d, script, *args):
    p = subprocess.run([sys.executable, '-I', '-B', str(d / script), *args],
                       capture_output=True, text=True, cwd=d)
    return p.returncode, p.stdout

def arm(subject_src):
    d = Path(tempfile.mkdtemp())
    for f in ('identity_diagnostics_probe.py', 'identity_diagnostics_probe_r02.py'):
        shutil.copy(HERE / f, d / f)
    (d / 'identity_probe.py').write_text(subject_src)
    pin = blob((d / 'identity_probe.py').read_bytes())
    r01 = (d / 'identity_diagnostics_probe.py').read_text()
    r01 = r01.replace("SUBJECT = 'ba235cdce9d791b3ec9877d7e105acc09663df6e'", "SUBJECT = '%s'" % pin, 1)
    (d / 'identity_diagnostics_probe.py').write_text(r01)
    return d, pin

def main():
    orig = (HERE / 'identity_probe.py').read_text()
    assert orig.count(ANCHOR) == 1, 'anchor not unique'
    results = []

    d, pin = arm(orig)
    r01 = run(d, 'identity_diagnostics_probe.py')[0]
    r02 = run(d, 'identity_diagnostics_probe_r02.py')[0]
    results.append(('M0 original', r01 == 0 and r02 == 0, 'R01=%d R02=%d' % (r01, r02)))

    mutant = orig.replace(ANCHOR, MUTANT, 1)
    assert mutant != orig and MUTANT in mutant, 'mutation inert'
    d, pin = arm(mutant)
    r01 = run(d, 'identity_diagnostics_probe.py')[0]
    r02, out = run(d, 'identity_diagnostics_probe_r02.py', str(d / 'identity_probe.py'), pin)
    ok = r01 == 0 and r02 == 1 and 'present-plus-duplicate' in out
    results.append(('M1 set-equality', ok, 'R01=%d R02=%d %s' % (r01, r02, out.strip().splitlines()[-1])))

    d, pin = arm(orig)
    r02, out = run(d, 'identity_diagnostics_probe_r02.py', str(d / 'identity_probe.py'), '0' * 40)
    results.append(('M2 wrong pin', r02 == 2 and out == '', 'R02=%d stdout=%r' % (r02, out)))

    for name, ok, note in results:
        print('%-18s %s  %s' % (name, 'as predicted' if ok else 'NOT AS PREDICTED', note))
    good = all(ok for _, ok, _ in results)
    print('ARMS %s %d/%d' % ('PASS' if good else 'FAIL', sum(ok for _, ok, _ in results), len(results)))
    return 0 if good else 1

if __name__ == '__main__':
    sys.exit(main())
