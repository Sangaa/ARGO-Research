#!/usr/bin/env python3
"""
A checker that nothing runs is the same as no checker.

WHY THIS EXISTS. On 2026-12-17 the workflow was repaired because "seven
validators existed and never ran, two of them for days" (#480), and the repair
counted the population with a `*_validate.py` glob. Measured against the tree
that repair produced, two files in `tools/` are still run by nothing at all:
`check_unfailable_validate_scope_arm.py` (4 arms, all as predicted) and
`review_provenance_declared_arms.py` (10 guards, RESULT=ALL_LOAD_BEARING).
Both work. Neither is named by any workflow step, and no other file in the
repository invokes either. They missed the glob because of how they are named,
not because of what they do -- which is the same shape as the provenance error
#480 records against itself: a population defined by a pattern, reported as if
it were defined by the job.

THE QUESTION THIS ANSWERS, narrowly, because a parser can answer it: for each
file in `tools/` whose NAME marks it as a self-check, is there anything in the
repository that would cause it to run -- a workflow step that names it, or
another tracked `.py` that references it by name? If neither, it is orphaned:
it can be green forever and nobody would learn anything from that.

PROSE IS NOT REACHABILITY, and this rule was bought the hard way. The first
revision of this file counted any occurrence of a candidate's name in any `.py`
as a reference. Run against its own change it reported "ORPHANED (1 of 22)" and
dropped BOTH real orphans -- because the paragraph above names them, and a
record that merely mentions an orphan was being read as something that runs it.
The detector erased its own finding by documenting it. So a reference now counts
only if it survives the removal of comments and of bare string expressions
(docstrings). An invocation names its target in an argument string, which
survives; a record names it in prose, which does not.

WHAT IT IS NOT. It cannot tell whether a surviving reference actually executes
the checker, only that the name occurs somewhere a comment and a docstring are
not. It says nothing about whether a checker is correct, whether its arms
discriminate, or whether a workflow step is reachable. It judges reachability by
name, nothing more.

REFUSAL IS NOT A PASS. If no root is given, if the root does not exist, if no
workflow file was read, if a workflow was read but no `run:` step was parsed,
if a file cannot be read, or if the candidate population is empty, this exits 2
and says UNVERIFIED. A verdict here requires that something was actually read.

    python3 -I tools/unrun_checkers.py <repo-root>

Exit 0 = every candidate is reachable.  1 = at least one orphan.  2 = UNVERIFIED.
"""
import io
import os
import re
import sys
import tokenize

CHECKER_NAME = re.compile(r"(_validate(_[a-z0-9_]+)?|_arms?)\.py$")
WORKFLOW_DIR = os.path.join(".github", "workflows")
SKIP_DIRS = {"__pycache__", ".git", ".github"}


def refuse(reason):
    print("RESULT=UNVERIFIED")
    print("  " + reason)
    print("  Nothing was measured, so this is not a pass.")
    return 2


def read(path):
    with open(path, "r", encoding="utf-8", errors="strict") as fh:
        return fh.read()


def code_only(source):
    """`source` with comments and bare string expressions (docstrings) removed.

    A docstring and a `#` comment are prose: a record naming an orphan in either
    is describing it, not running it. Every other string survives, because that
    is where an invocation puts the path it runs.

    A bare string expression is recognised structurally: a STRING token that
    begins a statement and is immediately followed by its end. That is what a
    docstring is, and no argument string can take that position.

    A file that will not tokenise is returned UNCHANGED rather than silently
    emptied -- an empty return would make every candidate look orphaned, which
    is a finding manufactured from a parse error.
    """
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return source
    kept = []
    starts_statement = True
    for i, tok in enumerate(toks):
        if tok.type == tokenize.COMMENT:
            continue
        if tok.type == tokenize.STRING and starts_statement:
            nxt = None
            for later in toks[i + 1:]:
                if later.type not in (tokenize.NL, tokenize.COMMENT):
                    nxt = later
                    break
            if nxt is not None and nxt.type in (tokenize.NEWLINE,
                                                tokenize.ENDMARKER):
                starts_statement = False
                continue
        if tok.type in (tokenize.NEWLINE, tokenize.NL, tokenize.INDENT,
                        tokenize.DEDENT, tokenize.ENCODING):
            starts_statement = True
        elif tok.type != tokenize.COMMENT:
            starts_statement = False
        kept.append(tok.string)
    return "\n".join(kept)


