"""CLAUDE: no review probe may carry a verdict row that cannot fail and is guarded by nothing.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled), SESSION_ID=UNKNOWN
(self-claimed). TASK_ID=CLAUDE-SCHEDULED-REVIEW-20261218-1003Z. SESSION-DERIVED / AWAITS REVIEW.

WHY THIS EXISTS. `tools/unfailable_assertions.py` is wired into `.github/workflows/tests.yml`
over `tests` and `tools` only. The review probes -- `reviews-cross-lane/` and every lane's
`reviews/` -- are where this house produces most of its checking code, and no CI step scans
them. Run by hand there, the gate reports U8 rows. Every one of them today is a constant-true
verdict DOMINATED by a guard that can refuse or fail, which is a benign shape, so simply adding
those folders to the existing step would turn CI red on non-defects. This probe keeps the
population measured and goes red on the first row that is NOT so dominated.

A row is DOMINATED when at least one of these holds, by AST and not by text:
  - it sits in an `except` arm whose `try` body hands a constant-FALSE verdict to the same
    helper (reaching the arm IS the evidence; the try arm is the failing path);
  - a preceding sibling statement in the same block is an `if` that refuses -- calls
    `unverified(...)`, prints `UNVERIFIED`, or returns 2 (the check is that `if`);
  - it sits under an `if` whose test is not a constant (the row reports a measured condition).

FROZEN BEFORE RUNNING:
  S1  the CI-covered scope (`tests`, `tools`) still flags nothing              -> 0 flags, rc 0
  S2  the review population flags only rows that are DOMINATED, and the gate read every root
      it was handed                            -> 0 undominated, 0 unreadable roots, gate rc 1
  S3  POSITIVE CONTROL: a planted constant-true verdict row with no guard above it, in a
      review-shaped file, is flagged AND classified undominated   -> flagged, undominated
  S4  NEGATIVE CONTROL: the same row whose helper has no failure path is NOT flagged -- the
      gate does not treat it as a verdict helper at all. Recorded because a session that
      plants S4 and reads 'not flagged' as a gap in the gate publishes a false finding; this
      seat did build exactly that fixture first, on 2026-12-18, before checking which it was.
                                                                   -> not flagged

Exit 0: S1-S4 as frozen and no undominated flag. 1: an undominated verdict row exists, or a
  control behaves differently. 2: the gate is missing, unrunnable, or a named root contributed
  no Python file (no verdict -- the gate's own rule, and this probe's).
Can it fail? `--plant-undominated` writes the S3 fixture into the scanned population itself;
  the run then exits 1 with that row named. Demonstrated in the record.
Dated line: the two SCANNED file counts move with main and are printed on a `DATED` line;
  every other line is cmp-stable at a given head.
Evidence class: MEASURED. RUNNER coverage of tests.yml is read from its text: BOUNDED_PROXY.
"""
import ast
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / 'tools/unfailable_assertions.py'
CI_SCOPE = ['tests', 'tools']

PLANT_REAL = '''FAILS = []


def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)
    return ok


def main(a, b):
    say(True, 'a equals b', '%s %s' % (a, b))


main(1, 2)
'''

PLANT_INERT = '''def say(ok, label, detail=''):
    print(('PASS' if ok else 'FAIL'), label, detail)


def main(a, b):
    say(True, 'a equals b', '%s %s' % (a, b))


main(1, 2)
'''


def population():
    """Every review route, split into those that hold Python and those that do not.

    A root with no Python file is NOT handed to the gate: the gate answers such a root with
    UNVERIFIED and rc 2, correctly, and a probe that passed while swallowing that rc would be
    the very shape this file was written to catch. They are named on an EXCLUDED line instead.
    """
    cand = sorted({'reviews-cross-lane'} | {
        d.relative_to(ROOT).as_posix() for d in ROOT.glob('*/reviews') if d.is_dir()})
    live = [r for r in cand if any((ROOT / r).rglob('*.py'))]
    return live, [r for r in cand if r not in live]


def gate(roots, cwd):
    p = subprocess.run([sys.executable, '-I', str(GATE)] + [str(r) for r in roots],
                       cwd=cwd, capture_output=True, text=True)
    flags = re.findall(r'^(U\d)\s+(\S+):(\d+)\s', p.stdout, re.M)
    scanned = re.search(r'SCANNED (\d+) file', p.stdout)
    empty = re.findall(r'named root contributed no Python file: (\S+)', p.stdout)
    return (p.returncode, [(c, f, int(l)) for c, f, l in flags],
            int(scanned.group(1)) if scanned else None, sorted(empty))


