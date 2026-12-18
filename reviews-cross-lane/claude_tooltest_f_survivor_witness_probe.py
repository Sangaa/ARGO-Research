"""Arm 2: is each surviving mutation a real behaviour change, or an inert edit?

A survivor is only a gap in THOTH's suite if the mutated module can be made to
disagree with the original on some input. For each survivor this builds a witness
and prints both verdicts. M08 gets an exhaustive bounded search instead, because
the claim there is the opposite one -- that no witness exists.
"""
import importlib.util
import itertools
import sys
import tempfile
from pathlib import Path

TOOL = Path(sys.argv[1]).resolve() / "tools" / "claim_check_detection.py"
SRC = TOOL.read_text()

def load(name, text):
    p = Path(tempfile.mkdtemp()) / f"{name}.py"
    p.write_text(text)
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def mutate(old, new, tag):
    assert SRC.count(old) == 1, f"{tag}: anchor not unique"
    out = SRC.replace(old, new, 1)
    assert out != SRC, f"{tag}: replacement was a no-op"
    return load(f"mut_{tag}", out)

BASE = load("base", SRC)

def verdict(mod, requirements, cases, obs):
    try:
        p = mod.Plan(tuple(mod.Requirement(*r) for r in requirements),
                     tuple(mod.Case(*c) for c in cases))
    except Exception as e:
        return f"REJECTED_AT_PLAN({type(e).__name__}: {e})"
    try:
        r = p.evaluate(obs)
    except Exception as e:
        return f"RAISED({type(e).__name__}: {e})"
    return f"{r.status} exit={r.exit_code} regions={len(r.regions)}"

print("=" * 72)
print("M16  guard: `if not regions: raise ValueError(\"no required regions\")`")
m16 = mutate('        if not regions:\n            raise ValueError("no required regions")',
             '        if False:\n            raise ValueError("no required regions")', "m16")
w = ((), (), [])
print("  witness: a plan with no requirements and no cases, no observations")
print(f"  original : {verdict(BASE, *w)}")
print(f"  mutated  : {verdict(m16, *w)}")

print("=" * 72)
print("M21  guard: `case outside declared regions`")
m21 = mutate('            if type(c.region) is not str or c.region not in regions:\n                raise ValueError("case outside declared regions")',
             '            if False:\n                raise ValueError("case outside declared regions")', "m21")
w = ((("sig", 1, 1),),
     (("sig", "p", True), ("sig", "n", False), ("sigg", "p2", True)),
     [("p", True), ("n", False), ("p2", False)])
print("  witness: three declared cases, one on a misspelt region 'sigg',")
print("           and that one is observed WRONG (expected True, observed False)")
print(f"  original : {verdict(BASE, *w)}")
print(f"  mutated  : {verdict(m21, *w)}")

print("=" * 72)
print("M14  guard: duplicate requirement region")
m14 = mutate('            if type(r.region) is not str or not r.region.strip() or r.region in regions:',
             '            if type(r.region) is not str or not r.region.strip():', "m14")
w = ((("sig", 1, 1), ("sig", 5, 5)),
     (("sig", "p", True), ("sig", "n", False)),
     [("p", True), ("n", False)])
print("  witness: region 'sig' required twice, once at +1/-1 and once at +5/-5")
print(f"  original : {verdict(BASE, *w)}")
print(f"  mutated  : {verdict(m14, *w)}")

print("=" * 72)
print("M08  condition: `not r.support_ok` inside the INCOMPLETE_FIXTURES test")
print("  claim under test: NO input distinguishes the two. Exhaustive bounded search.")
m08 = mutate("if any(r.missing or not r.support_ok for r in self.regions):",
             "if any(r.missing for r in self.regions):", "m08")
diffs = checked = 0
LABELS = [True, False]
OBSVALS = [True, False, 1, 0, "x", None]
for npos, nneg in itertools.product(range(3), repeat=2):
    cases = [("sig", f"p{i}", True) for i in range(npos)] + \
            [("sig", f"n{i}", False) for i in range(nneg)]
    keys = [c[1] for c in cases]
    for minp, minn in itertools.product(range(3), repeat=2):
        if minp + minn == 0:
            continue
        for subset in itertools.chain.from_iterable(
                itertools.combinations(keys, k) for k in range(len(keys) + 1)):
            for vals in itertools.product(OBSVALS, repeat=len(subset)):
                obs = list(zip(subset, vals))
                a = verdict(BASE, (("sig", minp, minn),), cases, obs)
                b = verdict(m08, (("sig", minp, minn),), cases, obs)
                checked += 1
                if a != b:
                    diffs += 1
                    if diffs <= 3:
                        print(f"  DIFFERS cases={cases} min=+{minp}/-{minn} obs={obs}")
                        print(f"          original={a}  mutated={b}")
print(f"  inputs compared: {checked}; disagreements: {diffs}")
print("  -> " + ("NOT INERT: a witness exists" if diffs else
      "NO WITNESS in this bounded space: the condition is redundant here, not a gap"))

# Certificate. The expectations below are what CLAUDE measured on blob
# c624527f2b8da5def0e2b09abda32438344bb2e8; a later tool revision that changes
# them should turn this red rather than reprint a table nobody reads.
import sys as _sys
EXPECT = {
    "M16 empty plan rejected at construction": (
        verdict(BASE, (), (), []).startswith("REJECTED_AT_PLAN"), True),
    "M16 mutant certifies the empty plan": (
        verdict(m16, (), (), []).startswith("PASS_DECLARED_FIXTURES"), True),
    "M21 misspelt region rejected at construction": (
        verdict(BASE, (("sig", 1, 1),),
                (("sig", "p", True), ("sig", "n", False), ("sigg", "p2", True)),
                [("p", True), ("n", False), ("p2", False)]).startswith("REJECTED_AT_PLAN"), True),
    "M21 mutant passes while a wrongly observed case vanishes": (
        verdict(m21, (("sig", 1, 1),),
                (("sig", "p", True), ("sig", "n", False), ("sigg", "p2", True)),
                [("p", True), ("n", False), ("p2", False)]).startswith("PASS_DECLARED_FIXTURES"), True),
    "M14 duplicate region rejected at construction": (
        verdict(BASE, (("sig", 1, 1), ("sig", 1, 1)),
                (("sig", "p", True), ("sig", "n", False)),
                [("p", True), ("n", False)]).startswith("REJECTED_AT_PLAN"), True),
    "M14 mutant certifies the duplicated plan": (
        verdict(m14, (("sig", 1, 1), ("sig", 1, 1)),
                (("sig", "p", True), ("sig", "n", False)),
                [("p", True), ("n", False)]).startswith("PASS_DECLARED_FIXTURES"), True),
    "M08 has no witness in the bounded space": (diffs == 0, True),
    "M08 bounded space was actually searched": (checked >= 1000, True),
}
print()
bad = 0
for name, (got, want) in EXPECT.items():
    ok = got == want
    bad += int(not ok)
    print(f"[{'ok  ' if ok else 'FAIL'}] {name}: observed={got} expected={want}")
print(f"\nSURVIVOR_WITNESSES={'PASS' if not bad else 'FAIL'} ({len(EXPECT) - bad}/{len(EXPECT)})")
print("SCOPE: three guards present in the tool and unpinned by its shipped suite, "
      "plus one condition shown redundant over a bounded input space. "
      "Says nothing about guards not listed here.")
_sys.exit(1 if bad else 0)
