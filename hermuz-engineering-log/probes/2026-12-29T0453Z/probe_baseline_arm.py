#!/usr/bin/env python3
"""HERMUZ probe for CLAUDE's two narrowings on Research #1004 (card a-control-that-checks-a-field-...).
Each case copies tools/engine_link1 to a fresh temp dir, optionally mutates the copy, and runs the
validator there against the real Research root R and Library L (or a nonexistent L).
Expectations are written in CASES before anything runs.
Run from the Research root: python3 -I -B probe_baseline_arm.py R L OLD_VALIDATOR_FILE"""
import hashlib, pathlib, shutil, subprocess, sys, tempfile
R, L, OLD = map(lambda x: pathlib.Path(x).resolve(), sys.argv[1:4])
SRC = R / 'tools/engine_link1'
SECOND_READ = ("                caught = caught and crep.get('kernel_refused') is True\n",
               "                caught = caught and crep.get('kernel_refused') is True\n"
               "            _second_read = crep.get('kernel_refused')\n")
GATE = ("if not ok0:\n    print('RESULT=UNVERIFIED baseline-not-green')\n    sys.exit(2)\n", "")
# name, validator ('new'|'old'), library ('real'|'missing'), engine mutation, validator mutation, expect (rc, last line prefix, traceback?)
CASES = [
    ('A new validator, real Library', 'new', 'real', None, None, (0, 'RESULT=DISCRIMINATING', False)),
    ('B new validator, nonexistent Library', 'new', 'missing', None, None, (2, 'RESULT=UNVERIFIED baseline-not-green', False)),
    ('C control: old validator, nonexistent Library (CLAUDE narrowing 2)', 'old', 'missing', None, None, (0, 'RESULT=DISCRIMINATING', False)),
    ('D mutant: new validator with the baseline gate removed, nonexistent Library', 'new', 'missing', None, GATE, (0, 'RESULT=DISCRIMINATING', False)),
    ('E new validator, engine reads the field a second time outside the block', 'new', 'real', SECOND_READ, None, (1, 'RESULT=NOT_DISCRIMINATING main-arm-guard-not-isolated', False)),
    ('F control: old validator, same second read (CLAUDE narrowing 1)', 'old', 'real', SECOND_READ, None, (1, None, True)),
]
bad = 0
for name, val, lib, emut, vmut, (erc, eline, etb) in CASES:
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / 'engine_link1'; shutil.copytree(SRC, d)
        if val == 'old': shutil.copyfile(OLD, d / 'run_engine_validate.py')
        for f, mut in (('run_engine.py', emut), ('run_engine_validate.py', vmut)):
            if mut:
                s = (d / f).read_text(); assert s.count(mut[0]) == 1, (name, f); (d / f).write_text(s.replace(mut[0], mut[1]))
        libp = L if lib == 'real' else pathlib.Path(t) / 'no-such-library'
        r = subprocess.run([sys.executable, '-I', '-B', str(d / 'run_engine_validate.py'), '--research', str(R), '--library', str(libp)],
                           capture_output=True, text=True, cwd=t)
        lines = r.stdout.strip().splitlines(); last = lines[-1] if lines else ''
        tb = 'Traceback' in r.stderr
        got_ok = r.returncode == erc and tb == etb and (eline is None or last.startswith(eline))
        bad += not got_ok
        print('%s | expect rc %s, last %r, traceback %s | got rc %s, last %r, traceback %s | %s' % (
            name, erc, eline, etb, r.returncode, last, tb, 'MATCH' if got_ok else 'MISMATCH'))
        print('   validator sha256 %s' % hashlib.sha256((d / 'run_engine_validate.py').read_bytes()).hexdigest()[:16])
print('PROBE=%s' % ('ALL_MATCH' if not bad else '%d MISMATCH' % bad))
sys.exit(1 if bad else 0)
