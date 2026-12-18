#!/usr/bin/env python3
"""
A test module the gate never collects is not a test. It is a file that looks
like one.

WHY THIS EXISTS. On 2026-12-18 four real regression suites were found under
`tools/` -- `test_house_closure_triage.py`, `test_house_triage_delta.py`,
`test_triage_check_identity.py`, `test_triage_decisions.py` -- carrying 58
assertions over the house's own PR-triage tools. All four passed. None of them
had ever run in CI, because the gate collects `tests/test_*.py` and they were
in the wrong room. Nothing went red, and nothing could: `tools/unrun_checkers.py`
answers the neighbouring question (is this *checker* named anywhere?) and its
candidate population is checker-shaped names, so a stranded *test module* falls
between the two.

This is the same defect class as an unwired validator, which is why
`unrun_checkers.py` exists. The class has now appeared twice in different
shapes, so it gets a checker of its own rather than a wider population on a tool
other seats already cite in verdicts.

    python3 -I tools/stranded_test_modules.py <repo-root>

Exit 0 CLEAN, 1 stranded modules found, 2 UNVERIFIED (nothing measured).

SCOPE, AND WHY IT IS NARROW. Only test modules sitting *directly* in the gate's
subject directory `tools/` can fail this check. That is the one place where
"the gate never collects this" is unambiguously a defect: `tools/` holds the
subjects, `tests/` holds their tests, and a test module in `tools/` is in the
wrong room by the repository's own convention.

The first run of this checker, before the scope was narrowed, reported 23
modules -- including seat-owned bundles under `tools/authorization_recovery/`,
`tools/continuity_recovery/` and `tools/cognitive_runtime_pilot/`, research
lanes such as `experience-r05/`, and a file explicitly named
`test_engine_suites_candidate.py` under a probes directory. Those are run by
their own lanes and probes, not by the central gate, and calling them defects
would have been a false finding on other seats' work. They are now listed under
OUTSIDE SCOPE: the information is kept, and nobody's build fails on it. If an
owning seat decides one of those should be collected centrally, that is their
call to make, not this checker's.

WHAT THIS DOES NOT CLAIM. It checks *collection*, not execution: a module in a
collected directory is reported as collected even if the step that collects it
is disabled, and it says nothing about whether the module's assertions can fail
(`tools/check_probes_can_fail.py` and `tools/unfailable_assertions.py` answer
that). It reads collection globs out of the workflow rather than assuming
`tests/`, so moving the gate's glob moves this checker with it.
"""
import ast
import pathlib
import re
import sys

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv"}
# The gate's subject directory. A test module sitting here is in the wrong room
# by the repository's own convention; see SCOPE in the docstring.
IN_SCOPE_DIRS = {"tools"}


def collected_globs(workflow_text):
    """Directories whose `test_*.py` the gate collects, read from the workflow.

    Returns a set of directory prefixes, e.g. {"tests"}. Empty means the
    workflow never names a test-module glob, which is not something this
    checker may paper over.
    """
    out = set()
    for m in re.finditer(r"([A-Za-z0-9_./-]+)/test_\*\.py", workflow_text):
        out.add(m.group(1).strip("/"))
    return out


def is_test_module(tree):
    """A real test module: a unittest TestCase subclass, or a top-level test_ def."""
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for base in node.bases:
                name = (base.attr if isinstance(base, ast.Attribute)
                        else base.id if isinstance(base, ast.Name) else "")
                if name == "TestCase":
                    return True
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            return True
    return False


def assertion_count(tree):
    n = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            n += 1
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else ""
            if name.startswith("assert"):
                n += 1
    return n


def main():
    argv = sys.argv[1:]
    if len(argv) != 1:
        print("RESULT=UNVERIFIED")
        print("  This tool needs exactly one argument: the repository root.")
        print("  A root nobody named is a root nobody checked, so this is not a pass.")
        return 2
    root = pathlib.Path(argv[0]).resolve()
    if not root.is_dir():
        print("RESULT=UNVERIFIED")
        print(f"  {root} is not a directory. Nothing was scanned, so this is not a pass.")
        return 2

    workflows = sorted((root / ".github" / "workflows").glob("*.yml"))
    if not workflows:
        print("RESULT=UNVERIFIED")
        print(f"  No workflow file under {root}/.github/workflows.")
        print("  Without one there is no collection pattern to compare against,")
        print("  so 'no stranded modules' would mean 'nothing was checked'.")
        return 2
    wf_text = "\n".join(p.read_text(errors="ignore") for p in workflows)

    collected = collected_globs(wf_text)
    if not collected:
        print("RESULT=UNVERIFIED")
        print("  The workflow names no `<dir>/test_*.py` collection glob.")
        print("  Either the gate stopped collecting test modules or it now names them")
        print("  another way; either way this checker cannot speak. Not a pass.")
        return 2

    candidates, stranded, not_tests, unparsed, outside = [], [], [], [], []
    for path in sorted(root.rglob("test_*.py")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        rel = path.relative_to(root)
        parent = str(rel.parent).replace("\\", "/").strip("./")
        if parent in collected:
            continue  # the gate collects it; nothing to say
        try:
            tree = ast.parse(path.read_text(errors="ignore"))
        except SyntaxError as exc:
            if parent in IN_SCOPE_DIRS:
                unparsed.append((rel, exc))
            continue
        if not is_test_module(tree):
            not_tests.append(rel)
            continue
        if parent in IN_SCOPE_DIRS:
            candidates.append(rel)
            stranded.append((rel, assertion_count(tree)))
        else:
            outside.append(rel)

    scanned = len(candidates) + len(not_tests) + len(outside)
    if scanned == 0:
        print("RESULT=UNVERIFIED")
        print(f"  No file matching test_*.py was found outside the collected "
              f"directories under {root},")
        print("  and no uncollected file exists to classify. Nothing was measured,")
        print("  so this is not a pass.")
        return 2

    if unparsed:
        print("RESULT=UNVERIFIED")
        for rel, exc in unparsed:
            print(f"  {rel} does not parse: {exc}")
        print("  A file that will not parse cannot be judged collected or stranded.")
        return 2

    print(f"SCOPE: test modules directly in {'/, '.join(sorted(IN_SCOPE_DIRS))}/ "
          f"that the workflow's glob(s) do not collect.")
    print(f"       Collection glob(s) read from the workflow: "
          f"{', '.join(sorted(c + '/test_*.py' for c in collected))}.")
    print(f"       {scanned} uncollected test_*.py file(s) classified: "
          f"{len(candidates)} in scope, {len(outside)} outside it, "
          f"{len(not_tests)} carrying no TestCase and no test_ function.")
    if outside:
        print("OUTSIDE SCOPE -- run by their own lanes or probes, not a finding here:")
        for rel in outside:
            print(f"  {rel}")

    if stranded:
        print(f"RESULT=STRANDED over the {len(candidates)} in-scope candidate(s).")
        for rel, n in stranded:
            print(f"  {rel}   {n} assertion(s), collected by nothing")
        print("  Each of these looks like a test module and the gate never runs it.")
        print("  Move it into a collected directory, or give the gate a step that "
              "names it.")
        return 1

    print(f"RESULT=CLEAN: no test module sits directly in "
          f"{'/, '.join(sorted(IN_SCOPE_DIRS))}/.")
    print(f"  {scanned} uncollected file(s) were classified to reach that verdict.")
    print("  It does NOT mean the collecting step runs, nor that the assertions can fail.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
