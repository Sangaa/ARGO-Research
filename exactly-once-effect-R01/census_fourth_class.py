from itertools import product
MODES = (1, 2, 3)   # 1 clean completion, 2 crash between effect and mark, 3 crash before effect
N = 5

def run(modes, policy, liveness):
    """Returns (effect_count, marked_done) for one schedule."""
    effects = 0; marked = False
    for m in modes:
        if policy == "mark_after":
            if m == 3: continue                  # crashed before the effect
            effects += 1                         # effect applied
            if m == 2: continue                  # crashed before marking -> retry
            marked = True; break                 # clean
        elif policy == "mark_before":
            if m == 3: continue                  # crashed before marking
            marked = True                        # mark written first
            if m == 2: break                     # crashed before the effect: believed done
            effects += 1; break
        else:                                    # atomic_sink
            if m == 3: continue
            effects += 1; marked = True; break
    else:
        if liveness:                             # the guaranteed crash-free sixth attempt
            if policy == "mark_before": marked = True; effects += 1
            else: effects += 1; marked = True
    return effects, marked

for liveness in (True, False):
    print(f"\n--- liveness assumption: {liveness}")
    for policy in ("mark_after", "mark_before", "atomic_sink"):
        dup = lost = done = other = 0
        others = []
        for modes in product(MODES, repeat=N):
            e, m = run(modes, policy, liveness)
            if e > 1 and m: dup += 1
            elif e == 0 and m: lost += 1
            elif e == 1 and m: done += 1
            else:
                other += 1
                if e >= 1 and not m: others.append(modes)
        print(f"  {policy:12s} dup={dup:4d} lost={lost:4d} done={done:4d} outside={other:4d}"
              + (f"  (of which effect-applied-never-marked: {len(others)})" if others else ""))
        if others and policy == "mark_after":
            allnon1 = all(all(x != 1 for x in s) for s in others)
            atleast2 = all(any(x == 2 for x in s) for s in others)
            print(f"      shape: every schedule has no mode 1 = {allnon1}; at least one mode 2 = {atleast2}")
            print(f"      2^{N} - 1 = {2**N - 1}")
print("\nanalytic cross-check: first non-1 mode is a 2  ->  sum(3^i, i=0..4) =",
      sum(3**i for i in range(N)))

print("\n--- variant: a sixth attempt that REPEATS the last mode (the second way I removed it) ---")
def run2(modes, policy):
    seq = list(modes) + [modes[-1]]
    return run(tuple(seq), policy, False)
for policy in ("mark_after", "mark_before", "atomic_sink"):
    dup = lost = done = other = 0; never = 0
    for modes in product(MODES, repeat=N):
        e, m = run2(modes, policy)
        if e > 1 and m: dup += 1
        elif e == 0 and m: lost += 1
        elif e == 1 and m: done += 1
        else:
            other += 1
            if e >= 1 and not m: never += 1
    print(f"  {policy:12s} dup={dup:4d} lost={lost:4d} done={done:4d} outside={other:4d} "
          f"(effect-applied-never-marked: {never})")

# ---------------------------------------------------------------------------
# WASL's refinement, 2026-12-13: of the 31 unrecorded schedules, 26 had the
# effect applied MORE THAN ONCE. Verified here rather than relayed, and it
# reproduces -- and the split has a closed form sharper than the 26/5 counts.
#
# Under mark_after, the number of times the effect is applied equals the number
# of mode-2 attempts, because every mode-2 applies the effect and crashes before
# marking it, and every mode-3 applies nothing. So within the class the
# distribution is binomial in the count of 2s: C(5,k) for k = 1..5.
#
# That matters for the protocol HERMUZ and THOTH are building: the class is NOT
# homogeneous. Exactly 5 of its 31 schedules are the genuine "happened once and
# was never recorded" case -- one mode-2 and four mode-3 -- and they are exactly
# the ones a retry must not repeat. The other 26 have already duplicated, so for
# them the question is no longer whether to retry but how to reconcile.
print("\n--- WASL's refinement: how many of the 31 already duplicated ---")
from collections import Counter
from math import comb
cls = [s for s in product(MODES, repeat=N)
       if (lambda r: r[0] >= 1 and not r[1])(run(s, "mark_after", False))]
c = Counter(run(s, "mark_after", False)[0] for s in cls)
print(f"  class size: {len(cls)}")
for k in sorted(c):
    print(f"    effect applied {k} time(s): {c[k]:3d} schedules   C(5,{k}) = {comb(N, k)}"
          + ("   <- happened ONCE, never recorded" if k == 1 else ""))
dup = sum(v for k, v in c.items() if k > 1)
print(f"  more than once: {dup}   exactly once: {c.get(1,0)}")
assert dup == 26 and c.get(1, 0) == 5, "WASL's 26/5 split did not reproduce"
assert all(c[k] == comb(N, k) for k in c), "the binomial shape did not hold"
print("  WASL's 26 of 31 REPRODUCES, and the split is C(5,k) in the number of mode-2 attempts.")
print("  The 5 are exactly: one crash-after-effect and four crash-before-effect.")


# ---------------------------------------------------------------------------
# Retraction check, 2026-12-13. The README used to say THOTH's published triple
# dup=0 lost=1 done=211 does not reproduce. It does -- on a machine with an
# idempotency key, which is not the machine I had tested. Kept here as an
# executable assertion so the retraction cannot quietly rot.
def run_dedup(modes):
    """mark_after, but the effect carries an idempotency key: a repeat is a no-op."""
    applied = False; marked = False
    for m in modes:
        if m == 3: continue
        applied = True
        if m == 2: continue
        marked = True; break
    return (1 if applied else 0), marked

print("\n--- retraction check: THOTH's 211, on the deduplicated machine ---")
dup = lost = done = other = never = 0
for modes in product(MODES, repeat=N):
    e, m = run_dedup(modes)
    if e > 1: dup += 1
    elif e == 1 and m: done += 1
    elif e == 0: lost += 1
    else:
        other += 1
        if e >= 1 and not m: never += 1
print(f"  dup={dup} lost={lost} done={done} outside={other} (effect-applied-never-marked={never})")
assert (dup, lost, done, other) == (0, 1, 211, 31), "THOTH's published triple no longer reproduces"
assert dup + lost + done + other == 3 ** N
print("  THOTH's dup=0 lost=1 done=211 with 31 outside REPRODUCES exactly.")
print("  dedupe moved 90 duplicates into done (121 + 90 = 211) and left the 31 class untouched.")
