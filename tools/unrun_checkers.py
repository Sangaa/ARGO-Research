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
import ast
import io
import os
import re
import subprocess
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
    """`source` with comments and bare string expressions removed.

    A docstring and a `#` comment are prose: a record naming an orphan in either
    is describing it, not running it. Every other string survives, because that
    is where an invocation puts the path it runs.

    A bare string expression is found STRUCTURALLY, with `ast`, not by token
    shape. The token version this replaced missed two forms an external
    reviewer reproduced on 2026-12-17: a parenthesized docstring, which does
    not begin with a STRING token, and one written as two adjacent string
    literals, which is not followed by its statement end. Both left the prose
    searchable, so documenting an orphan hid it -- the exact defect the guard
    exists to prevent, one level down.

    A file that will not parse is returned UNCHANGED rather than silently
    emptied: an empty return would make every candidate look orphaned, which is
    a finding manufactured from a parse error.
    """
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return source

    # `ast` reports col_offset in UTF-8 BYTES within the line, while Python
    # slices strings by CHARACTER. Mixing the two shifts every span after a
    # non-ASCII character, and a shifted span deletes code that followed the
    # prose on the same line -- which an external reviewer reproduced on
    # 2026-12-17: 80 `e`-acutes in a docstring, then an invocation on the same
    # line, and the invocation vanished, producing a FALSE orphan. So the
    # removal is done entirely on bytes and decoded once at the end.
    raw = source.encode("utf-8")
    offsets = [0]
    for line in source.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line.encode("utf-8")))

    def span(node):
        start = offsets[node.lineno - 1] + node.col_offset
        end = offsets[node.end_lineno - 1] + node.end_col_offset
        return start, end

    cuts = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Expr):
            continue
        value = node.value
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            cuts.append(span(node))
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == tokenize.COMMENT:
                line = source.splitlines(keepends=True)[tok.start[0] - 1]
                start = offsets[tok.start[0] - 1] + len(
                    line[:tok.start[1]].encode("utf-8"))
                cuts.append((start, start + len(tok.string.encode("utf-8"))))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    if not cuts:
        return source
    out = []
    pos = 0
    for start, end in sorted(cuts):
        if start < pos:
            continue
        out.append(raw[pos:start])
        pos = end
    out.append(raw[pos:])
    return b"".join(out).decode("utf-8", errors="replace")


# NO COMMENT HANDLING LIVES HERE ANY MORE, and the reason is the most useful
# thing six rounds of external review produced.
#
# Deciding whether a `#` inside a `run:` scalar begins a comment requires
# implementing POSIX shell quoting AND YAML scalar semantics together. Four
# consecutive rounds each found another rule a version of that got wrong --
# quote state reset per line, backslash escapes ignored, YAML's own quotes read
# as the shell's, YAML escape decoding -- and EVERY ONE of them cut a real
# invocation and invented an orphan. `shlex` fixed the quoting and immediately
# failed on `echo foo#bar`, where the shell has no comment at all. Narrowing to
# "a line whose first non-space character is `#`" then still cut the
# continuation line of a multi-line quoted argument.
#
# Each repair was correct and none of them converged, because the question
# itself is a shell emulator. So the question is withdrawn: this tool now
# removes NOTHING from a command. It cannot cut an invocation, so it cannot
# invent an orphan from a comment.
#
# WHAT THAT GIVES UP, stated plainly rather than buried: a checker named ONLY
# in a comment inside a `run:` block reads as wired, so documenting an unwired
# checker there hides it. That was finding 6 of this review and it is
# deliberately re-admitted as a declared limitation. It is the conservative
# direction this tool declares everywhere -- it under-reports orphans and never
# invents one -- and the mitigation is that such a name must ALSO be absent
# from every tracked `.py` before it counts as reachable. A narrow limitation a
# reviewer can read in one sentence beats an emulator nobody can finish.


