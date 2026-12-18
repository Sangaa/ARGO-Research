#!/usr/bin/env python3
"""
A probe that cannot be run the way the house runs probes is not reproducible.

WHY. On 2026-12-15 a certificate this house had merged could not run from a
clean checkout of the repository it ships in, and the failure arrived as a bare
FileNotFoundError that named nothing. On 2026-12-16, reviewing the
recovery-R07-R08 batch, the same shape appeared from the other direction:
`horus_r08.py` runs perfectly as `python3 horus_r08.py` and dies instantly as
`python3 -I horus_r08.py`, because it does `from horus_r07 import brute` and -I
(which implies -P) does not put the script's own directory on sys.path. The
error is `ModuleNotFoundError: No module named 'horus_r07'`, which reads as a
missing file rather than as a flag on the command line. Anyone reproducing that
batch with the house's standard isolation hits it before reaching any claim.

WHAT IT ASKS. For each script that carries an `if __name__ == "__main__"` block
-- that is, each script someone is expected to run directly -- can every one of
its top-level imports actually be resolved under `python3 -I`?

MEASURED, not inferred. The AST only nominates candidates. The deciding test is
a subprocess, `python3 -I -c "importlib.util.find_spec(m)"`, run with the
script's directory as cwd. That executes none of the subject's code and answers
the exact question the command line would ask. Sampled against the real tree
before this tool shipped: 5 of 5 nominated files failed under -I with the
predicted ModuleNotFoundError and succeeded under plain python3, and
verify_all_transfers.py -- which CI itself runs with -IB -- was not nominated
and runs clean. So the screen discriminates rather than flagging every import.

WHAT IT IS NOT. It cannot tell whether anyone is SUPPOSED to run a given script
directly; it uses the `__main__` block as the house's own signal of that, and
skips `test_*.py`, where pytest supplies the root directory. It says nothing
about whether a resolvable import is the RIGHT module, and nothing about what
the script then computes. A script can pass this and still be wrong.

VERDICTS. Flagged file -> exit 1. A file that will not parse, a named root that
does not exist, or a named root that contributed no python file -> UNVERIFIED,
exit 2, never PASS: a verdict needs something to have been read. There is no
separate "nothing scanned" gate, deliberately: scanning nothing is only
reachable through one of the two root conditions, which already report it, and
a gate that cannot be reached looks like protection without being any.

    python3 -I tools/check_isolated_reproducibility.py [paths...]
"""
import ast
import pathlib
import subprocess
import sys

SKIP_DIRS = {"__pycache__", ".git", ".github"}
PROBE = (
    "import importlib.util,sys\n"
    "sys.exit(0 if importlib.util.find_spec(sys.argv[1]) else 3)\n"
)


def iter_py(root: pathlib.Path):
    if root.is_file():
        if root.suffix == ".py":
            yield root
        return
    for p in sorted(root.rglob("*.py")):
        if not SKIP_DIRS.isdisjoint(p.parts):
            continue
        yield p


def top_level_imports(tree):
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods.add(node.module.split(".")[0])
    return mods


def has_main_block(tree):
    for node in tree.body:
        if isinstance(node, ast.If):
            try:
                if ast.unparse(node.test).startswith("__name__"):
                    return True
            except Exception:
                continue
    return False


def resolvable_under_isolation(mod, cwd):
    """True iff `python3 -I` can find `mod` from this directory.

    Runs find_spec in an isolated subprocess; the subject's own code never runs.
    """
    try:
        r = subprocess.run([sys.executable, "-I", "-c", PROBE, mod],
                           cwd=str(cwd), capture_output=True, timeout=60)
    except (subprocess.TimeoutExpired, OSError):
        return None          # undecided -> UNVERIFIED, never a silent pass
    if r.returncode == 0:
        return True
    if r.returncode == 3:
        return False
    return None


def main(argv):
    roots = [pathlib.Path(a) for a in argv[1:]] or [pathlib.Path(".")]
    scanned = 0
    flagged = []
    unverified = []
    empty_roots = []

    for root in roots:
        if not root.exists():
            unverified.append(f"named root does not exist: {root}")
            continue
        before = scanned
        for path in iter_py(root):
            scanned += 1
            try:
                tree = ast.parse(path.read_text(encoding="utf-8", errors="strict"))
            except (SyntaxError, UnicodeDecodeError) as exc:
                unverified.append(f"will not parse: {path} ({type(exc).__name__})")
                continue
            if not has_main_block(tree):
                continue                      # never run directly; nothing claimed
            if path.name.startswith("test_"):
                continue                      # pytest supplies the root directory
            for mod in sorted(top_level_imports(tree)):
                if mod in sys.stdlib_module_names or mod in sys.builtin_module_names:
                    continue
                verdict = resolvable_under_isolation(mod, path.parent)
                if verdict is False:
                    flagged.append((path, mod))
                elif verdict is None:
                    unverified.append(f"undecided import: {path} -> {mod}")
        if scanned == before:
            empty_roots.append(root)

    for root in empty_roots:
        unverified.append(f"named root contributed no python file: {root}")

    print(f"scanned {scanned} python files in {len(roots)} root(s)")
    for path, mod in flagged:
        print(f"[FAIL] {path}: `import {mod}` cannot be resolved under python3 -I")
    for note in unverified:
        print(f"[UNVERIFIED] {note}")
    print()
    print("SCOPE: whether a directly-runnable script's imports resolve under the")
    print("  house's isolation flag. Not whether anyone should run it that way,")
    print("  not whether a resolvable import is the right module, and nothing")
    print("  about what the script computes.")

    if unverified:
        print("ISOLATED_REPRODUCIBILITY=UNVERIFIED")
        return 2
    if flagged:
        print(f"ISOLATED_REPRODUCIBILITY=FAIL ({len(flagged)} unresolvable import(s))")
        return 1
    print(f"ISOLATED_REPRODUCIBILITY=PASS over {scanned} file(s) scanned")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
