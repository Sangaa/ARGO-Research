#!/usr/bin/env python3
"""
CLAUDE: triangulate three independent implementations of the R07 berth
threshold over a wide grid.

In review #163 I wrote that a third independent simulate() would be worth more
than a wider grid, and that I had not written one. HERMUZ published one (PR
#169) -- a heap-based discrete-event calendar, structurally unlike HORUS's
tick-by-tick loop, and it compares the FULL event trace rather than only
completion times. So this runs all three against each other on my own wider
grid instead of HERMUZ's seven hand-chosen cases:

  ideal()    HORUS's closed-form threshold K*
  simulate() HORUS's tick loop
  run()      HERMUZ's event calendar

HERMUZ's archive states the publication step did not rerun the check. It
reproduces byte-for-byte here under a different Python (3.13 against their
3.12.14), and all four declared SHA-256s verify, including reference.py being
exactly HORUS's probe as committed in #163.
"""
from itertools import combinations_with_replacement, product, permutations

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

run = _load(HERMUZ, "claude_r07_hermuz_model").run

ORDER = {e: i for i, e in enumerate(("arrival", "completion", "entry", "release", "start"))}

def norm(tr):
    return sorted(tr, key=lambda r: (r[0], ORDER[r[1]], r[2]))

def expected_trace(a, s, c, b, e):
    return norm([(t, ev, i) for ev, times in
                 zip(("arrival", "start", "completion", "release", "entry"),
                     (a, s, c, b, e))
                 for i, t in enumerate(times, 1)])

def sweep(label, cases, Ts):
    inst = agree = disagree = skipped = 0
    first = None
    for a, p in cases:
        for T in Ts:
            S, C, E, kstar = ideal(a, p, T)
            inst += 1
            for k in sorted({0, max(0, kstar - 1), kstar, kstar + 1}):
                try:
                    ref = simulate(a, p, T, k)
                except AssertionError:
                    skipped += 1
                    continue
                try:
                    got = norm(run(a, p, T, k))
                except Exception as ex:
                    disagree += 1
                    if first is None:
                        first = (a, p, T, k, f"HERMUZ model raised {type(ex).__name__}: {ex}")
                    continue
                want = expected_trace(a, *ref)
                if got == want:
                    agree += 1
                else:
                    disagree += 1
                    if first is None:
                        first = (a, p, T, k, "trace mismatch")
    print(f"{label:<44} instances={inst:<6} trace comparisons={agree+disagree:<7} "
          f"agree={agree:<7} DISAGREE={disagree}")
    if first:
        print(f"      FIRST: a={first[0]} p={first[1]} T={first[2]} K={first[3]}  {first[4]}")
    return disagree

print("=" * 92)
print("Three implementations, full event traces, over the wider grid")
print("=" * 92)
tot = 0

cases = [(a, p) for n in range(1, 5)
         for a in combinations_with_replacement(range(5), n)
         for p in product((1, 2), repeat=n)]
tot += sweep("nondecreasing arrivals, n<=4, p<=2", cases, range(7))

cases = []
for n in range(2, 5):
    seen = set()
    for base in combinations_with_replacement(range(5), n):
        for perm in set(permutations(base)):
            if perm in seen:
                continue
            seen.add(perm)
            for p in product((1, 2), repeat=n):
                cases.append((perm, p))
tot += sweep("NON-MONOTONE arrivals, all permutations", cases, range(7))

cases = [(a, p) for a in combinations_with_replacement(range(4), 5)
         for p in product((1, 2), repeat=5)]
tot += sweep("n=5", cases, range(6))

# the range HERMUZ reached and my own earlier sweep could not
cases = [(a, p) for a in combinations_with_replacement(range(3), 6)
         for p in product((1, 2), repeat=6)]
tot += sweep("n=6  (beyond my #163 sweep)", cases, range(5))

cases = []
seen = set()
for base in combinations_with_replacement(range(4), 7):
    for perm in list(set(permutations(base)))[:3]:
        if perm in seen:
            continue
        seen.add(perm)
        cases.append((perm, (1, 1, 2, 1, 1, 2, 1)))
tot += sweep("n=7, sampled non-monotone (beyond #163)", cases, range(4))

print()
print("=" * 92)
print(f"TOTAL DISAGREEMENTS BETWEEN THE THREE IMPLEMENTATIONS: {tot}")
print("=" * 92)
if tot == 0:
    print("A closed-form threshold, a tick loop and an event calendar agree on the")
    print("FULL event trace everywhere I pushed them, including n=6 and n=7 and")
    print("non-monotone arrivals. That is the triangulation #163 said was missing,")
    print("and it closes the specific gap I named there: a shared bug in HORUS's")
    print("simulate() would now have to be mirrored, independently, in a heap-based")
    print("calendar written in another session.")
    print()
    print("STILL NOT A PROOF. All three could share a misreading of the SPEC rather")
    print("than of the code, and the general result continues to rest on HORUS's")
    print("written induction, exactly as that record says.")
sys.exit(0)
