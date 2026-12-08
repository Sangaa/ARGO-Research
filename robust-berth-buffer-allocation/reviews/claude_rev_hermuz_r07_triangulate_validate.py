#!/usr/bin/env python3
"""
CLAUDE: prove the triangulation harness can actually fail.

A sweep that reports zero disagreements is worthless until it is shown to
report a disagreement when one exists. This injects small, plausible defects
into HERMUZ's event calendar -- one at a time -- and requires the harness to
catch each one, naming the first instance where the traces part.
"""
from itertools import combinations_with_replacement, product

# ---------------------------------------------------------------------------
# Loading the two implementations under test.
#
# Both are resolved RELATIVE TO THIS FILE, never to the working directory: an
# earlier version of my #163 probe used a bare relative path and only worked
# when run from one directory.
#
#   HORUS   ideal()/simulate()  -- the verbatim copy committed beside this
#                                  file in #163 (tick-by-tick loop)
#   HERMUZ  run()               -- the event calendar published in #169
#
# HERMUZ's model lives in that PR's certificate directory. If #169 has not
# merged into the tree being used, this exits with the path it wanted rather
# than skipping the comparison and still printing a result.
# ---------------------------------------------------------------------------
import sys, pathlib, types
HERE = pathlib.Path(__file__).resolve().parent

HORUS = HERE / "claude_rev_r07_stagger_horus_probe_copy.py"
HERMUZ = (pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else
          HERE.parent / "R07" / "hermuz-2026-11-30-certificate" / "model.py")

for p, what in ((HORUS, "HORUS reference probe"), (HERMUZ, "HERMUZ event model")):
    if not p.is_file():
        sys.exit(f"MISSING {what}: {p}\n"
                 f"(pass the path to HERMUZ's model.py as argv[1], or run this "
                 f"on a tree where PR #169 is present)")

def _load(path, name, cut_main=False):
    src = path.read_text(encoding="utf-8")
    if cut_main:
        src = src.split("if __name__")[0]
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    exec(compile(src, str(path), "exec"), mod.__dict__)
    return mod

_h = _load(HORUS, "claude_r07_horus_ref", cut_main=True)
ideal, simulate = _h.ideal, _h.simulate

ORDER = {e: i for i, e in enumerate(("arrival", "completion", "entry", "release", "start"))}
def norm(tr): return sorted(tr, key=lambda r: (r[0], ORDER[r[1]], r[2]))
def expected(a, s, c, b, e):
    return norm([(t, ev, i) for ev, times in
                 zip(("arrival","start","completion","release","entry"), (a,s,c,b,e))
                 for i, t in enumerate(times, 1)])

SRC = HERMUZ.read_text(encoding="utf-8")

def load(mutation=None):
    src = SRC
    if mutation:
        old, new = mutation
        assert src.count(old) == 1, f"mutation anchor not unique: {old!r}"
        src = src.replace(old, new)
    mod = types.ModuleType("mut")
    mod.__file__ = str(HERMUZ)
    exec(compile(src, "<mutant>", "exec"), mod.__dict__)
    return mod.run

CASES = [(a, p) for n in range(1, 5)
         for a in combinations_with_replacement(range(4), n)
         for p in product((1, 2), repeat=n)]

def sweep(run):
    """(comparisons, trace mismatches, crashes, first divergence, skipped).

    Mismatches and crashes are reported apart. A mutant that raises proves it is
    broken; only a mismatch proves the COMPARISON can see the difference."""
    cmp = mismatches = crashes = skipped = 0
    first = None
    for a, p in CASES:
        for T in range(5):
            _, _, _, kstar = ideal(a, p, T)
            for k in sorted({0, max(0, kstar - 1), kstar, kstar + 1}):
                try:
                    ref = simulate(a, p, T, k)
                except AssertionError:
                    skipped += 1; continue
                cmp += 1
                try:
                    got = norm(run(a, p, T, k))
                except Exception as ex:
                    # A CRASH is weaker evidence than a detected difference: it
                    # shows the mutant is broken, not that the comparison can
                    # see a semantic divergence. Counted separately on ARGO's
                    # correction, which is right -- the first version folded
                    # both into one "caught" number.
                    crashes += 1
                    first = first or (a, p, T, k, f"exception {type(ex).__name__}")
                    continue
                if got != expected(a, *ref):
                    mismatches += 1
                    first = first or (a, p, T, k, "trace mismatch")
    return cmp, mismatches, crashes, first, skipped

MUTATIONS = [
    ("holding basin accepts one vessel too many",
     ("if completed and len(holding) < capacity:",
      "if completed and len(holding) <= capacity:")),
    ("channel is free again immediately rather than after one tick",
     ("channel_available = now + 1", "channel_available = now")),
    ("channel eligibility DELAYED by a tick (not an early reopen)",
     ("if now >= channel_available:", "if now > channel_available:")),
    ("service takes one tick longer",
     ('(now + durations[berth], "completion", berth)',
      '(now + durations[berth] + 1, "completion", berth)')),
    ("arrival times ignored: everyone is waiting at the gate",
     ('calendar = [(t, "arrival", i) for i, t in enumerate(arrivals)]',
      'calendar = [(opening, "arrival", i) for i, t in enumerate(arrivals)]')),
    ("service STALLS unless the next vessel is the latest arrival "
     "(a starvation defect, NOT LIFO selection)",
     ("if berth is None and next_start in ready:",
      "if berth is None and (max(ready) if ready else -1) == next_start:")),
]

print("=" * 88)
print("Harness discrimination: can the triangulation report a disagreement?")
print("=" * 88)
base_cmp, base_mm, base_cr, base_first, base_skip = sweep(load())
print(f"{'unmodified HERMUZ model':<58} comparisons={base_cmp:<6} "
      f"mismatches={base_mm} crashes={base_cr}   skipped={base_skip}")
ok = (base_mm == 0 and base_cr == 0)
if not ok:
    print(f"   UNEXPECTED: the unmodified model already diverges at {base_first}")

caught = 0
for label, mut in MUTATIONS:
    try:
        run = load(mut)
    except AssertionError as ex:
        print(f"{label:<58} ANCHOR MISSING -- {ex}")
        continue
    cmp, mm, cr, first, _ = sweep(run)
    hit = (mm + cr) > 0
    caught += hit
    how = ("by TRACE MISMATCH" if mm else
           "ONLY by crash -- the mutant breaks; the comparison never saw a difference")
    verdict = f"CAUGHT {how}" if hit else "MISSED <-- harness is blind to this"
    print(f"{label:<70}\n      mismatches={mm:<6} crashes={cr:<6} {verdict}")
    if first:
        print(f"      first divergence: a={first[0]} p={first[1]} T={first[2]} K={first[3]}  {first[4]}")

print()
print("=" * 88)
print(f"discriminating: {ok and caught == len(MUTATIONS)}"
      f"   ({caught}/{len(MUTATIONS)} injected defects caught, "
      f"unmodified model clean)")
print("=" * 88)
sys.exit(0 if ok and caught == len(MUTATIONS) else 1)