def run_scalars(text):
    """Only the contents of each `run:` scalar, with YAML boundaries kept.

    The regex this replaced swallowed every indented line after a `run:` key,
    so a sibling `- name: TODO wire beta_arms.py` was read as part of the
    command: a candidate named ONLY in a step's name reported `in CI: YES`.

    Two forms were added after a second review round, each reproduced first.
    A block scalar (`|`, `>`) ends at the first non-blank line indented no
    further than its own key. A QUOTED scalar may fold across lines, and taking
    only its first physical line invented an orphan for a workflow that is
    perfectly valid. Shell comments are then removed, because a comment in a
    command is prose and prose is not reachability.
    """
    found = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        match = re.match(r"^(\s*)(?:-\s+)?run:[ \t]*(.*)$", line)
        if not match:
            i += 1
            continue
        # The column of the `run:` KEY, not of the list dash. When `run` is a
        # step's FIRST key the step's sibling keys sit two columns deeper than
        # the dash, so measuring from the dash swallowed them and a candidate
        # named only in a sibling `name:` read as wired -- the same hidden
        # orphan the docstring above records, returned in the plain form by
        # the round-eight fold repair. Found by SEMER on 2026-12-17 reviewing
        # #492 (her W1), reproduced here before repair, and her W2 shows the
        # block-scalar form was wrong on main before that round too. Both are
        # in the HIDING direction, which this tool accepts only for comments.
        indent = line.index("run:")
        inline = match.group(2).strip()
        i += 1
        if inline and inline[0] not in "|>":
            piece = [inline]
            # A scalar folds across lines whether or not it is quoted. The
            # quoted form was repaired at round two; an external reviewer then
            # reproduced the PLAIN form at round eight, where `run: python3`
            # with a more-indented continuation folds to one command and only
            # the first word was recorded -- another invented orphan. A quoted
            # scalar additionally stops at its closing quote.
            closing = inline[0] if inline[0] in "'\"" else None
            if closing and len(inline) > 1 and inline.endswith(closing):
                closing = "DONE"
            if closing != "DONE":
                while i < len(lines):
                    nxt = lines[i]
                    if nxt.strip() and len(nxt) - len(nxt.lstrip()) <= indent:
                        break
                    piece.append(nxt)
                    i += 1
                    if closing and piece[-1].rstrip().endswith(closing):
                        break
            found.append(" ".join(p.strip() for p in piece))
            continue
        block = []
        while i < len(lines):
            nxt = lines[i]
            if nxt.strip() and len(nxt) - len(nxt.lstrip()) <= indent:
                break
            block.append(nxt)
            i += 1
        found.append("\n".join(block))
    # Each scalar is stripped ON ITS OWN. Joining first and stripping once
    # would carry one step's open quote into the next, which is the same
    # class of error as resetting it every line, in the other direction.
    return "\n".join(found)


