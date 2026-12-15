#!/usr/bin/env python3
"""Independent check of the R07 capacity-monotonicity PROPOSITION.

    python3 -I check.py          exit 0 on success, non-zero on any violation

The published differential check validates the RECURRENCE IMPLEMENTATION against
a simulator over N=1..4. This checks the PROPOSITION the proof asserts -- that
every S, C, E, R is non-increasing in K, for all N -- at sizes the published
sweep never reached, and probes two things the proof's text leaves implicit:
the index-monotonicity of E that the induction leans on, and whether the result
survives the opposite tie convention.

Nothing here can establish a statement about all N. The proof is what does that;
this looks for a counterexample that would refute it, and reports finding none.
"""
import itertools
import random
import sys

NEG = float("-inf")
FAILS = []


def say(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + (f"   [{detail}]" if detail else ""))
    if not ok:
        FAILS.append(label)


def recurrence(a, p, T, K, tie_free_at_completion=True):
    """Exactly the recurrence as the proof states it.

    tie_free_at_completion reproduces the document's stated convention: a channel
    entry frees its holding space before a simultaneous blocked release, so
    E_{i-K} <= C_i suffices. False tests the opposite convention, where an entry
    at the same instant does NOT free the space in time.
    """
    n = len(a)
    S = [None] * (n + 1)
    C = [None] * (n + 1)
    E = [NEG] * (n + 1)
    R = [None] * (n + 1)
    for i in range(1, n + 1):
        S[i] = a[i - 1] if i == 1 else max(a[i - 1], R[i - 1])
        C[i] = S[i] + p[i - 1]
        prev = E[i - 1] if i - 1 >= 1 else NEG
        E[i] = max(T, C[i], (prev + 1) if prev != NEG else NEG)
        j = i - K
        buf = E[j] if 1 <= j <= n and j <= i else NEG
        if buf == NEG:
            R[i] = C[i]
        elif tie_free_at_completion:
            R[i] = max(C[i], buf)
        else:
            R[i] = C[i] if buf < C[i] else buf + 1
    return S[1:], C[1:], E[1:], R[1:]


def simulate(a, p, T, K):
    """An independent event simulator. Different mechanism: it tracks holding
    occupancy as a set of (release, entry) intervals and advances a clock, rather
    than evaluating a closed recurrence."""
    n = len(a)
    entries = []          # channel entry times, in order
    S = []
    C = []
    R = []
    free_berth = NEG
    for i in range(n):
        s = a[i] if i == 0 else max(a[i], free_berth)
        c = s + p[i]
        # earliest channel entry for this vessel, given separation
        last_entry = entries[-1] if entries else NEG
        # the vessel can only enter the channel once it has left the berth
        # find release: need a holding space at or after completion
        t = c
        while True:
            occupying = sum(1 for (rj, ej) in zip(R, entries) if rj <= t < ej)
            if K == 0:
                # no holding: the vessel leaves the berth exactly when it enters
                cand = max(T, t, (last_entry + 1) if last_entry != NEG else NEG)
                r = cand
                break
            if occupying < K:
                r = t
                break
            # wait for the next entry that frees a space
            nxt = min((ej for ej in entries if ej > t), default=None)
            if nxt is None:
                raise RuntimeError("deadlock: no entry will free a space")
            t = nxt
        e = max(T, r, (last_entry + 1) if last_entry != NEG else NEG)
        S.append(s)
        C.append(c)
        R.append(r)
        entries.append(e)
        free_berth = r
    return S, C, entries, R


def instances_exhaustive(n, amax=3, pmax=2, Ts=(0, 2)):
    for a in itertools.product(range(amax + 1), repeat=n):
        for p in itertools.product(range(1, pmax + 1), repeat=n):
            for T in Ts:
                yield list(a), list(p), T


def check_monotone(a, p, T, kmax, tie=True):
    """Return the first violating (K, field, index) or None."""
    prev = None
    for K in range(kmax + 1):
        cur = recurrence(a, p, T, K, tie)
        if prev is not None:
            for name, old, new in zip("SCER", prev, cur):
                for idx, (o, v) in enumerate(zip(old, new), 1):
                    if v > o:
                        return (K, name, idx, o, v)
        prev = cur
    return None


