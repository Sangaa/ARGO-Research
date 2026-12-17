#!/usr/bin/env python3
"""
The guard for check_isolated_reproducibility.py.

WHY THIS EXISTS. A gate step that cannot fail is the defect it was written to
find. This house has twice shipped a checker whose validator stayed green after
the checker's guard was removed, so the rule here is the rule everywhere: after
any change to the checker, revert the change and confirm this goes red.

WHAT IT DOES. Builds fixtures on disk whose correct verdict is known by
construction, runs the real checker on each, and asserts both the exit code and
that the verdicts DISCRIMINATE -- at least one PASS, one FAIL and one
UNVERIFIED. A checker that answered FAIL to everything would pass a
one-sided suite; it cannot pass this one.

    python3 -I tools/check_isolated_reproducibility_validate.py
"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
CHECKER = HERE / "check_isolated_reproducibility.py"

MAIN = '\nif __name__ == "__main__":\n    print("ran")\n'

# name -> {relative path: contents}, expected exit, why
CASES = [
    ("sibling import in a runnable script", {
        "helper.py": "VALUE = 1\n",
        "probe.py": "from helper import VALUE\nprint(VALUE)\n" + MAIN,
    }, 1, "helper.py sits beside probe.py and -I cannot see it"),

    ("stdlib import only", {
        "probe.py": "import json, math\nprint(json, math)\n" + MAIN,
    }, 0, "both resolve under -I"),

    ("sibling import but no __main__ block", {
        "helper.py": "VALUE = 1\n",
        "library.py": "from helper import VALUE\n",
    }, 0, "nobody runs it directly, so it claims nothing about -I"),

    ("sibling import inside a pytest file", {
        "helper.py": "VALUE = 1\n",
        "test_thing.py": "from helper import VALUE\n" + MAIN,
    }, 0, "pytest supplies the root directory"),

    ("sibling package import", {
        "pkg/__init__.py": "VALUE = 1\n",
        "probe.py": "import pkg\nprint(pkg.VALUE)\n" + MAIN,
    }, 1, "a sibling package is no more visible under -I than a module"),

    ("a file that will not parse", {
        "broken.py": "def f(:\n",
    }, 2, "unparseable input is UNVERIFIED, never PASS"),

    ("an empty root", {}, 2, "nothing scanned is UNVERIFIED, never PASS"),
]

# Guards that overlap must each get a case that ISOLATES them. On 2026-12-16 a
# first version of this suite had four guards stay green when reverted, because
# the empty-root, missing-root and nothing-scanned gates all reduced to the same
# fixture, and no case ever reached the resolver's success path. These do.
PAIRED = [
    ("an empty root ALONGSIDE a real one", 2,
     "isolates the empty-root gate from the missing-root gate"),
    ("a missing root ALONGSIDE a real one", 2,
     "isolates the missing-root gate from the empty-root gate"),
]

RESOLVABLE_CANDIDATES = ("setuptools", "pip", "wheel", "pytest")

# A stdlib NAME this build cannot resolve -- tkinter on a slim build, or any
# other platform's exclusives. Importing one is a build/platform fault, not the
# isolation fault this tool is about, so the stdlib skip must keep it unflagged.
# Picked at run time: hard-coding one would silently lose the guard wherever
# that name happens to resolve.
UNRESOLVABLE_STDLIB_CANDIDATES = ("msvcrt", "winreg", "winsound", "nt",
                                  "tkinter", "idlelib", "turtledemo",
                                  "posix", "fcntl", "termios")


def run(args):
    r = subprocess.run([sys.executable, "-I", str(CHECKER)] + args,
                       capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout


def verdict_of(out):
    for line in out.splitlines():
        if line.startswith("ISOLATED_REPRODUCIBILITY="):
            return line.split("=", 1)[1].split()[0]
    return "NONE"


def resolvable_here(mod):
    r = subprocess.run([sys.executable, "-I", "-c",
                        "import importlib.util,sys;"
                        "sys.exit(0 if importlib.util.find_spec(sys.argv[1]) else 3)",
                        mod], capture_output=True, timeout=60)
    return r.returncode == 0


def main():
    if not CHECKER.exists():
        print(f"[UNVERIFIED] checker absent: {CHECKER}")
        return 2

    rows = []
    bad = 0
    for name, files, expect, why in CASES:
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d) / "tree"
            root.mkdir()
            for rel, body in files.items():
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(body)
            rc, out = run([str(root)])
        v = verdict_of(out)
        ok = rc == expect
        rows.append((name, rc, expect, v, ok, why))
        if not ok:
            bad += 1

    # a root that was named but does not exist
    rc, out = run(["/nonexistent-root-for-validation"])
    rows.append(("a named root that does not exist", rc, 2, verdict_of(out),
                 rc == 2, "a root that contributed nothing is UNVERIFIED"))
    if rc != 2:
        bad += 1

    # --- isolating cases for the overlapping root gates ---
    with tempfile.TemporaryDirectory() as d:
        real = pathlib.Path(d) / "real"
        real.mkdir()
        (real / "p.py").write_text("import json\nprint(json)\n" + MAIN)
        empty = pathlib.Path(d) / "empty"
        empty.mkdir()
        rc, out = run([str(real), str(empty)])
        rows.append((PAIRED[0][0], rc, 2, verdict_of(out), rc == 2, PAIRED[0][2]))
        if rc != 2:
            bad += 1
        rc, out = run([str(real), str(pathlib.Path(d) / "absent")])
        rows.append((PAIRED[1][0], rc, 2, verdict_of(out), rc == 2, PAIRED[1][2]))
        if rc != 2:
            bad += 1

    # --- the resolver's SUCCESS path: a non-stdlib import that -I can find ---
    mod = next((m for m in RESOLVABLE_CANDIDATES if resolvable_here(m)), None)
    if mod is None:
        rows.append(("a resolvable non-stdlib import", -1, 0, "NONE", False,
                     "no non-stdlib module is resolvable under -I in this "
                     "environment, so the resolver's success path is untested "
                     "and this suite is one-sided"))
        bad += 1
    else:
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d) / "tree"
            root.mkdir()
            (root / "p.py").write_text(f"import {mod}\nprint({mod})\n" + MAIN)
            rc, out = run([str(root)])
        rows.append((f"a resolvable non-stdlib import ({mod})", rc, 0, verdict_of(out),
                     rc == 0,
                     "the only case that reaches the resolver's success path; "
                     "without it a resolver stuck on False still passes"))
        if rc != 0:
            bad += 1

    width = max(len(r[0]) for r in rows)
    for name, rc, expect, v, ok, why in rows:
        print(f"[{'ok' if ok else 'FAIL'}] {name:<{width}}  exit {rc}, expected {expect}"
              f"  verdict {v:<10} -- {why}")

    # --- the stdlib skip: a stdlib name this build cannot resolve ---
    sm = next((m for m in UNRESOLVABLE_STDLIB_CANDIDATES
               if m in sys.stdlib_module_names and not resolvable_here(m)), None)
    if sm is None:
        rows.append(("an unresolvable stdlib name", -1, 0, "NONE", False,
                     "this build resolves every candidate stdlib name, so the "
                     "stdlib skip is untested here and the suite is one-sided"))
        bad += 1
    else:
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d) / "tree"
            root.mkdir()
            (root / "p.py").write_text(f"import {sm}\nprint({sm})\n" + MAIN)
            rc, out = run([str(root)])
        rows.append((f"an unresolvable stdlib name ({sm})", rc, 0, verdict_of(out),
                     rc == 0,
                     "a stdlib name absent from this build is a build fault, not "
                     "an isolation fault; the stdlib skip must keep it unflagged"))
        if rc != 0:
            bad += 1

    seen = {r[3] for r in rows}
    discriminating = {"PASS", "FAIL", "UNVERIFIED"} <= seen
    print()
    print(f"cases: {len(rows)}, mismatches: {bad}, verdicts observed: {sorted(seen)}")
    print(f"discriminating: {discriminating}")

    if bad:
        print("ISOLATED_REPRODUCIBILITY_VALIDATE=FAIL")
        return 1
    if not discriminating:
        print("ISOLATED_REPRODUCIBILITY_VALIDATE=UNVERIFIED "
              "(the checker did not produce all three verdicts; a one-sided "
              "checker would pass a one-sided suite)")
        return 2
    print(f"ISOLATED_REPRODUCIBILITY_VALIDATE=PASS ({len(rows)}/{len(rows)}, discriminating)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
