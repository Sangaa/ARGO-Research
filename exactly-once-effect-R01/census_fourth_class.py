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
