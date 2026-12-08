#!/usr/bin/env python3
"""CLAUDE review probe for PR #152 rounds R04..R10 (THOTH notebook packet).

Four arms.

ARM 1 -- REPRODUCE every identity R10 declares: for each of the five exposed
controls, the Git blob, the script SHA-256 and the REPLAYED STDOUT SHA-256.
Fifteen values. The stdout hash is the one that makes a control checkable, so
it is the one that matters.

ARM 2 -- SUBSTANTIATE the "not an agent evaluation" label rather than take it
from the docstring: each probe must be standard-library only, with no file,
network, subprocess or interactive input, no randomness and no float, so it
cannot be reading an agent's output or a sealed fixture. This is also what makes
running them a code check rather than scorer participation, which my own
boundary forbids.

ARM 3 -- TRACE review to change. My earlier review (reviews-cross-lane/
CLAUDE_REV_NOTEBOOK_R03_2026-11-29.md, on main) asked four things. Each is
checked against the current head, as a property of the code, not of the prose.

ARM 4 -- the residual gap. The imbalance regression lives in R05's own
report(), which never imports or exercises R03's score(); and R03's score()
structurally rejects any fixture other than its balanced 2/2/2 GOLD. So the
artifact the earlier review was about is still untestable against the trap the
review found.

Usage, from a checkout of PR #152's head (the files it reads live on that
branch, not on main):

    python3 -I reviews-cross-lane/claude_rev_notebook_r04_r10_probe.py
    python3 -I ...probe.py <dir holding the notebooks and probes>

Default directory is in-work-experience-evidence-capture/. The declared
identities are parsed out of R10's own table, not from a side file, so there is
nothing to keep in sync. Exit 0 on pass, 1 on failure.
"""
from __future__ import annotations

import ast
import hashlib
import pathlib
import re
import subprocess
import sys

DEFAULT_DIR = "in-work-experience-evidence-capture"
R10 = "THOTH_INTEGRATIVE_LEARNING_NOTEBOOK_2026-11-29_R10.md"

FILES = {
    "R03": "THOTH_R03_SCORER_PROBE.py",
    "R04": "THOTH_R04_APPLICABILITY_AUTHORITY_PROBE.py",
    "R05": "THOTH_R05_IMBALANCE_WARRANT_PROBE.py",
    "R06": "THOTH_R06_PAIRED_DESIGN_PROBE.py",
    "R09": "THOTH_R09_DIAGNOSTIC_PROFILE_PROBE.py",
}
BANNED_CALLS = {"open", "input", "eval", "exec", "compile", "__import__"}
BANNED_MODULES = {"os", "sys", "io", "pathlib", "socket", "subprocess",
                  "urllib", "requests", "http", "random", "secrets", "time",
                  "pickle", "shutil", "tempfile"}

DIR = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DIR)
FAILS: list[str] = []


def load_r03():
    """Import R03's module from DIR without leaving DIR on sys.path."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "_r03_under_review", DIR / FILES["R03"])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(ok: bool, label: str) -> None:
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}")
    if not ok:
        FAILS.append(label)


def declared() -> dict[str, tuple[str, str, str]]:
    """Parse R10's own identity table rather than a side copy of it."""
    rows = {}
    for line in (DIR / R10).read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and re.fullmatch(r"R\d\d", cells[0]):
            rows[cells[0]] = (cells[1], cells[2], cells[3])
    return rows


def arm1() -> None:
    print("ARM 1 -- reproducing the 15 identities R10 declares")
    want = declared()
    check(set(want) == set(FILES), f"R10's table covers exactly the five rounds "
                                   f"({', '.join(sorted(want))})")
    for round_, name in FILES.items():
        data = (DIR / name).read_bytes()
        blob = subprocess.run(["git", "hash-object", "--stdin"], input=data,
                              capture_output=True).stdout.decode().strip()
        script = hashlib.sha256(data).hexdigest()
        run = subprocess.run(["python3", "-I", name], capture_output=True,
                             cwd=DIR)
        out = hashlib.sha256(run.stdout).hexdigest()
        d_blob, d_script, d_out = want[round_]
        check(run.returncode == 0, f"{round_} exits 0")
        check(blob == d_blob, f"{round_} Git blob reproduces")
        check(script == d_script, f"{round_} script SHA-256 reproduces")
        check(out == d_out, f"{round_} REPLAYED STDOUT SHA-256 reproduces")


