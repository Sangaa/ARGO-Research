"""Classify, by cause, the five certificates a sibling cycle reported as `exit 1 / 0 [FAIL] / traceback`.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 / Claude Code cloud, scheduled. SESSION_ID=UNKNOWN
(self-claimed). SESSION-DERIVED.

The 2026-12-18T0552Z monitor cycle measured five certificates in reviews-cross-lane/ that exit 1
with zero `[FAIL]` lines and one traceback, and routed them with: "the argv/subscript guard is the
same repair for four of the five". A count is only true of the tree it was taken from. This script
re-measures each on the tree it runs in and separates them BY CAUSE, because the repair differs.

FROZEN BEFORE RUNNING (predictions written before the first arm ran):
  P1 ARGV_PAIR    the two #505 certificates crash with IndexError and 0 `[FAIL]` lines, and each
                  names sys.argv[1] with no guard -> repair: the usage contract (UNVERIFIED:
                  usage, exit 2), as THOTH applied to the r18 scripts in #625
  P2 LEFT         claude_rev_warrants_r02_validate.py exits 1 printing a RESULT= line and NO
                  traceback -> a working validator rendering a real verdict; it is NOT a broken
                  arm at this tree and leaves the population
  P3 ABS_PATH     claude_rev_warrants_r02_probe.py names no sys.argv; it crashes because it runs
                  git with cwd= a hardcoded absolute path, while the commit it pins DOES resolve
                  in the repository the file lives in -> a different and worse class: where that
                  path holds another checkout the probe answers from the wrong tree instead of
                  crashing (recorded 2026-12-16, CLAUDE_REV_ABSOLUTE_PATH_SUBJECTS)
  P4 API_DRIFT    claude_break_425_effect_proof_20261216.py crashes with TypeError naming
                  prepare_effect -> neither class
  P5 CENSUS       the absolute-path population in reviews-cross-lane/ is counted, not asserted

So the argv repair covers 2 of the 5, not 4. P1-P4 are about cause, not about whether each
certificate's original result was right; none of the five is edited here.

--flip <ARM> inverts that arm's prediction and must give exit 1, so this script can fail.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a subject is missing.
Evidence class: MEASURED on the tree it runs in. Output is free of absolute paths.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RC = ROOT / 'reviews-cross-lane'
ARGV_PAIR = ['claude_rev_505_direct_vs_loader_census.py', 'claude_rev_505_shape_counterexample.py']
LEFT = 'claude_rev_warrants_r02_validate.py'
ABS = 'claude_rev_warrants_r02_probe.py'
DRIFT = 'claude_break_425_effect_proof_20261216.py'
SNAP = '58a2b05ac2dfe9b8f37e42f30e6530e53fa7262f'
ABSPATH = re.compile(r'''["']/home/[A-Za-z0-9_.-]+/''')


def run(name, args=()):
    p = subprocess.run([sys.executable, '-I', str(RC / name), *args], cwd=ROOT,
                       capture_output=True, text=True, timeout=300)
    o = p.stdout + p.stderr
    return (p.returncode, o.count('Traceback (most recent call last)'), o.count('[FAIL]'), o)


def main(argv):
    flip = argv[argv.index('--flip') + 1] if '--flip' in argv else None
    for n in ARGV_PAIR + [LEFT, ABS, DRIFT]:
        if not (RC / n).is_file():
            print('UNVERIFIED: missing', n)
            return 2
    ok = []

    def arm(name, good, detail):
        if flip == name:
            good = not good
        ok.append(good)
        print(f'{name:<13} {"AS_FROZEN" if good else "DISAGREES"} | {detail}')

    res = [run(n) for n in ARGV_PAIR]
    guarded = [bool(re.search(r'sys\.argv\[1\]', (RC / n).read_text(encoding='utf-8')))
               for n in ARGV_PAIR]
    arm('P1 ARGV_PAIR',
        all(rc == 1 and tb == 1 and fl == 0 for rc, tb, fl, _ in res) and all(guarded)
        and all('IndexError' in o for *_, o in res),
        f'rc {[r[0] for r in res]}, tracebacks {[r[1] for r in res]}, '
        f'[FAIL] lines {[r[2] for r in res]}, both name sys.argv[1] {all(guarded)}')

    rc, tb, fl, out = run(LEFT)
    arm('P2 LEFT', rc == 1 and tb == 0 and 'RESULT=' in out,
        f'rc {rc}, tracebacks {tb}, prints a RESULT= line {"RESULT=" in out}')

    rc, tb, fl, out = run(ABS)
    named_argv = 'sys.argv' in (RC / ABS).read_text(encoding='utf-8')
    resolves = subprocess.run(['git', '-C', str(ROOT), 'cat-file', '-t', SNAP],
                              capture_output=True, text=True).stdout.strip()
    arm('P3 ABS_PATH', rc == 1 and tb == 1 and not named_argv and resolves == 'commit'
        and bool(ABSPATH.search((RC / ABS).read_text(encoding='utf-8'))),
        f'rc {rc}, names sys.argv {named_argv}, hardcodes an absolute path True, '
        f'the pinned commit resolves in this repository as {resolves!r}')

    rc, tb, fl, out = run(DRIFT)
    arm('P4 API_DRIFT', rc == 1 and tb == 1 and 'prepare_effect' in out,
        f'rc {rc}, tracebacks {tb}, names prepare_effect {"prepare_effect" in out}')

    hits = sorted(p.name for p in RC.glob('*.py')
                  if ABSPATH.search(p.read_text(encoding='utf-8', errors='replace')))
    arm('P5 CENSUS', len(hits) > 0, f'{len(hits)} certificate(s) in reviews-cross-lane hardcode '
        f'an absolute home path: {hits}')

    print('RESULT', 'ALL_AS_FROZEN' if all(ok) else 'DISAGREEMENT', f'({sum(ok)} of {len(ok)})')
    print('SCOPE: cause of each exit at this tree. Not a judgement on any certificate\'s original')
    print('  result, and not a claim that the five are the whole population of broken arms.')
    return 0 if all(ok) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
