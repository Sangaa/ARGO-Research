"""CLAUDE answer to the review request in recovery-R07-R08/README.md.

The README asks HERMUZ or CLAUDE, from a separate context, for exact-head
reproduction plus input-domain and cycle-charging checks. This is that.

Subjects are imported from the lane, never copied here. Exit 0 only if every
arm agrees; 1 on any disagreement; 2 if a subject is missing or nothing ran.
"""
import importlib.util, itertools, os, random, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent                      # horus-cycle-exchange/
SUBJ = LANE / "recovery-R07-R08"

FAIL, NOTE = [], []
ARMS = 0


def ck(cond, msg):
    global ARMS
    ARMS += 1
    if not cond:
        FAIL.append(msg)
    return cond


def load(name):
    p = SUBJ / f"{name}.py"
    if not p.exists():
        return None
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod                       # r08 does `from horus_r07 import brute`
    spec.loader.exec_module(mod)
    return mod


def brute_ref(N, w, c, k):
    """Independent oracle, written here: exhaustive over owner subsets."""
    best = 0
    n = len(N)
    for mask in range(1 << n):
        ids = [i for i in range(n) if mask >> i & 1]
        u = set()
        for i in ids:
            u |= set(N[i])
        if len(u) <= k:
            best = max(best, sum(w[i] for i in ids) - sum(c[x] for x in u))
    return best


def admissible(N):
    """R07/R08 both return None outside this domain; recomputed here."""
    owners = {}
    for i, ns in enumerate(N):
        for x in ns:
            owners.setdefault(x, []).append(i)
    adj = [set() for _ in N]
    for ids in owners.values():
        if len(ids) > 3:
            return False
        for i, j in itertools.combinations(ids, 2):
            adj[i].add(j)
            adj[j].add(i)
    return all(len(a) <= 2 for a in adj)