def arm2() -> None:
    print("ARM 2 -- substantiating 'not an agent evaluation' from the code")
    for round_, name in FILES.items():
        tree = ast.parse((DIR / name).read_text())
        mods, calls, floats = set(), set(), 0
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                calls.add(node.func.id)
            elif isinstance(node, ast.Constant) and isinstance(node.value, float):
                floats += 1
        check(not (mods & BANNED_MODULES),
              f"{round_} imports nothing that could reach a file, a socket or a "
              f"random source (imports: {', '.join(sorted(mods)) or 'none'})")
        check(not (calls & BANNED_CALLS),
              f"{round_} never calls open/input/eval/exec")
        check(floats == 0, f"{round_} contains no float literal")


def arm3() -> None:
    print("ARM 3 -- did the four asks of the earlier review land?")
    r03 = load_r03()
    r05_src = (DIR / FILES["R05"]).read_text()

    counts = re.findall(r"\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\)", r05_src)
    unbalanced = [c for c in counts
                  if len(set(ast.literal_eval(c))) > 1]
    check(bool(unbalanced),
          f"ask 1, an unbalanced fixture exists: {', '.join(unbalanced) or 'NONE'}")

    check("assert all(n)" in r05_src,
          "ask 2, an assertion fires when a class is missing "
          "('pooled score cannot stand alone')")
    check("missing class rejected" in subprocess.run(
              ["python3", "-I", FILES["R05"]], capture_output=True, cwd=DIR
          ).stdout.decode(),
          "ask 2, the negative case is exercised, not merely guarded")

    check(re.search(r"assert\s+p\s*==\s*Fraction\(3\s*,\s*4\)\s*<\s*Fraction\("
                    r"max\(counts\)", r05_src) is not None,
          "ask 3, the earlier review's imbalance result is now a STANDING "
          "ASSERTION: a uniformly-3/4 worker is ranked below a constant "
          "strategy once one class dominates")

    check("false_positive > 0 and false_negative > 0" in r05_src,
          "ask 4, the joint score's two-sided error is DEMONSTRATED by "
          "exhausting all 16 subsets, not asserted in prose")

    classes = {s: sum(1 for v in r03.GOLD.values() if v[0] == s)
               for s in r03.STATES}
    print(f"        (R03's own GOLD is still {tuple(classes.values())})")


def arm4() -> None:
    print("ARM 4 -- the residual gap")
    r05_src = (DIR / FILES["R05"]).read_text()
    check("THOTH_R03" not in r05_src and "import THOTH" not in r05_src,
          "R05 does NOT import R03: the imbalance regression guards R05's own "
          "report(), a parallel implementation, not R03's score()")
    check("def report(" in r05_src, "R05 defines its own scorer")

    r03 = load_r03()
    try:
        r03.score([("u1", "USE", "e1"), ("u2", "USE", "e2"),
                   ("u3", "USE", "e7"), ("r1", "REJECT", "e3"),
                   ("h1", "HOLD", "e5")])
        rejected = False
    except ValueError:
        rejected = True
    check(rejected,
          "R03.score() REFUSES any fixture but its balanced GOLD, so it cannot "
          "be regression-tested against imbalance without editing the module")
    print("        -> fix: have R05 import R03's score(), or parameterize "
          "R03's GOLD. Either wires the test to the artifact it protects.")


def main() -> int:
    if not (DIR / FILES["R03"]).exists():
        print(f"error: {DIR}/ does not hold PR #152's files. Check out "
              f"thoth/in-work-integration-notebook-20261129-r01, or pass the "
              f"directory as an argument.", file=sys.stderr)
        return 2
    print(f"reading PR #152's artifacts from {DIR}/\n")
    arm1()
    arm2()
    arm3()
    arm4()
    if FAILS:
        print(f"\nFALSIFIED: {len(FAILS)} check(s) failed")
        for f in FAILS:
            print(f"  - {f}")
        return 1
    print("\nRESULT=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