def main(argv):
    if len(argv) != 2:
        return refuse("No repository root given. This tool does not default to "
                      "the working directory: a root nobody named is a root "
                      "nobody checked.")
    root = argv[1]
    if not os.path.isdir(root):
        return refuse("Named root is not a directory: %s" % root)

    tools_dir = os.path.join(root, "tools")
    if not os.path.isdir(tools_dir):
        return refuse("No tools/ directory under %s, so the candidate "
                      "population could not be formed." % root)

    # 1. Candidates: files in tools/ whose NAME marks them as a self-check.
    try:
        candidates = sorted(f for f in os.listdir(tools_dir)
                            if f.endswith(".py") and CHECKER_NAME.search(f))
    except OSError as exc:
        return refuse("tools/ could not be listed: %s" % exc)
    if not candidates:
        return refuse("No candidate checkers found in tools/. Either the "
                      "naming convention moved or this check stopped looking "
                      "where they live.")

    # 2. Workflow steps. A workflow that parses to no `run:` step is a refusal,
    #    not an empty set: an empty set would make every candidate an orphan.
    wf_dir = os.path.join(root, WORKFLOW_DIR)
    if not os.path.isdir(wf_dir):
        return refuse("No %s directory, so no step could be read." % WORKFLOW_DIR)
    wf_files = sorted(f for f in os.listdir(wf_dir)
                      if f.endswith(".yml") or f.endswith(".yaml"))
    if not wf_files:
        return refuse("%s holds no .yml/.yaml file." % WORKFLOW_DIR)
    run_text = []
    for f in wf_files:
        try:
            text = read(os.path.join(wf_dir, f))
        except (OSError, UnicodeDecodeError) as exc:
            return refuse("Workflow %s could not be read: %s" % (f, exc))
        run_text.extend(re.findall(r"run:\s*\|?(.*)", text))
        run_text.extend(re.findall(r"run:[^\n]*\n(?:[ \t]+[^\n]*\n)*", text))
    joined = "\n".join(run_text)
    if not joined.strip():
        return refuse("Workflows were read but no `run:` step was parsed, so "
                      "every candidate would look orphaned for the wrong "
                      "reason.")

    # 3. Everything else that could invoke a candidate by name.
    sources = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if not name.endswith(".py"):
                continue
            path = os.path.join(dirpath, name)
            try:
                sources[os.path.relpath(path, root)] = code_only(read(path))
            except (OSError, UnicodeDecodeError) as exc:
                return refuse("%s could not be read: %s"
                              % (os.path.relpath(path, root), exc))
    if not sources:
        return refuse("No .py file was read under %s." % root)

    orphans = []
    rows = []
    for c in candidates:
        in_ci = c in joined
        self_rel = os.path.join("tools", c)
        invokers = sorted(k for k, v in sources.items()
                          if k != self_rel and c in v)
        if not in_ci and not invokers:
            orphans.append(c)
        rows.append((c, in_ci, invokers))

    print("Checkers in tools/ that nothing would run")
    print("root: %s" % root)
    print("workflows read: %d | .py files read: %d | candidates: %d"
          % (len(wf_files), len(sources), len(candidates)))
    print()
    print("%-48s %-7s %s" % ("candidate", "in CI", "referenced by"))
    for c, in_ci, invokers in rows:
        print("%-48s %-7s %s" % (c, "YES" if in_ci else "no",
                                 ", ".join(invokers) if invokers else "-"))
    print()
    if orphans:
        print("RESULT=ORPHANED (%d of %d)" % (len(orphans), len(candidates)))
        for c in orphans:
            print("  tools/%s is named by no workflow step and referenced by "
                  "no other .py" % c)
        print("SCOPE: reachability by NAME over %d candidate(s), %d workflow "
              "file(s) and %d .py file(s) under the named root, with comments "
              "and docstrings removed before the name was looked for. A "
              "surviving reference is not proof the caller executes it."
              % (len(candidates), len(wf_files), len(sources)))
        return 1
    print("RESULT=CLEAN over the %d candidate(s) scanned." % len(candidates))
    print("SCOPE: reachability by NAME only, over %d workflow file(s) and %d "
          ".py file(s) under the named root, with comments and docstrings "
          "removed before the name was looked for. CLEAN means every candidate "
          "is named somewhere executable, NOT that the step runs it, that the "
          "caller reaches it, or that the checker is correct."
          % (len(wf_files), len(sources)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
