"""Which wrong versions of engine-use/use_engine.py do its tests notice? (after MAAT, Research #955 8124405010)

  python3 -I -B reviews-cross-lane/argo_engine_use_mutants_20261227.py [commit of the tests before the change]

Every arm is one edit, checked to parse and to change the AST, run in a copy of the needed folders, under the tests as they were at
that commit and as they are in this tree. The unchanged file runs first in the same layout. Exit 0 only if both test files pass the
unchanged copy and the tests of this tree notice every arm. An arm counts as noticed only if the same number of tests ran as on the
unchanged copy and a named test is red, so a file that did not load is not a catch."""
import ast, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEFORE = sys.argv[1] if len(sys.argv) > 1 else "a5953627df3f9e1b975aa8342e5ab23842719807"
DOOR, TESTS = "engine-use/use_engine.py", "tests/test_engine_use.py"
ARMS = [  # name, text that occurs once, its replacement
    ("MAAT 1: open lays on the first lock", "m = at(lock, rule)\n        # Close", "m = at(LOCKS[0][0], LOCKS[0][2])\n        # Close"),
    ("open records the first lock", "lock, fingerprint, rule = LOCKS[-1]", "lock, fingerprint, rule = LOCKS[0]"),
    ("MAAT 2a: pool, reading the current lock, does not refuse", "or_refuse(pool, now_rule, ", "pool(now_rule, "),
    ("MAAT 2b: pool, reading --at, does not refuse", "or_refuse(pool, rule, ", "pool(rule, "),
    ("a blank --work is refused with another reason", '_text("work", a.work)', '_text("other", a.work)'),
]

def run(door, tests):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(ROOT / "experience-r05-e9", tmp / "experience-r05-e9")
        for name, text in ((DOOR, door), (TESTS, tests)):
            (tmp / name).parent.mkdir()
            (tmp / name).write_text(text, encoding="utf-8")
        err = subprocess.run([sys.executable, "-I", "-B", TESTS], cwd=tmp, capture_output=True, text=True).stderr
    ran = re.search(r"^Ran (\d+) test", err, re.M)
    return int(ran.group(1)) if ran else 0, sorted(set(re.findall(r"^(?:FAIL|ERROR): (test_\w+)", err, re.M)))

def main():
    door = (ROOT / DOOR).read_text(encoding="utf-8")
    before = subprocess.run(["git", "-C", str(ROOT), "show", "%s:%s" % (BEFORE, TESTS)], capture_output=True, text=True, check=True).stdout
    suites = {"before": before, "now": (ROOT / TESTS).read_text(encoding="utf-8")}
    print("python %s, tests before: %s" % (sys.version.split()[0], BEFORE[:8]))
    good, base = True, {}
    for name, tests in suites.items():
        base[name], red = run(door, tests)
        print("unchanged | %-6s | ran %d, red %d" % (name, base[name], len(red)))
        good &= base[name] > 0 and not red
    for arm, old, new in ARMS:
        if door.count(old) != 1:
            raise SystemExit("ARM NOT APPLIED: %s" % arm)
        changed = door.replace(old, new)
        if ast.dump(ast.parse(changed)) == ast.dump(ast.parse(door)):
            raise SystemExit("ARM CHANGES NOTHING: %s" % arm)
        print(arm)
        for name, tests in suites.items():
            ran, red = run(changed, tests)
            noticed = ran == base[name] and bool(red)
            print("  %-6s | ran %d | %s | %d red%s" % (name, ran, "NOTICED" if noticed else "SURVIVED", len(red), ": " + ", ".join(red[:2]) if red else ""))
            good &= noticed or name == "before"
    print("RESULT=%s" % ("EVERY_ARM_NOTICED_NOW" if good else "NOT_ALL_NOTICED"))
    return 0 if good else 1

if __name__ == "__main__":
    raise SystemExit(main())