def main():
    print(__doc__.split("    python3")[0].strip())

    print("\n" + "=" * 70)
    print("1. The recurrence matches an independently written simulator")
    print("=" * 70)
    mism = 0
    tried = 0
    for n in (1, 2, 3, 4):
        for a, p, T in instances_exhaustive(n, amax=3, pmax=2, Ts=(0, 2)):
            for K in range(0, n + 2):
                tried += 1
                S1, C1, E1, R1 = recurrence(a, p, T, K)
                try:
                    S2, C2, E2, R2 = simulate(a, p, T, K)
                except RuntimeError:
                    mism += 1
                    continue
                if (S1, C1, E1, R1) != (S2, C2, E2, R2):
                    mism += 1
                    if mism == 1:
                        print(f"    first mismatch n={n} a={a} p={p} T={T} K={K}")
                        print(f"      recurrence R={R1} E={E1}")
                        print(f"      simulator  R={R2} E={E2}")
    say(mism == 0, f"recurrence and simulator agree on {tried} instance/capacity cases",
        f"{mism} mismatch(es)")

    print("\n" + "=" * 70)
    print("2. Monotonicity in K at sizes the published sweep did not reach")
    print("=" * 70)
    for n in (5, 6, 7):
        bad = None
        count = 0
        rng = random.Random(20261215 + n)
        for _ in range(40000):
            a = [rng.randint(0, 8) for _ in range(n)]      # deliberately unsorted
            p = [rng.randint(1, 4) for _ in range(n)]
            T = rng.choice([0, 1, 5, 9])
            count += 1
            bad = check_monotone(a, p, T, n + 1)
            if bad:
                print(f"    counterexample n={n} a={a} p={p} T={T} -> {bad}")
                break
        say(bad is None, f"n={n}: no violation over {count} random unsorted instances, K=0..{n+1}")

    print("\n" + "=" * 70)
    print("3. The invariant the induction leans on: E is increasing in its index")
    print("=" * 70)
    bad = None
    for n in (3, 4, 5):
        for a, p, T in instances_exhaustive(n, amax=3, pmax=2, Ts=(0, 2)):
            for K in range(0, n + 2):
                _, _, E, _ = recurrence(a, p, T, K)
                for j in range(len(E) - 1):
                    if not E[j] < E[j + 1]:
                        bad = (n, a, p, T, K, j, E)
                        break
                if bad:
                    break
            if bad:
                break
        if bad:
            break
    say(bad is None, "E_j < E_{j+1} strictly, in every instance enumerated",
        "the proof calls this strict; it is")

    print("\n" + "=" * 70)
    print("4. Does the result survive the OPPOSITE tie convention?")
    print("=" * 70)
    print("    The document assumes an entry frees its space before a simultaneous")
    print("    blocked release. Under the opposite convention a release waits one")
    print("    unit. The proposition is not claimed there -- this asks anyway.")
    bad = None
    seen = 0
    for n in (3, 4, 5):
        for a, p, T in instances_exhaustive(n, amax=3, pmax=2, Ts=(0, 2)):
            seen += 1
            bad = check_monotone(a, p, T, n + 1, tie=False)
            if bad:
                print(f"    violation under the opposite convention:")
                print(f"      n={n} a={a} p={p} T={T} -> K={bad[0]} {bad[1]}_{bad[2]}"
                      f" rose from {bad[3]} to {bad[4]}")
                break
        if bad:
            break
    say(bad is None,
        f"monotonicity also holds under the opposite convention, over {seen} instances"
        if bad is None else
        "monotonicity FAILS under the opposite convention -- the scope note is load-bearing",
        "this is a finding either way")

    print("\n" + "=" * 70)
    print("5. Mutation controls: can this check report a violation at all?")
    print("=" * 70)
    def mutated(a, p, T, K):
        """R_i uses E_{i-K-1} instead of E_{i-K}: too generous by one space."""
        n = len(a)
        S = [None]*(n+1); C=[None]*(n+1); E=[NEG]*(n+1); R=[None]*(n+1)
        for i in range(1, n+1):
            S[i] = a[i-1] if i == 1 else max(a[i-1], R[i-1])
            C[i] = S[i] + p[i-1]
            prev = E[i-1] if i-1 >= 1 else NEG
            E[i] = max(T, C[i], (prev+1) if prev != NEG else NEG)
            j = i - K + 1                      # the mutation
            buf = E[j] if 1 <= j <= n and j <= i else NEG
            R[i] = C[i] if buf == NEG else max(C[i], buf)
        return S[1:], C[1:], E[1:], R[1:]

    caught = 0
    probes = 0
    rng = random.Random(7)
    for _ in range(4000):
        n = rng.randint(2, 5)
        a = [rng.randint(0, 6) for _ in range(n)]
        p = [rng.randint(1, 3) for _ in range(n)]
        T = rng.choice([0, 2, 5])
        probes += 1
        prev = None
        hit = False
        for K in range(n + 2):
            cur = mutated(a, p, T, K)
            if prev is not None:
                for old, new in zip(prev, cur):
                    if any(v > o for o, v in zip(old, new)):
                        hit = True
            prev = cur
        if hit:
            caught += 1
    say(caught > 0,
        f"a one-space-too-generous recurrence is detected as non-monotone in "
        f"{caught} of {probes} probes",
        "a check that cannot report a violation proves nothing")

    print("\n" + "=" * 70)
    if FAILS:
        for f in FAILS:
            print("  FAILED: " + f)
        print("  RESULT=FAIL")
        return 1
    print("  RESULT=PASS")
    print("""
  The proposition survived every attempt here to refute it, at sizes beyond the
  published sweep and with deliberately unsorted arrivals. That is corroboration;
  the induction is what carries 'for all N', and this does not replace it.""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
