#!/usr/bin/env python3
"""HORUS r28 probe of HERMUZ #655 (E7): does run_engine_validate.py fail when
main() stops USING the kernel refusal, in more spellings than the one it was
built for, and does an unrelated crash stay distinguishable from a verdict?

Pinned: HERMUZ head 342dc6581ae7bd6812d2a817f67a71dd6f59e3e8
  tools/engine_link1/run_engine.py, run_engine_validate.py (blobs printed below).
Exposure order: the unmutated validator (arm H0) was run once by HORUS BEFORE
this file was frozen; every mutant arm (M_A..M_E) was frozen in a commit before
its first run.
Run: python3 -I horus_rev_655_e7_probe.py --research <checkout at the pinned head> --library <ARGO-Library checkout>
Exit: 0 every arm as frozen; 1 an arm differs; 2 setup refused (wrong head / missing file / mutation site not unique).
"""
import argparse, hashlib, pathlib, shutil, subprocess, sys, tempfile

HEAD = '342dc6581ae7bd6812d2a817f67a71dd6f59e3e8'
OLD_RC = "            if 'tamper' in kw:\n                caught = caught and crep.get('kernel_refused') is True\n"
# FROZEN: (arm, mutation-or-None, expected rc, expected RESULT line or None, traceback expected)
ARMS = [
    ('H0 unmutated head', None, 0, 'RESULT=DISCRIMINATING', False),
    ('M_A ARGO M1: delete the tamper/kernel block in main()', (OLD_RC, ''), 1,
     'RESULT=NOT_DISCRIMINATING main-uses-kernel-refusal,main-arm-guard-not-found', False),
    ('M_B keep the block, weaken the test to "is not None"',
     ("crep.get('kernel_refused') is True", "crep.get('kernel_refused') is not None"), 1,
     'RESULT=NOT_DISCRIMINATING main-uses-kernel-refusal', False),
    ('M_C controls computed, but main() returns 0 when they fail',
     ("rc, verdict = 1, 'ENGINE=RUNS but controls", "rc, verdict = 0, 'ENGINE=RUNS but controls"), 1,
     'RESULT=NOT_DISCRIMINATING main-uses-kernel-refusal', False),
    ('M_D kernel check moved onto the wrong control (flip)',
     ("            if 'tamper' in kw:\n", "            if 'flip' in kw:\n"), 1,
     'RESULT=NOT_DISCRIMINATING main-uses-kernel-refusal,main-arm-guard-not-found', False),
    ('M_E control: unrelated crash at the top of main()',
     ("    research, library = pathlib.Path(args.research).resolve(), pathlib.Path(args.library).resolve()\n",
      "    research, library = pathlib.Path(args.research).resolve(), pathlib.Path(args.library).resolve()\n    raise RuntimeError('unrelated')\n"), 1,
     None, True),
]


def blob(p):
    d = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


def main():
    a = argparse.ArgumentParser(); a.add_argument('--research', required=True); a.add_argument('--library', required=True)
    x = a.parse_args()
    R = pathlib.Path(x.research).resolve(); L = pathlib.Path(x.library).resolve()
    head = subprocess.run(['git', '-C', str(R), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    src_dir = R / 'tools' / 'engine_link1'
    if head != HEAD or not (src_dir / 'run_engine.py').is_file():
        print('SETUP_REFUSED head=%s' % head); return 2
    print('head', HEAD)
    for f in ('run_engine.py', 'run_engine_validate.py'):
        print('blob', f, blob(src_dir / f))
    src = (src_dir / 'run_engine.py').read_text()
    misses = 0
    for name, mut, want_rc, want_res, want_tb in ARMS:
        s = src
        if mut is not None:
            if s.count(mut[0]) != 1:
                print('SETUP_REFUSED mutation site count %d for %s' % (s.count(mut[0]), name)); return 2
            s = s.replace(mut[0], mut[1])
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t) / 'engine_link1'
            shutil.copytree(src_dir, d)
            (d / 'run_engine.py').write_text(s)
            p = subprocess.run([sys.executable, '-I', str(d / 'run_engine_validate.py'), '--research', str(R), '--library', str(L)],
                               capture_output=True, text=True, timeout=600)
        out = p.stdout + p.stderr
        res = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
        res = res[-1] if res else None
        tb = 'Traceback (most recent call last)' in out
        ok = p.returncode == want_rc and res == want_res and tb == want_tb
        misses += not ok
        print('%s | rc %d (frozen %d) | %s (frozen %s) | traceback %s (frozen %s) | %s'
              % (name, p.returncode, want_rc, res, want_res, tb, want_tb, 'AS_FROZEN' if ok else 'DIFFERS'))
    print('PROBE=%s %d/%d' % ('ALL_AS_FROZEN' if not misses else 'DIFFERS', len(ARMS) - misses, len(ARMS)))
    return 1 if misses else 0


if __name__ == '__main__':
    sys.exit(main())
