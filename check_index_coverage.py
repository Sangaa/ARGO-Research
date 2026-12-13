#!/usr/bin/env python3
"""
Fail when a top-level directory holding content is pointed at by no index.

WHY THIS EXISTS. On 2026-11-28 a byte-identical copy of a private source note,
carrying a personal interpretation attributed to the repository owner, sat
published in `voynich-geometry/` for about nine hours. The directory was
referenced by no root index while it was there, which is part of why nobody
noticed. A route-level inventory built from the indexes -- as
cross-lane-evidence-warrants R02's coverage table is -- structurally cannot see
a directory no index names.

So this is not a tidiness check. An unindexed directory is the shape in which a
record goes unread, and the records most often left out of a lane table are
precisely the small ones about withdrawal and redaction, where being unfindable
does the most damage.

WHAT IT CHECKS. Every top-level directory that contains at least one file must
be named in at least one of the indexes listed in INDEXES. Second-level folders
must likewise be named by the root indexes or by their own parent README -- the
same failure one level down, which a top-level census cannot see. Naming is a plain
substring match on the directory name, which is deliberately generous: the point
is to catch a directory NOTHING points at, not to police link syntax.

WHAT IT DOES NOT CHECK. It cannot tell whether an index entry is accurate,
current, or describes what the directory actually holds. A directory can be
named by an index and still be wrong, stale or misfiled. It also says nothing
about the contents of any record. Presence in an index is necessary, not
sufficient.

Generated directories (`__pycache__` and friends, listed in GENERATED) are
skipped at both levels: they are build output, not records.

EXIT 0 = every content-bearing directory, at top level and one level down, is
         named by some index.
EXIT 1 = at least one is named by none.

Reads the working tree with -z so Arabic and other non-ASCII paths are handled.
An earlier version of this probe used `--name-only` without -z; Git C-quoted the
Arabic tadabbur path, it matched nothing, and the probe produced a false finding
that the lane was unindexed. Any scan over this repository must use -z.
"""
import re, subprocess, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent

# Indexes a reader could plausibly navigate from. Add to this list rather than
# narrowing the rule.
INDEXES = [
    "README.md",
    "RESEARCH_STATUS_BOARD.md",
    "living-library/README.md",
]

# Directories that hold GENERATED output, not records. They are skipped at both
# levels, because an index entry for them would be meaningless and a failure on
# them would be a false alarm.
#
# Found the hard way. On 2026-11-30 this check failed on main with
# `tests/__pycache__ (1 files)` -- created by the act of running the repository's
# own tests. So the check would have failed for every seat who ran them, on
# nothing but a bytecode cache. A guard that cries wolf is a guard somebody
# switches off, which is the same reasoning that kept the depth-2 rule advisory
# until its real debt was cleared.
GENERATED = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
             ".ipynb_checkpoints", "node_modules", ".venv", "venv", "__MACOSX"}

def main():
    index_text = ""
    present = []
    for rel in INDEXES:
        p = HERE / rel
        if p.is_file():
            index_text += "\n" + p.read_text(encoding="utf-8", errors="replace")
            present.append(rel)
    if not present:
        print("FAIL: no index file found; cannot evaluate coverage")
        return 1

    dirs = sorted(d.name for d in HERE.iterdir()
                  if d.is_dir() and not d.name.startswith(".")
                  and d.name not in GENERATED)

    unindexed, empty = [], []
    for d in dirs:
        files = [f for f in (HERE / d).rglob("*") if f.is_file()]
        if not files:
            empty.append(d)
            continue
        if d not in index_text:
            unindexed.append((d, len(files)))

    print(f"indexes read            : {', '.join(present)}")
    print(f"top-level directories   : {len(dirs)}")
    print(f"empty (not required)    : {len(empty)}" + (f"  {empty}" if empty else ""))
    print(f"content-bearing         : {len(dirs) - len(empty)}")
    print(f"named by no index       : {len(unindexed)}")
    print()

    # Advisory, not a failure: named by SOME index but absent from the root map.
    # The root README is the map a first-time reader opens, so a record that is
    # only reachable from a status board is reachable, but less so.
    # The advisory asks a navigation question -- can a first-time reader REACH
    # this folder from the map they open -- so here a bare prose mention does
    # not count; it must be a markdown link target.
    #
    # Found the hard way. The #147 review reported voynich-geometry absent from
    # the root README, which was true when measured. The same change then added
    # a README paragraph explaining this checker, and that paragraph NAMES
    # voynich-geometry in prose -- so a substring test silently started calling
    # it indexed. A check whose own documentation can satisfy it is measuring
    # the wrong thing.
    root = (HERE / "README.md").read_text(encoding="utf-8", errors="replace") \
        if (HERE / "README.md").is_file() else ""

    def linked_from_root(d: str) -> bool:
        return bool(re.search(r"\]\(\.?/?" + re.escape(d) + r"(/[^)]*)?\)", root))

    off_root = [d for d in dirs
                if d not in empty and d in index_text and not linked_from_root(d)]
    if off_root:
        print("ADVISORY -- named by an index but absent from the root README:")
        for d in off_root:
            print(f"  ~ {d}")
        print("  Reachable, but not from the map a first-time reader opens.")
        print()

    # Second level. Both this check's original version and THOTH's 2026-11-29
    # current-tree census enumerate TOP-LEVEL directories only, so a sub-study
    # folder that no index names is invisible to both. It is the same failure
    # one level down, and it is not hypothetical: R03's preregistered case set
    # pins a source inside one of these folders, so a reader cannot navigate to
    # a record that frozen research depends on.
    #
    # Promoted from advisory to a hard failure on 2026-11-29, once the nine
    # folders it first reported were actually indexed -- the eleven
    # adaptive-diagnostics F-studies, which the parent README described in prose
    # but never linked, and pascal-singmaster/toto-sparks, eight TOTO rounds
    # with certificates that no index reached. A rule introduced on top of
    # existing debt only gets switched off, so the debt was cleared first and
    # then the rule was made to bite.
    deep = []
    for d in dirs:
        if d in empty:
            continue
        parent_readme = ""
        pr = HERE / d / "README.md"
        if pr.is_file():
            parent_readme = pr.read_text(encoding="utf-8", errors="replace")
        for sub in sorted(x for x in (HERE / d).iterdir() if x.is_dir()):
            if sub.name in GENERATED or sub.name.startswith("."):
                continue
            if not any(f.is_file() for f in sub.rglob("*")):
                continue
            rel = f"{d}/{sub.name}"
            if sub.name in parent_readme or sub.name in index_text or rel in index_text:
                continue
            deep.append((rel, len([f for f in sub.rglob("*") if f.is_file()])))
    if unindexed or deep:
        if unindexed:
            print("FAIL -- these top-level directories hold files and are named")
            print("        by no index:")
            for d, n in unindexed:
                print(f"  - {d}  ({n} files)")
            print()
        if deep:
            print("FAIL -- these second-level folders hold files and are named by")
            print("        no index, nor by their own parent README:")
            for rel, n in deep:
                print(f"  - {rel}  ({n} files)")
            print()
        print("Add each to an index, or say in its own README why it is")
        print("deliberately unlisted. Do not satisfy this check by deleting a")
        print("record: a withdrawal record is exactly what must stay findable.")
        print("INDEX_COVERAGE=FAIL")
        return 1

    print("INDEX_COVERAGE=PASS -- every content-bearing directory is named by an index")
    print()
    print("SCOPE: presence in an index only. It cannot tell whether an entry is")
    print("  accurate, current, or describes what the directory holds, and it")
    print("  reads no record's contents.")
    return 0

sys.exit(main())
