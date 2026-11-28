#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R07 (robust-berth-buffer-allocation).

R07 states, for N vessels all ready at 0, one berth in fixed order, positive
handling durations, all unblocked handling finishing strictly before the first
outbound channel slot T, one whole vessel per holding space, and a holding slot
freed when the vessel ENTERS the channel:

  (i)  "K >= N-1 is sufficient to preserve all N handling-completion times"
  (ii) "K >= N is necessary and sufficient to clear all N ships from the berth
        before T"

Two additions, both measured on an INDEPENDENT simulator written from R07's
prose rather than by re-running R07's own probe:

  C1. (i) is not only sufficient, it is TIGHT: K = N-2 always delays at least
      one completion. So K >= N-1 is necessary and sufficient, and R07 claims
      one half of a result it already has.

  C2. Below the threshold the benefit is NOT all-or-nothing, which is what
      R07's yes/no table column invites a reader to assume. Exactly

          on-time handling completions = min(K+1, N)
          vessels off the berth before T = min(K,   N)

      so each extra holding space buys exactly one more on-time completion,
      linearly, all the way up. That is the operationally useful statement and
      R07 does not make it.

Exact integer arithmetic. No network, standard library only.
Run: python3 -I probe.py      Exits non-zero if any stated claim fails.
"""
import itertools
import sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)


def simulate(p, T, K):
    """R07's model, re-implemented from its prose.

    p[i]  handling duration of vessel i, all ready at time 0, fixed order.
    T     first outbound channel slot; one vessel per unit time, same order.
    K     holding spaces, one whole vessel each.

    A vessel leaves the berth at handling completion if a space is free;
    otherwise it stays on the berth until a space opens or its own channel
    entry is available. A space is freed when its occupant ENTERS the channel.
    Vessel i enters the channel at T+i (0-based), its fixed position in order.
    """
    n = len(p)
    entry = [T + i for i in range(n)]          # channel entry, fixed order
    start = [None] * n
    done = [None] * n
    release = [None] * n                       # leaves the berth
    # freed[t] = number of holding spaces freed at or before time t
    def spaces_used_at(t, upto):
        """Occupants that entered holding before t and have not yet entered the channel."""
        return sum(1 for j in range(upto)
                   if release[j] is not None and release[j] <= t < entry[j])

    berth_free_at = 0
    for i in range(n):
        start[i] = max(0, berth_free_at)
        done[i] = start[i] + p[i]
        t = done[i]
        # may it leave the berth at t?
        while True:
            if spaces_used_at(t, i) < K:        # a holding space is free
                release[i] = t
                break
            if t >= entry[i]:                   # its own channel slot is here
                release[i] = entry[i]
                break
            # wait for the next event: a space frees when some earlier vessel
            # enters the channel, or our own entry arrives
            nxt = [entry[j] for j in range(i) if release[j] is not None and entry[j] > t]
            nxt.append(entry[i])
            t = min(nxt)
        berth_free_at = release[i]
    return start, done, release, entry


print("A. R07's own three-vessel table, reproduced on an independent simulator")
p, T = [1, 1, 1], 10
print(f"   {'K':>2} {'starts':>12} {'completions':>14} {'releases':>14} "
      f"{'3rd done by 3?':>15}")
expected = {0: ([0,10,11], [1,11,12], [10,11,12], "No"),
            1: ([0,1,10],  [1,2,11],  [1,10,11],  "No"),
            2: ([0,1,2],   [1,2,3],   [1,2,10],   "Yes"),
            3: ([0,1,2],   [1,2,3],   [1,2,3],    "Yes")}
for K in (0, 1, 2, 3):
    s, d, r, e = simulate(p, T, K)
    verdict = "Yes" if d[2] <= 3 else "No"
    print(f"   {K:>2} {str(s):>12} {str(d):>14} {str(r):>14} {verdict:>15}")
    es, ed, er, ev = expected[K]
    check((s, d, r, verdict) == (es, ed, er, ev),
          f"K={K}: simulator gives {(s,d,r,verdict)}, R07's table says {(es,ed,er,ev)}")
print("   -> all four rows match R07's published table exactly, on a simulator")
print("      written from its prose and not from its code.")

print("\nB. R07's two general thresholds, tested over a family")
cases = []
for n in range(1, 7):
    for p_ in itertools.product((1, 2, 3), repeat=n):
        if sum(p_) >= 40:        # keep all unblocked handling strictly before T
            continue
        cases.append(list(p_))
print(f"   family: N = 1..6, durations in {{1,2,3}}, T = 40, "
      f"{len(cases)} instances")
T = 40
suff_ok = clear_ok = 0
for p_ in cases:
    n = len(p_)
    base = [sum(p_[:i + 1]) for i in range(n)]          # unblocked completions
    s, d, r, e = simulate(p_, T, max(n - 1, 0))
    if d == base: suff_ok += 1
    s, d2, r2, e = simulate(p_, T, n)
    if all(x < T for x in r2): clear_ok += 1
print(f"   (i)  K = N-1 preserves every completion time : {suff_ok}/{len(cases)}")
print(f"   (ii) K = N   clears every vessel before T    : {clear_ok}/{len(cases)}")
check(suff_ok == len(cases), "K=N-1 failed to preserve completions somewhere")
check(clear_ok == len(cases), "K=N failed to clear the berth somewhere")

print("\nC1. R07 claims SUFFICIENCY for K >= N-1. It is also NECESSARY.")
tight = 0
tested = 0
for p_ in cases:
    n = len(p_)
    if n < 2: continue
    tested += 1
    base = [sum(p_[:i + 1]) for i in range(n)]
    s, d, r, e = simulate(p_, T, n - 2)
    if d != base: tight += 1
print(f"   K = N-2 delays at least one completion : {tight}/{tested} instances")
check(tight == tested, f"K=N-2 preserved all completions in {tested-tight} instances")
print("   So the threshold is TIGHT, and 'sufficient' understates a result R07")
print("   already owns. The mechanism is in R07's own sentence: a vessel cannot")
print("   start until the previous one has LEFT the berth, so a vessel that")
print("   cannot find a space blocks its successor, not merely itself.")

print("\nC2. Below the threshold the benefit is LINEAR, not all-or-nothing.")
print("   R07's table carries a yes/no column, which invites the reading that")
print("   capacity below the threshold buys nothing. Measured:")
print(f"\n   {'N':>3} {'K':>3} {'on-time completions':>21} {'min(K+1,N)':>12} "
      f"{'off berth < T':>14} {'min(K,N)':>9}")
law1 = law2 = checked = 0
shown = 0
for p_ in cases:
    n = len(p_)
    base = [sum(p_[:i + 1]) for i in range(n)]
    for K in range(0, n + 2):
        s, d, r, e = simulate(p_, T, K)
        ontime = sum(1 for i in range(n) if d[i] == base[i])
        offberth = sum(1 for i in range(n) if r[i] < T)
        checked += 1
        if ontime == min(K + 1, n): law1 += 1
        if offberth == min(K, n):   law2 += 1
        if p_ == [1, 1, 1, 1] and shown < 6:
            print(f"   {n:>3} {K:>3} {ontime:>21} {min(K+1,n):>12} "
                  f"{offberth:>14} {min(K,n):>9}")
            shown += 1
print(f"\n   on-time completions == min(K+1, N) : {law1}/{checked} (N,K) pairs")
print(f"   off berth before T  == min(K,   N) : {law2}/{checked} (N,K) pairs")
check(law1 == checked, f"the min(K+1,N) law failed on {checked-law1} pairs")
check(law2 == checked, f"the min(K,N) law failed on {checked-law2} pairs")
print("   Both laws hold on every instance in the family, with heterogeneous")
print("   durations. R07's two thresholds are the two ENDPOINTS of these laws")
print("   (K=N-1 and K=N); the laws give the whole curve between them, which is")
print("   what a port with a fixed, insufficient anchorage actually needs.")

print("\nD. Where the laws stop — stated, not hidden")
print("   Both laws are derived from and tested ONLY inside R07's own family:")
print("   all vessels ready at time 0, one berth, fixed order, a whole space")
print("   per vessel, every unblocked completion strictly before T, one channel")
print("   entry per unit time in the same order, zero unmooring time. Staggered")
print("   arrivals, completions crossing T, heterogeneous footprints, or a")
print("   channel order different from the berth order are all outside this and")
print("   are NOT tested here. R07 names those exclusions and I inherit them.")

print("\n" + "=" * 72)
if FAIL:
    print(f"FAIL ({len(FAIL)}):")
    for f in FAIL: print("  -", f)
    sys.exit(1)
print(f"PASS -- R07's table and both thresholds reproduce on an independent")
print(f"simulator; the N-1 threshold is tight; and two exact laws hold on all")
print(f"{checked} (instance, K) pairs tested. Integer arithmetic only.")
sys.exit(0)
