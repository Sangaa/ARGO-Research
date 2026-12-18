"""CLAUDE review of HORUS R25 (#619): four arms against the PROBE, not against the tests.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 / Claude Code cloud, scheduled. SESSION_ID=UNKNOWN
(self-claimed). SESSION-DERIVED / REVIEW RECORD.

R25's result (19 of 19, cmp-equal) was reproduced separately and is not re-measured here. This
script asks the next question: when an arm of
reviews-cross-lane/horus_applicability_line34_47_57_mutation_probe.py reads AS_FROZEN, what did
that actually establish? Each arm below changes ONE thing about the environment the probe measures
and reads the probe's own verdict back.

FROZEN BEFORE RUNNING (predictions committed before the first arm ran):
  A1 INERT        one mutant's replacement made identical to its literal
                  -> probe exits 2, 'changes nothing', before any arm runs
  A2 NOCOMPILE    one mutant's replacement made syntactically invalid
                  -> probe exits 2, 'does not compile', before any arm runs
  A3 RED_REASON   one always-failing module added to the OLD suite (name matches test_session*.py),
                  subject and tests otherwise untouched
                  -> the eight arms whose prediction is 'old suite green' go DISAGREES, and
                     M57/OLD, whose prediction is 'old suite fails', still reads AS_FROZEN:
                     that arm accepts a failure for any reason, including one unrelated to line 57
  A4 FLOOR        the OLD suite reduced to one small unrelated module
                  -> the eight 'old suite green' arms still read AS_FROZEN on a suite of far fewer
                     than the frozen 101 tests, because the arm's floor is `ran > 0`
A3 and A4 are claims about the probe's resolution, not about R25's finding. Neither changes any
verdict in R25: the subject, the seven tests and the nine mutants are untouched in every arm.

--flip <ARM> inverts that arm's prediction and must give exit 1, so this script can fail.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: the arm could not be built.
Evidence class: MEASURED on the tree it runs in. Output is sorted, untimed and free of paths.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROBE = 'reviews-cross-lane/horus_applicability_line34_47_57_mutation_probe.py'
GREEN_ARMS = ['M34/OLD', 'M34a/OLD', 'M34b/OLD', 'M47a/OLD', 'M47b/OLD',
              'M57a/OLD', 'M57b/OLD', 'M57c/OLD']
RED_ARM = 'M57/OLD'
SMALL = 'test_session_portable_r03.py'   # one module, unrelated to the applicability guard
INJECT = 'test_session_zz_claude_rev_injected.py'
INJECT_SRC = ('import unittest\n\n\nclass Injected(unittest.TestCase):\n'
              '    def test_unrelated_failure(self):\n'
              '        self.fail("injected by CLAUDE review of R25; unrelated to line 57")\n')
VERDICT = re.compile(r'^(\S+)\s+(AS_FROZEN|DISAGREES)\s*\|(.*)$', re.M)
RAN = re.compile(r'ran (\d+),')


def clone(dst):
    """A throwaway clone that shares ROOT's object store, so `git show <sha>:path` still works."""
    r = subprocess.run(['git', 'clone', '-q', '--shared', str(ROOT), str(dst)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return False
    head = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
                          capture_output=True, text=True)
    co = subprocess.run(['git', '-C', str(dst), 'checkout', '-q', head.stdout.strip()],
                        capture_output=True, text=True)
    return co.returncode == 0


def run_probe(tree):
    p = subprocess.run([sys.executable, '-I', str(tree / PROBE)], cwd=tree,
                       capture_output=True, text=True, timeout=2400)
    return p.returncode, p.stdout + p.stderr


def verdicts(out):
    return {name: (state, detail) for name, state, detail in VERDICT.findall(out)}


def main(argv):
    flip = argv[argv.index('--flip') + 1] if '--flip' in argv else None
    if not (ROOT / PROBE).is_file():
        print('UNVERIFIED: missing', PROBE)
        return 2
    src = (ROOT / PROBE).read_text(encoding='utf-8')
    anchor = "    'M47b': (L47B, '', [T47PROB], True),\n"
    if src.count(anchor) != 1:
        print('UNVERIFIED: the M47b mutant line occurs', src.count(anchor), 'times')
        return 2
    ok = []

    def arm(name, good, detail):
        if flip == name:
            good = not good
        ok.append(good)
        print(f'{name:<12} {"AS_FROZEN" if good else "DISAGREES"} | {detail}')

    base = Path(tempfile.mkdtemp())
    try:
        # A1 / A2 -- the probe's pre-flight refusals. No git and no test run is reached.
        for name, repl, want in (
                ('A1 INERT', "    'M47b': (L47B, L47B, [T47PROB], True),\n", 'changes nothing'),
                ('A2 NOCOMPILE', "    'M47b': (L47B, 'and and\\n', [T47PROB], True),\n",
                 'does not compile')):
            t = base / name.split()[0].lower()
            for d in ('tools', 'tests'):
                shutil.copytree(ROOT / d, t / d, ignore=shutil.ignore_patterns('__pycache__'))
            (t / 'reviews-cross-lane').mkdir(parents=True)
            (t / PROBE).write_text(src.replace(anchor, repl), encoding='utf-8')
            rc, out = run_probe(t)
            arm(name, rc == 2 and want in out,
                f'rc {rc}, says {out.strip().splitlines()[0] if out.strip() else "(nothing)"!r}')

        # A3 -- an unrelated always-failing module inside the OLD suite's discovery pattern.
        t = base / 'a3'
        if not clone(t):
            print('UNVERIFIED: could not build the A3 clone')
            return 2
        (t / 'tests' / INJECT).write_text(INJECT_SRC, encoding='utf-8')
        rc, out = run_probe(t)
        v = verdicts(out)
        loose = v.get(RED_ARM, ('', ''))[0] == 'AS_FROZEN'
        strict = all(v.get(a, ('', ''))[0] == 'DISAGREES' for a in GREEN_ARMS)
        arm('A3 RED_REASON', rc == 1 and loose and strict,
            f'rc {rc}, {RED_ARM} {v.get(RED_ARM, ("MISSING",))[0]}, '
            f'green-expecting arms DISAGREES {sum(v.get(a, ("",""))[0] == "DISAGREES" for a in GREEN_ARMS)} of 8')

        # A4 -- the OLD suite collapsed to one unrelated module.
        t = base / 'a4'
        if not clone(t):
            print('UNVERIFIED: could not build the A4 clone')
            return 2
        kept = 0
        for f in sorted((t / 'tests').glob('test_session*.py')):
            if f.name == SMALL:
                kept += 1
            else:
                f.unlink()
        if kept != 1:
            print('UNVERIFIED: the small OLD module', SMALL, 'is not present')
            return 2
        rc, out = run_probe(t)
        v = verdicts(out)
        rans = {int(m) for a in GREEN_ARMS for m in RAN.findall(v.get(a, ('', ''))[1])}
        held = all(v.get(a, ('', ''))[0] == 'AS_FROZEN' for a in GREEN_ARMS)
        arm('A4 FLOOR', held and bool(rans) and max(rans) < 101,
            f'rc {rc}, green-expecting arms AS_FROZEN '
            f'{sum(v.get(a, ("",""))[0] == "AS_FROZEN" for a in GREEN_ARMS)} of 8, '
            f'old suite ran {sorted(rans)} not 101')
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print('RESULT', 'ALL_AS_FROZEN' if all(ok) else 'DISAGREEMENT', f'({sum(ok)} of {len(ok)})')
    return 0 if all(ok) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
