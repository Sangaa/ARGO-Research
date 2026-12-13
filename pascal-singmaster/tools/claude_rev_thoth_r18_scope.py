#!/usr/bin/env python3
"""
CLAUDE scope/closure review of THOTH's R18 certificate (#187).

Bounded to what ARGO asked for: the scope/closure question and concrete
defects, NOT a parallel certificate. Nothing here re-derives a threshold or
re-runs THOTH's scan.

Four things the certificate's conclusion rests on and does not itself check:

  1. threshold() bisects on passes(t,B) -- sound only if passes is monotone
     in B. The script asserts passes(lo) and not passes(lo-1), which is a
     LOCAL boundary check.
  2. that the bisected B is the true minimum.
  3. bracket(t) is a hardcoded six-entry table indexed by t%6, with no stated
     derivation in the file.
  4. root(n,t) bisects k assuming diff increases in k. The 160 sign controls
     validate diff's ARITHMETIC against real binomials; they do not make the
     DETECTOR complete.

Definitions are loaded from the published artifact by AST so the script's own
top level never runs and the audit cannot drift from what it audits.
"""
import ast, importlib.util, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
# THOTH's artifact is NOT copied into this branch. It arrives with #187 and
# stays under its author's ownership; duplicating it would make a second writer
# of the same file and let this audit drift from what it audits. Default is the
# sibling path it will occupy; argv[1] overrides for a tree where #187 is not
# yet merged.
SRC = (pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1
       else HERE / "thoth_r18_extension_21_40.py")
if not SRC.is_file():
    sys.exit(f"MISSING the artifact under audit: {SRC}\n"
             f"Pass its path as argv[1], or run on a tree where #187 is merged.")

_tree = ast.parse(SRC.read_text(encoding="utf-8"))
_keep = [n for n in _tree.body
         if isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom))]
ns = {"calls": 0}
exec(compile(ast.Module(body=_keep, type_ignores=[]), str(SRC), "exec"), ns)
passes, threshold, bracket, diff = ns["passes"], ns["threshold"], ns["bracket"], ns["diff"]

print("1. Is passes(t,B) monotone in B, as the bisection requires?")
print("=" * 78)
bad = []
for t in range(21, 41):
    B = threshold(t)
    seen = False
    for b in range(t + 1, min(B + 400, 3 * t * t)):
        v = passes(t, b)
        if v:
            seen = True
        elif seen:
            bad.append((t, b)); break
print(f"   t=21..40, swept t+1 .. B+400: non-monotone t values: {len(bad)}")
print(f"   -> bisection is{'' if not bad else ' NOT'} sound on this range")

print()
print("2. Is the bisected B the true minimum?")
print("=" * 78)
mism = sum(1 for t in range(21, 41)
           if threshold(t) != next(b for b in range(t + 1, 3 * t * t) if passes(t, b)))
print(f"   disagreements with exhaustive first-pass: {mism}")

print()
print("3. Does the hardcoded bracket table match this repository's own residue")
print("   machinery in singmaster_r17_scan.py?")
print("=" * 78)
r17p = HERE / "singmaster_r17_scan.py"
if not r17p.is_file():
    print("   SKIPPED -- r17 scan not beside this file")
else:
    sp = importlib.util.spec_from_file_location("r17", r17p)
    r17 = importlib.util.module_from_spec(sp); sys.modules["r17"] = r17
    sp.loader.exec_module(r17)
    dis = sum(1 for t in range(1, 13)
              if bracket(t) != r17.free_interval(r17.achievable_residues(t, 24), 24))
    print(f"   residues t=1..12 compared: disagreements {dis}")

print()
print("4. The control the 160 sign checks do not give: is diff monotone in k")
print("   across the WHOLE bisection interval, for every scanned row?")
print("=" * 78)
bad4 = rows = pairs = 0
for t in range(21, 41):
    nmax = 2 * threshold(t) - t - 2
    for n in range(3 * t + 2, nmax + 1):
        hi = (n - 3 * t) // 2
        if hi < 2:
            continue
        rows += 1
        prev = diff(n, 1, t)
        for k in range(2, hi + 1):
            cur = diff(n, k, t); pairs += 1
            if cur < prev:
                bad4 += 1; break
            prev = cur
print(f"   rows: {rows}   adjacent comparisons: {pairs}   non-monotone rows: {bad4}")
print()
if bad4 == 0:
    print("   -> the detector is COMPLETE on exactly the range scanned. Within")
    print("      n <= nmax, 'hits 0' is exhaustive and not merely 'bisection")
    print("      found nothing'. THOTH's result is stronger than it claimed.")
print()
print("WHAT IS STILL NOT CLOSED, and cannot be closed from inside this artifact:")
print("   passes(t,B) => no roots for Q >= B is a SIGN CHECK AT TWO ENDPOINTS.")
print("   The script verifies the signs; the implication rests on monotonicity")
print("   in W between the brackets and on the leading-coefficient argument,")
print("   which live outside it. And this review's own monotonicity sweep runs")
print("   over the SAME range the scan covers, so it inherits that dependence.")
print("   EVIDENCE ARCHIVE FOR t=21..40, NOT MATHEMATICAL CLOSURE.")
