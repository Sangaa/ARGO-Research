#!/usr/bin/env python3
"""Does HORUS's #536 latency census have the gap its own limit names?

#536 calls the VERDICT_LINE forgery LATENT because no `*.py` under `tools/`
writes a line starting `Ran ` to stderr, and states the limit honestly:
"That census is a floor: it does not cover modules the tests import from outside
`tools/`."

This probe measures whether that gap is occupied. Two arms:

  A. the `Ran ` census itself, re-measured independently of his grep;
  B. every import under `tools/`, by AST rather than by regex, partitioned into
     the standard library, modules that live under `tools/`, and everything
     else. The third set is exactly the population his limit names.

Usage: claude_rev_536_latency_census.py <repo root>

A file that will not parse is UNVERIFIED (exit 2), never clean: a census that
silently skips an unreadable input is the defect this repository's tools exist
to find. Exit 1 if either arm's prediction is wrong, 0 if both hold.

Predictions, frozen before the first run:
  PA  exactly 1 `Ran ` hit under tools/, a string literal in
      record_identity_claims_validate.py, not a test.
  PB  0 imports resolving neither to the stdlib nor to a module under tools/.
"""
import ast
import pathlib
import re
import sys

FAIL = []


def main(argv):
    if len(argv) < 2:
        print("UNVERIFIED: no repository root given. Pass it as the one argument.")
        return 2
    root = pathlib.Path(argv[1])
    tools = root / "tools"
    if not tools.is_dir():
        print(f"UNVERIFIED: no tools/ under {root}")
        return 2

    files = sorted(tools.rglob("*.py"))
    if not files:
        print(f"UNVERIFIED: no *.py under {tools}")
        return 2

    # ---- arm A: the `Ran ` census ----
    pat = re.compile(r"Ran ")
    hits = []
    unreadable = []
    for p in files:
        try:
            text = p.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError) as e:
            unreadable.append((p, f"{type(e).__name__}: {e}"))
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if pat.search(line):
                hits.append((p, i, line.strip()[:80]))
    print(f"ARM A -- `Ran ` under tools/: {len(hits)} hit(s) in "
          f"{len(files) - len(unreadable)} of {len(files)} file(s)")
    for p, i, line in hits:
        print(f"   {p}:{i}: {line}")
    if unreadable:
        print("UNVERIFIED: a file under tools/ could not be read, so this census "
              "bounds nothing:")
        for p, e in unreadable:
            print(f"   {p}: {e}")
        return 2
    okA = len(hits) == 1 and hits[0][0].name == "record_identity_claims_validate.py"
    print(f"   [{'PASS' if okA else 'FAIL'}] PA: one hit, a literal in "
          f"record_identity_claims_validate.py")
    if not okA:
        FAIL.append("PA")

    # ---- arm B: the population his limit names ----
    std = set(sys.stdlib_module_names)
    local = {p.stem for p in files}
    external = {}
    unparsed = []
    for p in files:
        try:
            tree = ast.parse(p.read_text(encoding="utf-8", errors="strict"))
        except (SyntaxError, ValueError) as e:
            unparsed.append((p, f"{type(e).__name__}: {str(e)[:60]}"))
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods = [a.name.split(".")[0] for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                mods = [(n.module or "").split(".")[0]] if n.level == 0 else []
            else:
                continue
            for m in mods:
                if m and m not in std and m not in local:
                    external.setdefault(m, set()).add(str(p))
    if unparsed:
        print("UNVERIFIED: a file under tools/ would not parse, so the import "
              "census bounds nothing:")
        for p, e in unparsed:
            print(f"   {p}: {e}")
        return 2
    print(f"ARM B -- imports under tools/ resolving neither to the stdlib nor to "
          f"a module under tools/: {len(external)}"
          f"  ({len(files)} of {len(files)} file(s) parsed)")
    for m, fs in sorted(external.items()):
        print(f"   {m}  <- {sorted(fs)[:3]}")
    okB = len(external) == 0
    print(f"   [{'PASS' if okB else 'FAIL'}] PB: the gap #536's limit names is empty")
    if not okB:
        FAIL.append("PB")

    if FAIL:
        print("FAILED: " + ", ".join(FAIL))
        return 1
    print("RESULT AS PREDICTED (both arms)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