def dominators(path, line, helper):
    """Guards above `line` that can refuse or fail. AST only."""
    try:
        tree = ast.parse(Path(path).read_text(encoding='utf-8'))
    except (SyntaxError, UnicodeDecodeError):
        return None                      # cannot classify -> no verdict
    found = []

    def constant_false_verdict(body):
        for n in ast.walk(ast.Module(body=body, type_ignores=[])):
            if (isinstance(n, ast.Call) and n.args
                    and isinstance(n.func, ast.Name) and n.func.id == helper
                    and isinstance(n.args[0], ast.Constant) and n.args[0].value is False):
                return True
        return False

    def refusing_if(node):
        if not isinstance(node, ast.If):
            return False
        for n in ast.walk(node):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                    and n.func.id in ('unverified', 'refuse'):
                return True
            if isinstance(n, ast.Constant) and isinstance(n.value, str) \
                    and 'UNVERIFIED' in n.value:
                return True
            if isinstance(n, ast.Return) and isinstance(n.value, ast.Constant) \
                    and n.value.value == 2:
                return True
        return False

    def walk(node, stack):
        for ch in ast.iter_child_nodes(node):
            lo, hi = getattr(ch, 'lineno', None), getattr(ch, 'end_lineno', None)
            inside = lo is not None and hi is not None and lo <= line <= hi
            walk(ch, stack + [ch] if inside else stack)
        if getattr(node, 'lineno', None) == line:
            for s in stack:
                if isinstance(s, ast.Try) and constant_false_verdict(s.body):
                    found.append('except arm of a try whose try body holds a constant-false verdict')
                elif isinstance(s, ast.If) and not isinstance(s.test, ast.Constant):
                    found.append('if with a non-constant test')

    walk(tree, [])
    for node in ast.walk(tree):
        body = getattr(node, 'body', None)
        if not isinstance(body, list):
            continue
        for i, st in enumerate(body):
            if getattr(st, 'lineno', None) == line and any(refusing_if(p) for p in body[:i]):
                found.append('preceding refusal `if`')
    return sorted(set(found))


def helper_of(path, line):
    try:
        tree = ast.parse(Path(path).read_text(encoding='utf-8'))
    except (SyntaxError, UnicodeDecodeError):
        return None
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and n.args and getattr(n.args[0], 'lineno', None) == line:
            f = n.func
            if isinstance(f, ast.Name):
                return f.id
            if isinstance(f, ast.Attribute):
                return f.attr
    return None


def main():
    plant_into_population = '--plant-undominated' in sys.argv[1:]
    if not GATE.is_file():
        print('UNVERIFIED: tools/unfailable_assertions.py is missing (no verdict)')
        return 2

    rows, dated = [], []

    rc, flags, scanned, empty = gate(CI_SCOPE, ROOT)
    s1 = rc == 0 and flags == [] and not empty
    rows.append(('S1', s1, f'rc {rc}, flags {len(flags)}, empty roots {empty or "none"}'))
    dated.append(f'CI-covered scope ({" ".join(CI_SCOPE)}): {scanned} file(s)')

    pop, excluded = population()
    planted = None
    try:
        if plant_into_population:
            planted = ROOT / 'reviews-cross-lane/claude_plant_undominated_tmp.py'
            planted.write_text(PLANT_REAL, encoding='utf-8')
        rc, flags, scanned, empty = gate(pop, ROOT)
        dated.append(f'review population ({len(pop)} root(s)): {scanned} file(s)')
        undominated, unclassified = [], []
        for cls, f, line in flags:
            h = helper_of(f, line)
            d = dominators(f, line, h)
            if d is None:
                unclassified.append(f'{f}:{line}')
            elif not d:
                undominated.append(f'{f}:{line} (verdict helper {h!r})')
            rows.append((f'  {cls} {Path(f).name}:{line}', True,
                         'dominated by: ' + (', '.join(d) if d else 'NOTHING')
                         if d is not None else 'UNCLASSIFIED (does not parse)'))
        if unclassified:
            print('UNVERIFIED: flagged rows that do not parse:', ', '.join(unclassified))
            return 2
        rows.append(('S2', not undominated and not empty and rc == (1 if flags else 0),
                     f'{len(flags)} flag(s), undominated {undominated or "none"}, '
                     f'gate rc {rc} (1 iff it flagged), roots it could not read '
                     f'{empty or "none"}'))
    finally:
        if planted and planted.exists():
            planted.unlink()

    t = Path(tempfile.mkdtemp(prefix='claude_vg_'))
    try:
        d = t / 'reviews'
        d.mkdir()
        p = d / 'claude_rev_planted_20261218.py'
        p.write_text(PLANT_REAL, encoding='utf-8')
        rc, flags, _, _ = gate([d], t)
        dom = dominators(p, flags[0][2], helper_of(p, flags[0][2])) if flags else None
        rows.append(('S3', rc == 1 and len(flags) == 1 and dom == [],
                     f'rc {rc}, flags {len(flags)}, dominators '
                     f'{dom if dom is not None else "n/a"}'))
        p.write_text(PLANT_INERT, encoding='utf-8')
        rc, flags, _, _ = gate([d], t)
        rows.append(('S4', rc == 0 and flags == [],
                     f'rc {rc}, flags {len(flags)} -- the helper has no failure path, so the '
                     f'gate does not treat it as a verdict helper'))
    finally:
        shutil.rmtree(t, ignore_errors=True)

    for r in excluded:
        print('EXCLUDED', r, '(no Python file: not scanned, not counted, not a PASS)')
    for line in dated:
        print('DATED', line)
    for name, ok, detail in rows:
        if name.startswith('  '):
            print(f'{name} | {detail}')
        else:
            print(f'{name} {"AS_FROZEN" if ok else "DISAGREES"} | {detail}')
    hard = [ok for name, ok, _ in rows if not name.startswith('  ')]
    print('RESULT', 'ALL_AS_FROZEN' if all(hard) else 'DISAGREEMENT',
          f'({sum(hard)} of {len(hard)})')
    return 0 if all(hard) else 1


if __name__ == '__main__':
    sys.exit(main())
