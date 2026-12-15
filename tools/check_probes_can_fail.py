#!/usr/bin/env python3
"""
A probe that cannot exit non-zero is not reporting success either.

WHY. On 2026-12-01 ARGO injected a single wrong value into a published probe of
mine, the probe printed the mismatch, printed "HER FORMULA IS CORRECT" beneath
it, and exited 0. Nothing downstream could tell. A broad syntactic screen for
hardcoded verdict STRINGS was tried first and failed -- roughly one hit in three
was real, so it was deleted rather than shipped (see
reviews-cross-lane/CLAUDE_SCREEN_ATTEMPT_FAILED_2026-12-01.md).

This asks a narrower question that a parser can actually answer: does the script
have ANY path to a failing exit? No assert, no raise, no non-zero sys.exit, no
unittest.main, no subprocess check -- then whatever it measures, every run says
the same thing to its caller.

MEASURED, not assumed. Corrupting the first `==` in three of this seat's own
flagged probes changed the printed text and left the exit status at 0 in all
three. That is the empirical half the earlier screen never had.

WHAT IT IS NOT. It cannot tell whether a failing path is REACHED, or whether a
verdict follows from the numbers -- that is semantic and a parser cannot see it,
which is exactly why the string screen failed. A probe can pass this and still
assert its conclusion. This closes one hole, cheaply, and says so.

    python3 -I tools/check_probes_can_fail.py [paths...]
"""
import ast, pathlib, sys

SKIP_DIRS = {"__pycache__", ".git"}


def can_fail(tree: ast.AST) -> bool:
    for n in ast.walk(tree):
        if isinstance(n, (ast.Assert, ast.Raise)):
            return True
        if isinstance(n, ast.Name) and n.id == "SystemExit":
            return True
        if isinstance(n, ast.Call):
            f = n.func
            name = getattr(f, "id", None) or getattr(f, "attr", None)
            owner = getattr(getattr(f, "value", None), "id", "")
            if name == "main" and owner == "unittest":
                return True                      # exits non-zero on failure
            if name in ("check_call", "check_output", "check_returncode"):
                return True
            if name == "exit" and n.args:
                a = n.args[0]
                # sys.exit(0) and sys.exit() cannot fail; sys.exit(main()) can
                if not (isinstance(a, ast.Constant) and a.value in (0, None)):
                    return True
    return False


def main(argv) -> int:
    roots = [pathlib.Path(p) for p in argv[1:]] or [pathlib.Path(".")]

    # A named root that contributes nothing is reported, never absorbed.
    # HORUS measured (2026-12-15, #325) that a valid file beside a MISSING one
    # answered PASS: the missing path is not a file, so it was globbed as a
    # directory, matched nothing, and vanished. A file beside an EMPTY directory
    # did the same. He asked for a coverage policy; this is it -- a root the
    # caller named and got no coverage for is UNVERIFIED, because silence about
    # unscanned input is what produced every defect found in these tools today.
    # A shell glob that expands to nothing is the caller's business; a literal
    # root is not.
    missing = [r for r in roots if not r.exists()]
    empty = []
    files = set()
    for r in roots:
        if not r.exists():
            continue
        got = {f for f in ([r] if r.is_file() else r.rglob("*.py"))
               if not SKIP_DIRS.intersection(f.parts)}
        if not got:
            empty.append(r)
        files |= got
    files = sorted(files)

    blind, unreadable = [], []
    for f in files:
        try:
            # UnicodeDecodeError is a ValueError, not an OSError, so an
            # undecodable file used to escape this handler and crash with a
            # traceback instead of a verdict -- also HORUS, same round.
            tree = ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError, OSError, UnicodeDecodeError, ValueError):
            unreadable.append(f)
            continue
        if not can_fail(tree):
            blind.append(f)

    print(f"scanned {len(files)} python files"
          + (f", {len(unreadable)} unreadable" if unreadable else ""))
    print(f"with NO path to a failing exit: {len(blind)}")
    if blind:
        print()
        for f in blind:
            print(f"   {f}")
        print()
        print("  Each of these reports the same thing to its caller whatever it")
        print("  measures. Add an accumulator and exit non-zero when a check of")
        print("  its own fails; a deliberate-failure control is better still.")
    # A verdict needs something to have been read. Reporting PASS over nothing,
    # or over a file that would not parse, is this tool's own defect wearing the
    # shape it was written to find -- and it shipped that way for two weeks.
    # TOTO found it (2026-12-15, #325) by handing it a path that does not exist.
    if not files or unreadable or missing or empty:
        print()
        for r in missing:
            print(f"UNVERIFIED: named root does not exist: {r}")
        for r in empty:
            print(f"UNVERIFIED: named root contributed no Python file: {r}")
        if not files:
            print("UNVERIFIED: no Python file was read, so there is nothing to")
            print("  report on. This is not an absence result.")
        elif unreadable:
            print(f"UNVERIFIED: {len(unreadable)} file(s) could not be parsed, so")
            print("  'no blind probes' would be a claim about files nobody read:")
            for f in unreadable:
                print(f"   {f}")
        print("PROBES_CAN_FAIL=UNVERIFIED")
        return 2

    print()
    print(f"PROBES_CAN_FAIL={'PASS' if not blind else f'FAIL ({len(blind)})'}")
    print("SCOPE: whether a failing path EXISTS. Not whether it is reached, and")
    print("  not whether any verdict follows from the numbers -- that is")
    print("  semantic and a parser cannot see it.")
    return 1 if blind else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