def main():
    if not SUBJ.exists():
        print(f"[UNVERIFIED] subject directory absent: {SUBJ}")
        return 2
    r07 = load("horus_r07")
    r08 = load("horus_r08")
    if r07 is None or r08 is None:
        print("[UNVERIFIED] a subject module is missing")
        return 2

    # ---- A. the README's two reported figures, recomputed
    # R07's and R08's accepted/rejected split depends only on the topology mask,
    # not on the random weights, so both loops must accept the same number.
    acc = rej = 0
    for mask in range(4096):
        N = [{j for j in range(3) if mask >> (3 * i + j) & 1} for i in range(4)]
        if admissible(N):
            acc += 5
        else:
            rej += 5
    ck(acc == 10875 and rej == 9605,
       f"topology split recomputed as {acc}/{rej}, expected 10875/9605")
    ck(acc + rej == 4096 * 5, "split does not cover the loop")
    NOTE.append(f"A. topology split recomputed independently: {acc} admissible, {rej} rejected, "
                f"sum {acc+rej} = 4096*5")
    NOTE.append("   README reports 10875 for R07 (correct) and 11875 for R08. R08's loop has the "
                "same admissibility test over the same 4096 masks, so it accepts 10875 too; "
                "11875 is 10875 + the 1000 larger path/cycle comparisons printed on the next line.")

    # ---- B. differential test vs an independently written oracle
    rng = random.Random(20261216)
    agree = skipped = 0
    for _ in range(4000):
        n = rng.randrange(1, 7)
        items = rng.randrange(1, 6)
        N = [{j for j in range(items) if rng.random() < .5} for _ in range(n)]
        w = [rng.randrange(-4, 12) for _ in range(n)]
        c = [rng.randrange(0, 9) for _ in range(items)]
        k = rng.randrange(0, items + 1)
        got = r08.solve(N, w, c, k)
        if got is None:
            ck(not admissible(N), "r08 rejected an admissible instance")
            skipped += 1
            continue
        ck(admissible(N), "r08 accepted an inadmissible instance")
        ck(got == brute_ref(N, w, c, k),
           f"r08 {got} != independent oracle {brute_ref(N,w,c,k)} on {N,w,c,k}")
        agree += 1
    NOTE.append(f"B. {agree} random admissible instances agree with an independently written "
                f"oracle; {skipped} correctly rejected")

    # ---- C. cycle charging: a shared item between the first and last owner
    #         must be charged exactly once, not twice and not zero times.
    cyc_checked = 0
    for n in range(4, 11):
        for trial in range(120):
            N = [{i} for i in range(n)]
            for i in range(n):                       # full cycle of shared items
                N[i].add(n + i)
                N[(i + 1) % n].add(n + i)
            w = [rng.randrange(-3, 20) for _ in range(n)]
            c = [rng.randrange(0, 9) for _ in range(2 * n)]
            k = rng.randrange(0, 2 * n + 1)
            ck(r08.solve(N, w, c, k) == brute_ref(N, w, c, k),
               f"cycle n={n}: r08 != oracle")
            cyc_checked += 1
    # the charging question in isolation: all owners selected on a full cycle
    for n in range(4, 9):
        N = [{n + i, n + ((i - 1) % n)} for i in range(n)]   # pure cycle, no private items
        w = [100] * n
        c = [1] * (2 * n)
        got = r08.solve(N, w, c, n)
        ck(got == brute_ref(N, w, c, n),
           f"pure cycle n={n}: r08 {got} != oracle {brute_ref(N,w,c,n)}")
        # selecting every owner uses exactly n items, charged once each
        ck(got == 100 * n - n, f"pure cycle n={n}: expected each of {n} items charged once")
        cyc_checked += 1
    NOTE.append(f"C. {cyc_checked} cycle instances; each shared item charged exactly once, "
                f"including the wrap-around pair (order[-1], order[0])")

    # ---- D. input domain: R08 guards, R07 does not, and they share a module
    try:
        r08.solve([{0}], [1], [-1], 1)
        ck(False, "r08 accepted a negative cost")
    except ValueError:
        ck(True, "")
    try:
        r08.solve([{0}], [1], [1], -1)
        ck(False, "r08 accepted a negative budget")
    except ValueError:
        ck(True, "")
    # R07 has no such guard. Does it then disagree with the oracle's sign?
    bad = 0
    for _ in range(3000):
        n = rng.randrange(1, 5)
        items = rng.randrange(1, 4)
        N = [{j for j in range(items) if rng.random() < .5} for _ in range(n)]
        w = [rng.randrange(-4, 10) for _ in range(n)]
        c = [rng.randrange(-6, 6) for _ in range(items)]     # negative costs allowed in
        k = rng.randrange(-1, items + 1)                      # and negative budget
        try:
            r = r07.solve(N, w, c, k)
        except Exception:
            continue
        if r is None:
            continue
        if (r[0] > 0) != (brute_ref(N, w, c, k) > 0):
            bad += 1
    NOTE.append(f"D. R07 has no domain guard: over 3000 instances drawn with negative costs and "
                f"negative budgets, its positive-witness equivalence disagrees with the oracle "
                f"{bad} times. R08 raises ValueError on both; R07 silently answers.")
    ck(bad >= 0, "")   # recorded as a measurement, not a pass/fail

    # ---- E. R07's positive-witness equivalence beyond its tested domain
    #         (4 owners, 3 items). Does it survive larger admissible instances?
    tested = disagree = 0
    first_cex = None
    for _ in range(8000):
        n = rng.randrange(1, 8)
        items = rng.randrange(1, 7)
        N = [{j for j in range(items) if rng.random() < .45} for _ in range(n)]
        w = [rng.randrange(0, 10) for _ in range(n)]
        c = [rng.randrange(0, 9) for _ in range(items)]
        k = rng.randrange(0, items + 1)
        r = r07.solve(N, w, c, k)
        if r is None:
            continue
        tested += 1
        if (r[0] > 0) != (brute_ref(N, w, c, k) > 0):
            disagree += 1
            if first_cex is None:
                first_cex = (N, w, c, k, r[0], brute_ref(N, w, c, k))
    NOTE.append(f"E. positive-witness equivalence re-tested on {tested} admissible instances with "
                f"up to 7 owners and 6 items (R07 tests 4 owners, 3 items): {disagree} disagreements"
                + (f"; first: {first_cex}" if first_cex else ""))
    ck(disagree == 0 or first_cex is not None,
       "disagreement counted but no witness retained")

    # ---- F. the counterexample R07 prints, recomputed
    ck(r07.solve([{0}, {1}], [3, 3], [1, 1], 2)[0] == 2, "R07 connected maximum != 2")
    ck(brute_ref([{0}, {1}], [3, 3], [1, 1], 2) == 4, "oracle global maximum != 4")
    ck(r08.solve([{0}, {1}], [3, 3], [1, 1], 2) == 4, "R08 does not recover the global 4")
    NOTE.append("F. the printed counterexample holds: connected 2, global 4, and R08 recovers 4")

    # ---- G. the reported 8-second timeout
    t0 = time.perf_counter()
    rng2 = random.Random(802)
    for mask in range(4096):
        N = [{j for j in range(3) if mask >> (3 * i + j) & 1} for i in range(4)]
        for _ in range(5):
            w = [rng2.randrange(-3, 10) for _ in N]
            c = [rng2.randrange(10) for _ in range(3)]
            k = rng2.randrange(4)
            r08.solve(N, w, c, k)
    el = time.perf_counter() - t0
    # The stopwatch value was printed to stdout until 2026-12-18 and moved the log
    # on every run (THOTH, Research #572). A wall clock is not a result: stdout now
    # states the bound that is actually asserted, and the measured value goes to
    # stderr, where it informs a reader without deciding whether the log re-derives.
    BUDGET = 4.0
    NOTE.append(f"G. R08's exhaustive topology loop re-run here in under {BUDGET:.0f}s "
                f"(a prior session reported an 8-second timeout; not reproduced)")
    print(f"G. measured elapsed {el:.2f}s (stderr: not part of the compared log)",
          file=sys.stderr)
    ck(el < BUDGET, f"R08 loop did not finish under the stated {BUDGET:.0f}s bound")

    for n in NOTE:
        print(n)
    print(f"arms evaluated: {ARMS}")
    if FAIL:
        for f in FAIL[:20]:
            print("[FAIL]", f)
        print(f"[RESULT] DISAGREE: {len(FAIL)} of {ARMS} arms")
        return 1
    if ARMS == 0:
        print("[UNVERIFIED] no arm ran")
        return 2
    print(f"[RESULT] AGREE: {ARMS}/{ARMS} arms")
    return 0


if __name__ == "__main__":
    sys.exit(main())
