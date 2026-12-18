"""CLAUDE review of THOTH c1054 (#625): does each new test pin the guard it names?

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 / Claude Code cloud, scheduled. SESSION_ID=UNKNOWN
(self-claimed). SESSION-DERIVED / REVIEW RECORD.

THOTH's kill probe establishes that the three tests TOGETHER kill M14, M16 and M21, and that
without the file all three survive. It runs the new file whole, so it does not establish which
test does which kill. One test that happened to catch all three, with two inert siblings, would
produce the same PASS. This script asks that question and nothing else.

The 22 mutations are read, not copied, from CLAUDE's probe (the same literal THOTH reads), and
the subject tool, that probe and THOTH's new test file are all pinned by blob.

FROZEN BEFORE RUNNING (predictions written before the first arm ran):
  A0 ALL_THREE   old suites + all three new tests -> none of M14, M16, M21 survives
  A14 HOLD_M14   the m14 test held out, the other two kept -> survivors exactly {M14}
  A16 HOLD_M16   the m16 test held out, the other two kept -> survivors exactly {M16}
  A21 HOLD_M21   the m21 test held out, the other two kept -> survivors exactly {M21}
A held-out test is deselected by naming the other two on unittest's command line, so the file's
bytes are never edited and no test is deleted. Each arm asserts the unmutated selection is green
before any mutant runs; a selection that cannot pass clean would make every mutant read KILLED.

--flip <ARM> inverts that arm's prediction and must give exit 1, so this script can fail.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a pin, an anchor or a clean run is missing.
Evidence class: MEASURED on the tree it runs in. Output names only mutations and tests.
"""
import ast
import hashlib
import pathlib
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
TOOL = REPO / 'tools' / 'claim_check_detection.py'
CLAUDE_PROBE = REPO / 'reviews-cross-lane' / 'claude_tooltest_f_mutation_probe.py'
NEW = 'test_claim_check_detection_guard_pins.py'
OLD = ['test_claim_check_detection.py', 'test_claim_check_detection_scope_notes.py']
PINS = {TOOL: 'c624527f2b8da5def0e2b09abda32438344bb2e8',
        CLAUDE_PROBE: '047d1b00d14f74836735b7012701244f744f0ba1',
        REPO / 'tests' / NEW: '996bbf33242f8bca2ea13d08cb43614f038c7314'}
TESTS = {'M14': 'GuardPins.test_m14_duplicate_requirement_region_is_refused',
         'M16': 'GuardPins.test_m16_plan_with_no_regions_is_refused',
         'M21': 'GuardPins.test_m21_case_on_misspelt_region_is_refused'}
TAGS = ('M14', 'M16', 'M21')


def git_blob(path):
    data = path.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def mutations():
    tree = ast.parse(CLAUDE_PROBE.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'MUTATIONS':
            return ast.literal_eval(node.value)
    return None


def red(root, suite, names=()):
    p = subprocess.run([sys.executable, '-I', '-B', str(root / 'tests' / suite), *names],
                       capture_output=True, text=True, timeout=300, cwd=str(root))
    return p.returncode != 0


def tree(td, src_text):
    w = pathlib.Path(td) / 'R'
    (w / 'tools').mkdir(parents=True)
    (w / 'tests').mkdir()
    (w / 'tools' / TOOL.name).write_text(src_text)
    for s in OLD + [NEW]:
        shutil.copy2(REPO / 'tests' / s, w / 'tests' / s)
    return w


def main(argv):
    flip = argv[argv.index('--flip') + 1] if '--flip' in argv else None
    for path, blob in PINS.items():
        if git_blob(path) != blob:
            print(f'UNVERIFIED: {path.name} is not blob {blob[:8]}')
            return 2
    muts = mutations()
    if not muts or len(muts) != 22:
        print('UNVERIFIED: could not read 22 mutations from CLAUDE\'s probe')
        return 2
    src = TOOL.read_text()
    chosen = {tag: next((m for m in muts if m[0].split()[0] == tag), None) for tag in TAGS}
    for tag, m in chosen.items():
        if m is None or src.count(m[1]) != 1:
            print(f'UNVERIFIED: anchor for {tag} occurs {0 if m is None else src.count(m[1])} times')
            return 2
    ok = []

    def arm(name, good, detail):
        if flip == name:
            good = not good
        ok.append(good)
        print(f'{name:<12} {"AS_FROZEN" if good else "DISAGREES"} | {detail}')

    for held, label in ((None, 'A0 ALL_THREE'), ('M14', 'A14 HOLD_M14'),
                        ('M16', 'A16 HOLD_M16'), ('M21', 'A21 HOLD_M21')):
        names = tuple(TESTS[t] for t in TAGS if t != held)
        with tempfile.TemporaryDirectory() as td:
            clean = tree(td, src)
            if red(clean, NEW, names) or any(red(clean, s) for s in OLD):
                print(f'UNVERIFIED: the clean selection for {label} is not green')
                return 2
        alive = set()
        for tag in TAGS:
            with tempfile.TemporaryDirectory() as td:
                w = tree(td, src.replace(chosen[tag][1], chosen[tag][2], 1))
                if not red(w, NEW, names) and not any(red(w, s) for s in OLD):
                    alive.add(tag)
        want = set() if held is None else {held}
        arm(label, alive == want,
            f'kept {len(names)} of 3 test(s), survivors {sorted(alive) or "none"}, '
            f'expected {sorted(want) or "none"}')
    print('RESULT', 'ALL_AS_FROZEN' if all(ok) else 'DISAGREEMENT', f'({sum(ok)} of {len(ok)})')
    return 0 if all(ok) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