def tracked_files(root, pattern):
    """The repository's tracked files matching `pattern`, or None if Git cannot say.

    This tool's reference population is the TRACKED tree, because that is what
    another checkout of the same commit would see. Walking the directory counts
    an untracked scratch file as an invoker: an external reviewer reproduced
    that on 2026-12-17, where one ignored `scratch.py` naming a candidate
    turned ORPHANED into CLEAN. A local file must not be able to hide a
    repository orphan.
    """
    try:
        proc = subprocess.run(["git", "-C", root, "ls-files", "-z", pattern],
                              capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return [p for p in proc.stdout.split("\0") if p]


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

    # The TRACKED inventory comes first, because BOTH populations are drawn
    # from it. An earlier revision took candidates from os.listdir and
    # references from Git, and an external reviewer reproduced the asymmetry on
    # 2026-12-17: one untracked tools/scratch_arms.py became a candidate that
    # nothing could reference, so a local experiment manufactured an orphan and
    # two identical tracked trees disagreed. One source, or the two populations
    # are not comparable.
    tracked = tracked_files(root, "*.py")
    if tracked is None:
        return refuse("Git could not list the tracked files under %s, so "
                      "neither population could be formed. This tool measures "
                      "the TRACKED tree on purpose: a directory walk would let "
                      "an untracked scratch file both hide an orphan and "
                      "invent one." % root)

    # 1. Candidates: TRACKED files ANYWHERE UNDER tools/ whose NAME marks them
    #    a self-check.
    #
    #    The rule was `os.path.dirname(rel) == "tools"` -- exactly one level --
    #    until 2026-12-18, when reviewing HERMUZ's #655 found
    #    `tools/engine_link1/run_engine_validate.py`: a real tool validator,
    #    tracked, named `*_validate.py`, named nowhere in any workflow, and
    #    invisible to this census because its tool has its own directory. The
    #    census answered `CLEAN over the 33 candidate(s) scanned` and that file
    #    was not among the 33. One file at that tree -- but the rule, not the
    #    count, was the defect: every future tool that earns a directory would
    #    have left the population silently.
    #
    #    The depth is widened; the BOUNDARY is not. A `*_validate.py` outside
    #    `tools/` stays out, and that exclusion is deliberate: 21 tracked files
    #    at that tree match the name under `<lane>/reviews/`, and they are
    #    one-off review certificates reproduced by hand inside a review, never
    #    standing gates. Counting them as orphans would report 21 defects where
    #    there are none.
    #
    #    The real path is carried, not just the basename, because self-exclusion
    #    below compares against it: keyed by basename alone, a candidate one
    #    level down would be looked for at `tools/<name>`, miss itself, and
    #    count its OWN file as the thing that runs it.
    cand_pairs = sorted(
        (os.path.basename(rel), rel) for rel in tracked
        if (rel.split("/")[0] == "tools" and rel.count("/") >= 1
            and CHECKER_NAME.search(rel)))
    candidates = [base for base, _ in cand_pairs]
    if not candidates:
        return refuse("No tracked candidate checkers found under tools/. "
                      "Either the naming convention moved or this check "
                      "stopped looking where they live.")
    # Reachability is measured by NAME, so two candidates sharing a basename
    # cannot be told apart: a reference to the name would be credited to both,
    # and an orphan could hide behind its namesake. Refuse rather than
    # mis-attribute.
    seen = {}
    for base, rel in cand_pairs:
        seen.setdefault(base, []).append(rel)
    clashes = sorted(k for k, v in seen.items() if len(v) > 1)
    if clashes:
        return refuse("Two tracked candidates share a basename, and this "
                      "census matches references by name, so neither could be "
                      "attributed: %s. Rename one, or this check would credit "
                      "one file's wiring to the other."
                      % "; ".join("%s -> %s" % (k, ", ".join(seen[k]))
                                  for k in clashes))
    cand_path = dict(cand_pairs)

    # 2. Workflow steps. A workflow that parses to no `run:` step is a refusal,
    #    not an empty set: an empty set would make every candidate an orphan.
    wf_dir = os.path.join(root, WORKFLOW_DIR)
    if not os.path.isdir(wf_dir):
        return refuse("No %s directory, so no step could be read." % WORKFLOW_DIR)
    # From the INDEX, for the same reason as both Python populations: an
    # untracked workflow could otherwise wire a checker for one checkout only,
    # which an external reviewer reproduced on 2026-12-17 as a hidden orphan.
    wf_tracked = []
    for pattern in ("*.yml", "*.yaml"):
        found_wf = tracked_files(root, os.path.join(WORKFLOW_DIR, pattern))
        if found_wf is None:
            return refuse("Git could not list the tracked workflows under %s."
                          % root)
        wf_tracked.extend(found_wf)
    wf_files = sorted(set(wf_tracked))
    if not wf_files:
        return refuse("%s holds no tracked .yml/.yaml file." % WORKFLOW_DIR)
    run_text = []
    for f in wf_files:
        path = os.path.join(root, f)
        if not os.path.isfile(path):
            return refuse("Git lists workflow %s as tracked but it is not on "
                          "disk, so the steps it names could not be read. An "
                          "incomplete checkout manufactures orphans." % f)
        try:
            text = read(path)
        except (OSError, UnicodeDecodeError) as exc:
            return refuse("Workflow %s could not be read: %s" % (f, exc))
        run_text.append(run_scalars(text))
    joined = "\n".join(run_text)
    if not joined.strip():
        return refuse("Workflows were read but no `run:` step was parsed, so "
                      "every candidate would look orphaned for the wrong "
                      "reason.")

    # 3. Everything else that could invoke a candidate by name.
    sources = {}
    for rel in tracked:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            return refuse("Git lists %s as tracked but it is not on disk "
                          "(sparse checkout, or an unstaged deletion). The "
                          "reference population would be incomplete, and an "
                          "incomplete population manufactures orphans: a file "
                          "that cannot be read cannot be shown not to invoke "
                          "anything." % rel)
        try:
            sources[rel] = code_only(read(path))
        except (OSError, UnicodeDecodeError) as exc:
            return refuse("%s could not be read: %s" % (rel, exc))
    if not sources:
        return refuse("Git listed no tracked .py file under %s." % root)

    orphans = []
    rows = []
    for c in candidates:
        # A plain substring search makes one name match inside a longer one:
        # with `alpha_validate.py` and `not_alpha_validate.py` present, wiring
        # only the longer reported BOTH as `in CI: YES`, so wiring a different
        # checker hid a real orphan. An external reviewer reproduced that on
        # 2026-12-17. A match must therefore begin and end at a filename
        # boundary.
        name = re.compile(r"(?<![A-Za-z0-9_.\-])" + re.escape(c)
                          + r"(?![A-Za-z0-9_])")
        in_ci = bool(name.search(joined))
        self_rel = cand_path[c]
        invokers = sorted(k for k, v in sources.items()
                          if k != self_rel and name.search(v))
        if not in_ci and not invokers:
            orphans.append(c)
        rows.append((c, in_ci, invokers))

    print("Checkers under tools/ (any depth) that nothing would run")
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
            # The real path, not "tools/" + name: since 2026-12-18 a candidate
            # may sit one level down, and naming it at the wrong path sends a
            # reader to a file that is not there.
            print("  %s is named by no workflow step and referenced by "
                  "no other .py" % cand_path[c])
        print("SCOPE: reachability by NAME over %d candidate(s), %d workflow "
              "file(s) and %d .py file(s) under the named root. Python "
              "comments and docstrings are removed before the name is looked "
              "for; text inside a workflow `run:` scalar is NOT, so a checker "
              "named only in a shell comment there reads as wired. A surviving "
              "reference is not proof the caller executes it."
              % (len(candidates), len(wf_files), len(sources)))
        return 1
    print("RESULT=CLEAN over the %d candidate(s) scanned." % len(candidates))
    print("SCOPE: reachability by NAME only, over %d workflow file(s) and %d "
          ".py file(s) under the named root. Python comments and docstrings "
          "are removed before the name is looked for; text inside a workflow "
          "`run:` scalar is NOT, so a checker named only in a shell comment "
          "there reads as wired. CLEAN means every candidate is named "
          "somewhere, NOT that the step runs it, that the caller reaches it, "
          "or that the checker is correct."
          % (len(wf_files), len(sources)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
