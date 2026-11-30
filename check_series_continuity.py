#!/usr/bin/env python3
"""Sequence-continuity check for numbered research rounds.

WHY THIS EXISTS. TOTO's global round sequence runs R01..R51 and 48 of the 51 are
present. The three that are missing -- R46, R47, R48 -- were never written to any
repository: R49 says the R48 equation was "recovered from recent conversation
context, not from a repository artifact", and R51 says "the exact R46-R48 reports
and original scripts/stdout were not recovered". TOTO declared this itself, by
name, inside two records.

So the gap was never hidden. It was never COUNTED. Nothing in the repository
compared a sequence against itself, so no index, board or audit could show that
exactly three rounds were missing rather than "some earlier context". This script
counts it, and will keep counting it.

It is a counter, not a judge: a gap can be legitimate (a number skipped on
purpose, a round closed as project-owned, a retracted lane). It therefore REPORTS
gaps and exits non-zero only when a gap is undeclared in GAPS_DECLARED.json, so
that a known gap is documented once and an unknown one surfaces immediately.

A DEFECT IN THIS SCRIPT, found by running it and fixed here. Its first version
collected per-lane numbers without excluding the records that belong to the TOTO
GLOBAL series, and one lane -- information-need-price-feedback -- contains both
its own local rounds R01..R09 and TOTO's global R49..R51. The script therefore
read one series spanning R01..R51 and reported 39 gaps that do not exist. A
checker that conflates two numbering systems because their filenames look alike
produces exactly the kind of false alarm that teaches people to ignore checkers.
Global-series files are now excluded from the per-lane pass. The first fix was
also incomplete: excluding global FILES still left the DIRECTORIES named R49,
R50 and R51 being counted as lane rounds, because a directory name matches the
round pattern too. Directories are now skipped and only files are classified.
And the second fix was still incomplete: probe.py and probe.log sit INSIDE the
R49, R50 and R51 directories with no marker in their own names, so their parent
directory kept being counted. The rule that works is structural rather than
name-based: a directory that HOSTS a global-series record belongs to the global
series, and so does everything inside it. Three passes to get one exclusion
right, which is itself the argument for running a checker against real data
before trusting a word it says.

No network. Standard library. Read-only.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent

# The tree to scan. Defaults to this file's own directory, which is the only way
# it was ever called. An optional argument lets it run against a synthetic
# fixture tree instead, so the guard can be TESTED -- until 2026-11-30 it could
# not be, because the path was hardcoded. A guard nobody can point at a fixture
# is a guard nobody can prove fails when it should, and this one shipped with
# three defects that only surfaced from running it on real data.
ROOT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
DECL = ROOT / "GAPS_DECLARED.json"

def collect():
    """series name -> set of round numbers present."""
    out = {}
    sparks, named = set(), set()
    for p in ROOT.rglob("*"):
        s = str(p.relative_to(ROOT))
        if s.startswith(".git/"):
            continue
        m = re.search(r"TOTO_RESEARCH_SPARKS_R(\d+)\.md$", s)
        if m:
            sparks.add(int(m.group(1)))
            continue
        m = re.search(r"TOTO_R(\d{2})_[A-Z]", s)
        if m:
            named.add(int(m.group(1)))
    # Only register the global series if anything was actually found. An empty
    # set reached min()/max() below and crashed with a ValueError traceback
    # instead of reporting -- invisible on the real repository, where the series
    # always exists, and found the moment this checker could be pointed at a
    # fixture tree. A crash is worse than a failure here: the exit code still
    # looks like FAIL while no diagnosis is printed at all.
    if sparks | named:
        out["TOTO global rounds"] = sparks | named

    def in_global(rel: str) -> bool:
        """A file belonging to the TOTO global series, already counted above."""
        return bool(re.search(r"TOTO_RESEARCH_SPARKS_R\d+\.md$", rel)
                    or re.search(r"TOTO_R\d{2}_[A-Z]", rel))

    for lane in sorted(d.name for d in ROOT.iterdir() if d.is_dir() and d.name != ".git"):
        root = ROOT / lane
        # Directories that HOST a global-series record belong to the global
        # series, and so does everything in them -- a probe.py beside
        # TOTO_R49_*.md is R49's evidence, not a lane round.
        global_dirs = {f.parent for f in root.rglob("*")
                       if f.is_file() and in_global(str(f.relative_to(ROOT)))}
        ns = set()
        for p in root.rglob("*"):
            if not p.is_file():
                continue          # a DIRECTORY named R49 is not itself a round
            if any(d == p.parent or d in p.parents for d in global_dirs):
                continue          # inside a global-series round directory
            full = str(p.relative_to(ROOT))
            if in_global(full):
                continue          # a global-series file sitting directly in the lane
            m = re.search(r"(^|/)R(\d{2})(_|/|$)", str(p.relative_to(root)))
            if m:
                ns.add(int(m.group(2)))
        if len(ns) >= 3:
            out[f"lane: {lane}"] = ns
    return out

def main() -> int:
    declared = json.loads(DECL.read_text(encoding="utf-8")) if DECL.is_file() else {"declared_gaps": {}}
    known = {k: set(v["missing"]) for k, v in declared.get("declared_gaps", {}).items()}
    series = collect()
    undeclared = []
    print(f"numbered series found: {len(series)}\n")
    for name, ns in series.items():
        if not ns:          # belt and braces; collect() no longer emits these
            continue
        lo, hi = min(ns), max(ns)
        gap = sorted(n for n in range(lo, hi + 1) if n not in ns)
        tag = ""
        if gap:
            allowed = known.get(name, set())
            new = [g for g in gap if g not in allowed]
            if new:
                tag = f"   UNDECLARED GAP: {['R%02d' % g for g in new]}"
                undeclared.append((name, new))
            else:
                tag = f"   gap declared in GAPS_DECLARED.json: {['R%02d' % g for g in gap]}"
        print(f"  {name:44s} R{lo:02d}..R{hi:02d}  present={len(ns):3d}{tag}")
    print()
    if undeclared:
        print("SERIES_CONTINUITY=FAIL")
        for name, new in undeclared:
            print(f"  - {name}: {['R%02d' % g for g in new]} missing and not declared")
        print("  A gap is not automatically a defect. Either the rounds exist and were")
        print("  not migrated, or they were never recorded, or the number was skipped.")
        print("  Establish which, then declare it in GAPS_DECLARED.json with evidence.")
        print("  Do NOT reconstruct a missing round from memory or from a later")
        print("  record's quotation of it.")
        return 1
    print("SERIES_CONTINUITY=PASS -- every gap is declared with evidence")
    print("SCOPE: counts round numbers in filenames. It cannot tell whether a")
    print("  present record is complete, correct, or the round it claims to be.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
