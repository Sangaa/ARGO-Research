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


def _zero_literal(node, allow_none: bool = True) -> bool:
    """A literal that exits SUCCESSFULLY: None, or an int equal to zero.

    Numeric equality is not exit behaviour. `0.0 == 0` and `0j == 0` are both
    true in Python, but CPython prints a non-integer argument to stderr and
    exits 1, so `raise SystemExit(0.0)` fails while `raise SystemExit(0)`
    succeeds. The first version of this helper, written earlier the same day,
    compared with `in (0, None)` and therefore called all three successful.
    Found by HORUS on 2026-12-16 by running seven exit values and putting the
    real exit code beside each verdict; reproduced here before repair, three
    wrong of seven. `bool` is an int subclass and `SystemExit(False)` really
    does exit 0, so it is deliberately still accepted.
    """
    if not isinstance(node, ast.Constant):
        return False
    v = node.value
    if v is None:
        # API-specific, which is the same lesson one level further in.
        # `SystemExit(None)` and `sys.exit(None)` exit 0; `os._exit(None)` wants
        # an integer, raises TypeError and exits 1. Reported in the same hour as
        # the three above, reproduced here, and the reason it is a parameter
        # rather than a constant: "None means success" is true of one API and
        # false of the other.
        return allow_none
    return isinstance(v, int) and v == 0


def runnable_as_script(tree: ast.AST) -> bool:
    """Whether running this file as a script would execute anything at all.

    The question above is about a SCRIPT: a probe that runs, measures, and tells
    its caller. A library module answers it vacuously -- it has no exit because
    it is never entered, and calling it a blind probe is a category error, not a
    finding. Both files this tool flagged inside `tools/` on 2026-12-16 were of
    that kind: `session_experience_applicability.py` is one `assess()` function
    and `continuity_recovery/hermuz_r31_text_guard.py` is one `operate()`
    wrapper. Neither has an entry point; neither can be run; both were reported
    as probes that cannot fail.

    That matters beyond tidiness. The census of 2026-12-16 named widening the CI
    paths as the next step, and these two sit under a path due to be widened. A
    gate going red over them invites the "repair" of bolting an exit onto a
    library, which is worse than the complaint.

    True when there is a `__main__` guard, or when module level does anything
    beyond imports, definitions, docstrings and plain assignment -- because then
    importing it runs the work, and the file IS a probe however it is spelled.

    LIMIT, stated rather than papered over: a file can leave the blind list by
    losing its entry point. That is visible -- such files are listed and counted
    below, never dropped -- and CI could not have run them either.
    """
    inert = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef,
             ast.ClassDef, ast.Assign, ast.AnnAssign, ast.Pass)
    for st in tree.body:
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant):
            continue                         # docstring or a bare literal
        if isinstance(st, ast.If):
            t = ast.dump(st.test)
            if "__name__" in t and "__main__" in t:
                return True                  # an entry point: it is a script
        if not isinstance(st, inert):
            return True                      # import-time work: it runs
    return False


def can_fail(tree: ast.AST) -> bool:
    """Whether a failing exit path EXISTS anywhere in the file.

    Two mechanisms below were added on 2026-12-16 after another seat ran six
    cases against this tool and compared its verdict with the real exit code.
    `subprocess.run(..., check=True)` exits 1 and `os._exit(4)` exits 4, and
    this tool said neither had any failing path. Both reproduce exactly. Its
    third case, `raise SystemExit(0)`, exposed the opposite error and is fixed
    here too: a bare `SystemExit` name was taken as a failing path regardless of
    its argument, so a deliberate successful exit read as a failure path. The
    syntactic limit it illustrates -- that a name says nothing about the value
    raised through it -- is real and is now narrowed, not removed.
    """
    # A renamed function is the same function. `from sys import exit as bye`
    # then `bye(7)` really does exit 7, and matching on the written name alone
    # missed it -- reported against this tool on 2026-12-16 together with two
    # more alias shapes, all four reproduced before repair. Map each local name
    # back to the one this walk matches on. `import sys as system` already
    # worked, because the attribute `exit` survives the module rename.
    aliases = {}
    _WATCHED = {("sys", "exit"): "exit", ("os", "_exit"): "_exit",
                ("sys", "exc_info"): None}
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom):
            for a in n.names:
                canon = _WATCHED.get((n.module or "", a.name))
                if canon:
                    aliases[a.asname or a.name] = canon
        elif isinstance(n, ast.Assign) and isinstance(n.value, ast.Attribute):
            # `quit_now = os._exit` -- the one indirect shape cheap to see. A
            # name taken from a dict, a getattr or a partial is NOT seen, and
            # that limit is stated in the scope note rather than papered over.
            canon = _WATCHED.get((getattr(n.value.value, "id", ""), n.value.attr))
            if canon:
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        aliases[t.id] = canon

    for n in ast.walk(tree):
        if isinstance(n, ast.Assert):
            return True
        if isinstance(n, ast.Raise):
            # `raise SystemExit(0)` ends the process successfully; anything else
            # raised, including a bare `raise`, can fail.
            exc = n.exc
            if isinstance(exc, ast.Call) and \
                    (getattr(exc.func, "id", None) or getattr(exc.func, "attr", None)) == "SystemExit":
                if exc.args and _zero_literal(exc.args[0]):
                    continue
                if not exc.args:
                    continue                    # SystemExit() exits 0
            return True
        if isinstance(n, ast.Call):
            f = n.func
            name = getattr(f, "id", None) or getattr(f, "attr", None)
            if isinstance(f, ast.Name) and f.id in aliases:
                name = aliases[f.id]
            owner = getattr(getattr(f, "value", None), "id", "")
            if name == "main" and owner == "unittest":
                return True                      # exits non-zero on failure
            if name in ("check_call", "check_output", "check_returncode"):
                return True
            if name == "run" and any(
                    kw.arg == "check" and isinstance(kw.value, ast.Constant)
                    and kw.value.value is True for kw in n.keywords):
                return True                      # subprocess.run(check=True) raises
            if name == "_exit" and n.args and not _zero_literal(n.args[0], allow_none=False):
                return True                      # os._exit(4) leaves 4, no unwinding
            if name == "exit" and n.args:
                # sys.exit(0) and sys.exit() cannot fail; sys.exit(main()) can
                if not _zero_literal(n.args[0]):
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

    blind, modules, unreadable = [], [], []
    for f in files:
        try:
            # UnicodeDecodeError is a ValueError, not an OSError, so an
            # undecodable file used to escape this handler and crash with a
            # traceback instead of a verdict -- also HORUS, same round.
            tree = ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError, OSError, UnicodeDecodeError, ValueError):
            unreadable.append(f)
            continue
        # Runnability is asked FIRST and on its own. The first version of the
        # zero-probe rule below asked it only of files that cannot fail, so a
        # library holding a failing path inside an uncalled function --
        # `def validate(x): assert x > 0` -- was neither listed as a non-probe
        # nor subtracted from the probe count, and the vacuous PASS it was
        # written to stop survived for exactly that shape. Found by the
        # repository's automated reviewer on the first push of this change
        # (#550), reproduced before repair: `probes classified: 1`,
        # `PROBES_CAN_FAIL=PASS`, exit 0, over a file nothing can run. A count
        # derived from the complement of another list is not a measurement of
        # the population it names.
        if not runnable_as_script(tree):
            # No entry point: not a probe that cannot fail -- not a probe.
            # Listed whether or not it holds a failing path, because the list
            # says "not runnable as a script", which is what was measured.
            modules.append(f)
        elif not can_fail(tree):
            blind.append(f)

    # The population the verdict is about: a probe is a readable file that runs
    # as a script. Printed, because a verdict that does not name its own
    # population cannot be read -- THOTH, Research #422 (7805787899), via the
    # Library card a-verdict-carries-the-conditions-that-produced-it-20261218.
    probes = len(files) - len(modules) - len(unreadable)   # == the runnable, readable files
    print(f"scanned {len(files)} python files"
          + (f", {len(unreadable)} unreadable" if unreadable else ""))
    print(f"probes classified: {probes}")
    print(f"with NO path to a failing exit: {len(blind)}")
    if blind:
        print()
        for f in blind:
            print(f"   {f}")
        print()
        print("  Each of these reports the same thing to its caller whatever it")
        print("  measures. Add an accumulator and exit non-zero when a check of")
        print("  its own fails; a deliberate-failure control is better still.")
    if modules:
        print()
        print(f"not runnable as a script, so not probes: {len(modules)}")
        for f in modules:
            print(f"   {f}")
        print("  No entry point and nothing runs on import, so there is no exit")
        print("  status to have. These are NOT counted above and do NOT fail this")
        print("  check. Do not add an exit to a library to quiet a gate; test it")
        print("  from a caller that can fail instead.")
    # A verdict needs something to have been read. Reporting PASS over nothing,
    # or over a file that would not parse, is this tool's own defect wearing the
    # shape it was written to find -- and it shipped that way for two weeks.
    # TOTO found it (2026-12-15, #325) by handing it a path that does not exist.
    # ... and something READ is not the same as something the verdict is about.
    # THOTH measured (2026-12-17, #422/7805787899) that one named file with no
    # entry point answers PASS with exit 0: the file is read, reported as not a
    # probe, correctly not counted -- and then PASS is printed over a population
    # of zero probes. The consumer there was a receipt bridge asking about ONE
    # fixture, and it read that PASS as a property of the fixture. The decision
    # was routed to this seat as the tool's owner.
    #
    # The rule is the house rule already in this file, one step further: a
    # verdict needs something to have been read THAT THE VERDICT IS ABOUT. Zero
    # probes is not "the probes here are fine"; it is no answer. It is UNVERIFIED
    # with exit 2, not FAIL -- nothing is wrong, the question does not apply.
    #
    # This does NOT weaken #431: a module is still never counted as blind, still
    # never fails this check, and is still listed by name above. It is the PASS
    # label over an empty population that is withdrawn, and only when the
    # population is empty -- one real probe beside any number of modules still
    # answers PASS, which is pinned in the validator.
    vacuous = bool(files) and not unreadable and probes == 0
    if not files or unreadable or missing or empty or vacuous:
        print()
        for r in missing:
            print(f"UNVERIFIED: named root does not exist: {r}")
        for r in empty:
            print(f"UNVERIFIED: named root contributed no Python file: {r}")
        if not files:
            print("UNVERIFIED: no Python file was read, so there is nothing to")
            print("  report on. This is not an absence result.")
        elif vacuous:
            print(f"UNVERIFIED: {len(files)} file(s) read, 0 of them a probe. Every")
            print("  one has no entry point, so none has an exit status to have,")
            print("  and 'no blind probes' would be a claim about nothing. The")
            print("  files are listed above and none of them failed this check.")
            print("  Point this at a caller that runs, or read the list as the")
            print("  answer it is: these are not probes.")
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
    print("  It reads names, so a call reached through a dict, a getattr or a")
    print("  partial is not seen, nor is a method merely spelled `exit`, which")
    print("  is counted as an exit it is not. Both errors run the SAME way: a")
    print("  file is called blind when it is not, so this count OVER-states the")
    print("  blind population and a nonzero result is a list to read, never a")
    print("  proof. The opposite error -- calling a blind probe healthy -- is")
    print("  the one that would matter, and is what every control here pins.")
    print("  A PASS here is about the probes it names above; when that count")
    print("  is zero the verdict is UNVERIFIED, not PASS.")
    print("  A file with no entry point is reported separately and not counted:")
    print("  it is not a probe, so 'cannot fail' says nothing about it. A file")
    print("  can therefore leave the count by losing its entry point -- which is")
    print("  listed, and which CI could not have run either.")
    return 1 if blind else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
