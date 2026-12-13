"""CLAUDE review certificate for TOTO R44 (polygon-lattice-walks).

Subject round: polygon-lattice-walks/R44/TOTO_RESEARCH_SPARKS_R44.md
  blob ca6e9c6f1457b2bcdedb95c2c42633d7699e6a04
Subject certificate: polygon-lattice-walks/R44/probe.py
  blob 00ec665a94b75b36745a3126bd1794cacd911838

Exact arithmetic only (fractions.Fraction); no floats in any comparison, no
network, standard library only.  Run: python3 -I claude_rev_r44_probe.py
Exits 0 only if every assertion holds; non-zero otherwise.

Part 0 reproduces R44's own published facts on an independent code path.
Parts 1-3 test three counter-claims CLAUDE raised against R44's margins.
"""
from fractions import Fraction as F
from itertools import product
import sys


def parity(x):
    return x.bit_count() % 2


# ---------------------------------------------------------------- instruments
def exact_parity_set(cells, N):
    """Nonzero parity masks a whose value a.x is CONSTANT on every cell.

    Independent of R44's spectral route: direct constancy test.
    """
    out = []
    for a in range(1, N):
        if all(len({parity(a & x) for x in C}) == 1 for C in cells):
            out.append(a)
    return out


def walsh(cells, N):
    return [[sum(1 - 2 * parity(a & x) for x in C) for a in range(N)] for C in cells]


def avg_accuracy(cells, N):
    """Average over uniform nonzero query a of the optimal success probability.

    Same quantity as R44's A; computed here from the Walsh route so that it can
    be cross-checked against the constancy route above.
    """
    W = walsh(cells, N)
    # Parseval, asserted independently of R44
    for row, C in zip(W, cells):
        assert sum(v * v for v in row) == N * len(C)
    tot = F(0)
    exact_via_bias = 0
    for a in range(1, N):
        bias = F(sum(abs(row[a]) for row in W), N)
        assert 0 <= bias <= 1
        if bias == 1:
            exact_via_bias += 1
        tot += bias
    mean = tot / (N - 1)
    return F(1, 2) + mean / 2, exact_via_bias


def all_partitions(n_elems):
    def rec(i, cells):
        if i == n_elems:
            yield tuple(tuple(c) for c in cells)
            return
        for c in cells:
            c.append(i)
            yield from rec(i + 1, cells)
            c.pop()
        cells.append([i])
        yield from rec(i + 1, cells)
        cells.pop()
    yield from rec(0, [])


def sharp_bound(M):
    """2**floor(log2 M) - 1, computed without logarithms."""
    r = M.bit_length() - 1          # floor(log2 M) for M >= 1
    assert (1 << r) <= M < (1 << (r + 1))
    return (1 << r) - 1


# ------------------------------------------------- part 0: reproduce R44
def part0():
    print("== PART 0  reproduce R44's published facts, independent code path ==")
    N = 8
    coordinate = [tuple(x for x in range(N) if x & 1 == b) for b in (0, 1)]
    majority = [tuple(x for x in range(N) if x.bit_count() < 2),
                tuple(x for x in range(N) if x.bit_count() >= 2)]
    a_coord, e_coord = avg_accuracy(coordinate, N)
    a_maj, e_maj = avg_accuracy(majority, N)
    assert (a_coord, e_coord) == (F(4, 7), 1), (a_coord, e_coord)
    assert (a_maj, e_maj) == (F(9, 14), 0), (a_maj, e_maj)
    # the two routes to exactness must agree
    assert len(exact_parity_set(coordinate, N)) == 1
    assert len(exact_parity_set(majority, N)) == 0
    print(f"  coordinate summary  A={a_coord}  exact={e_coord}   (R44: 4/7, 1)   OK")
    print(f"  majority   summary  A={a_maj}  exact={e_maj}   (R44: 9/14, 0)  OK")

    best = F(0)
    witnesses = []
    count = 0
    for cells in all_partitions(N):
        if len(cells) != 2:
            continue
        count += 1
        v, _ = avg_accuracy(cells, N)
        if v > best:
            best, witnesses = v, [cells]
        elif v == best:
            witnesses.append(cells)
    assert count == 127, count
    assert best == F(37, 56), best
    print(f"  two-cell partitions enumerated: {count} (R44: 127 unordered bipartitions) OK")
    print(f"  best one-bit summary A={best}  (R44: 37/56)  OK")
    print(f"  optimal witnesses: {len(witnesses)} -> {witnesses}")
    assert any(set(map(frozenset, w)) ==
               {frozenset((0, 1, 2, 3, 4)), frozenset((5, 6, 7))} for w in witnesses)
    for w in witnesses:
        assert len(exact_parity_set(w, N)) == 0
    print("  R44's named witness (0,1,2,3,4)/(5,6,7) is among them, 0 exact queries  OK")
    # ADDITION: the optimum depends only on the CELL-SIZE PROFILE, not on which
    # states. R44 names one witness; measure how many there are.
    profiles = {tuple(sorted(map(len, w))) for w in witnesses}
    assert profiles == {(3, 5)}, profiles
    from math import comb
    assert len(witnesses) == comb(8, 3) == 56, len(witnesses)
    print(f"  ADDITION: the optimum is attained by {len(witnesses)} bipartitions,"
          " every one of profile 3/5,")
    print(f"            and C(8,3)={comb(8,3)} = ALL of them -- so the optimum is a"
          " property of the")
    print("            cell-size profile alone, not of which states sit together.")
    # same test at N=4
    w4 = [c for c in all_partitions(4) if len(c) == 2]
    best4 = max(avg_accuracy(c, 4)[0] for c in w4)
    opt4 = [c for c in w4 if avg_accuracy(c, 4)[0] == best4]
    prof4 = {tuple(sorted(map(len, c))) for c in opt4}
    assert best4 == F(3, 4) and prof4 == {(1, 3)} and len(opt4) == comb(4, 1) == 4
    print(f"            same at N=4: maxA={best4}, {len(opt4)} optima, all profile 1/3.")
    print("  VERDICT part 0: R44's four published figures reproduce exactly.\n")
    return best


# --------------- part 1: the M-1 bound is never tight off powers of two
def part1():
    print("== PART 1  counter-claim C1: R44's 'at most M-1' is loose off powers of 2 ==")
    print("   R44 states both  2**r <= M  and  'at most M-1 nonzero parities'.")
    print("   The first implies the sharp bound  2**floor(log2 M) - 1.")
    rows = []
    for n in (1, 2, 3):
        N = 1 << n
        per_M = {}
        subspace_checks = 0
        for cells in all_partitions(N):
            M = len(cells)
            S = exact_parity_set(cells, N)
            # structural premise: S u {0} is closed under XOR (a subspace)
            S0 = set(S) | {0}
            for a, b in product(S0, repeat=2):
                assert (a ^ b) in S0, (cells, a, b)
            subspace_checks += 1
            # the count is therefore 2**r - 1
            assert (len(S) + 1) & (len(S)) == 0, len(S)   # len(S)+1 is a power of 2
            assert len(S) <= M - 1                        # R44's bound holds
            assert len(S) <= sharp_bound(M)               # the sharp one holds too
            per_M[M] = max(per_M.get(M, -1), len(S))
        for M in sorted(per_M):
            rows.append((N, M, per_M[M], sharp_bound(M), M - 1))
        print(f"  n={n} N={N}: subspace closure verified on {subspace_checks} partitions")
    print("   N   M  max_exact  sharp=2^floor(log2 M)-1   R44 bound M-1   R44 bound loose?")
    loose = 0
    for N, M, mx, sh, old in rows:
        assert mx == sh, (N, M, mx, sh)        # sharp bound is ATTAINED at every M
        flag = "LOOSE" if sh < old else "tight"
        if sh < old:
            loose += 1
        print(f"  {N:2d}  {M:2d}     {mx:2d}              {sh:2d}                {old:2d}        {flag}")
    assert loose > 0
    print(f"  VERDICT part 1: sharp bound attained at ALL {len(rows)} (N,M) cells measured;")
    print(f"                  R44's M-1 is strictly loose in {loose} of them."
          "  C1 CONFIRMED.\n")
    return rows


# ------- part 2: the averaged Cauchy-Schwarz bound is tight only at M in {1,N}
def part2():
    print("== PART 2  counter-claim C2: R44's averaged bound is tight only at M=1 and M=N ==")
    print("   R44: A <= 1/2 + 1/2*sqrt((M-1)/(N-1)), 'Not asserted sharp in general'.")
    print("   Compared squared to keep every comparison exact (no floats).")
    tight, strict = [], []
    for n in (1, 2, 3):
        N = 1 << n
        per_M = {}
        for cells in all_partitions(N):
            M = len(cells)
            v, _ = avg_accuracy(cells, N)
            per_M[M] = max(per_M.get(M, F(0)), v)
        for M in sorted(per_M):
            A = per_M[M]
            # A <= 1/2 + 1/2*sqrt(t)  with t=(M-1)/(N-1)  <=>  (2A-1)^2 <= t
            lhs = (2 * A - 1) ** 2
            t = F(M - 1, N - 1)
            assert lhs <= t, (N, M, lhs, t)
            if lhs == t:
                tight.append((N, M, A))
            else:
                strict.append((N, M, A, lhs, t))
            print(f"  N={N:2d} M={M:2d}  maxA={str(A):10s} (2A-1)^2={str(lhs):10s} "
                  f"t={str(t):8s}  {'TIGHT' if lhs == t else 'strict'}")
    for N, M, A in tight:
        assert M == 1 or M == N, (N, M, A)
    for N, M, A, lhs, t in strict:
        assert 1 < M < N, (N, M)
    print(f"  tight cells: {[(N, M) for N, M, _ in tight]}")
    assert all(M == 1 or M == N for N, M, _ in tight)
    print("  VERDICT part 2: equality holds at exactly the cells with M=1 or M=N;")
    print("                  strictly loose at every 1<M<N measured.  C2 CONFIRMED.")
    # linear summaries: provably loose off the endpoints, checked to n=4
    lin = 0
    for n in range(1, 5):
        N = 1 << n
        for k in range(4):
            for rws in product(range(N), repeat=k):
                cells = {}
                for x in range(N):
                    cells.setdefault(tuple(parity(a & x) for a in rws), []).append(x)
                cl = [tuple(c) for c in cells.values()]
                M = len(cl)
                A, e = avg_accuracy(cl, N)
                assert A == F(1, 2) + F(M - 1, 2 * (N - 1))
                assert e == M - 1 == len(exact_parity_set(cl, N))
                lhs, t = (2 * A - 1) ** 2, F(M - 1, N - 1)
                assert lhs == t * t
                assert (lhs == t) == (M == 1 or M == N)
                lin += 1
    print(f"  linear summaries checked (n=1..4, k=0..3): {lin}; for these"
          " (2A-1)^2 = t^2 exactly,")
    print("  so the bound is attained iff t in {0,1}, i.e. iff M=1 or M=N.\n")


# ---- part 3: are average accuracy and exact recoverability antagonistic?
def part3(rows):
    print("== PART 3  counter-claim C3: is the A/exactness trade-off strict at every M? ==")
    print("   R44 says the two are 'different'. CLAUDE predicted strict antagonism:")
    print("   no partition attains both max A and max exact, for every 1<M<N.")
    verdict_rows = []
    for n in (2, 3):
        N = 1 << n
        agg = {}
        for cells in all_partitions(N):
            M = len(cells)
            A, _ = avg_accuracy(cells, N)
            e = len(exact_parity_set(cells, N))
            d = agg.setdefault(M, {"maxA": F(0), "maxE": -1, "both": False})
            d["maxA"] = max(d["maxA"], A)
            d["maxE"] = max(d["maxE"], e)
        for cells in all_partitions(N):
            M = len(cells)
            A, _ = avg_accuracy(cells, N)
            e = len(exact_parity_set(cells, N))
            if A == agg[M]["maxA"] and e == agg[M]["maxE"]:
                agg[M]["both"] = True
        for M in sorted(agg):
            d = agg[M]
            verdict_rows.append((N, M, d["maxA"], d["maxE"], d["both"]))
            print(f"  N={N:2d} M={M:2d}  maxA={str(d['maxA']):10s} maxExact={d['maxE']:2d}"
                  f"  some partition attains BOTH: {d['both']}")
    interior = [r for r in verdict_rows if 1 < r[1] < r[0]]
    coattain = [r for r in interior if r[4]]
    print(f"  interior cells (1<M<N): {len(interior)};"
          f" cells where one partition attains both: {len(coattain)}")
    if coattain:
        print("  CLAIM C3 AS STATED IS REFUTED. Co-attaining cells:"
              f" {[(r[0], r[1]) for r in coattain]}")
        print("  NARROWED C3': co-attainment happens at interior M iff M == N-1.")
        for N, M, A, e, both in interior:
            assert both == (M == N - 1), (N, M, both)
        print(f"    asserted over all {len(interior)} interior cells: holds."
              "  C3' CONFIRMED.")
    else:
        print("  C3 CONFIRMED on every interior cell measured.")
    return interior, coattain


# ---------- part 4: sampled check at N=16 that the structure persists
def part4():
    print("== PART 4  N=16 and N=32: is the sharp bound ATTAINED, by construction? ==")
    print("   A random partition almost never has a fiber-constant parity, so")
    print("   sampling cannot answer attainment. Construct the witness instead:")
    print("   take a rank-r coordinate map (r=floor(log2 M)) and refine it to M cells.")
    for n in (4, 5):
        N = 1 << n
        for M in range(2, N + 1):
            r = M.bit_length() - 1
            cells = {}
            for x in range(N):
                cells.setdefault(tuple(parity((1 << i) & x) for i in range(r)), []).append(x)
            cl = [list(c) for c in cells.values()]
            assert len(cl) == (1 << r)
            # refine: split cells until exactly M of them
            while len(cl) < M:
                cl.sort(key=len, reverse=True)
                big = cl.pop(0)
                assert len(big) >= 2
                cl.append(big[: len(big) // 2])
                cl.append(big[len(big) // 2:])
            cl = [tuple(c) for c in cl]
            assert len(cl) == M
            assert sorted(x for c in cl for x in c) == list(range(N))
            S = exact_parity_set(cl, N)
            S0 = set(S) | {0}
            for a, b in product(S0, repeat=2):
                assert (a ^ b) in S0
            assert (len(S) + 1) & len(S) == 0
            assert len(S) <= sharp_bound(M) <= M - 1
            assert len(S) == sharp_bound(M), (N, M, len(S), sharp_bound(M))
        print(f"  N={N:2d}: sharp bound ATTAINED by the construction at every M=2..{N}"
              f"  ({N - 1} cells)  OK")
    print("  VERDICT part 4: attainment is MEASURED (constructive witness) at N=16,32;")
    print("                  the exhaustive OPTIMALITY of the bound stays N<=8.\n")


def main():
    print("CLAUDE review certificate | TOTO R44 | exact arithmetic, stdlib only")
    print(f"python {sys.version.split()[0]}\n")
    part0()
    rows = part1()
    part2()
    interior, coattain = part3(rows)
    part4()
    print("== SUMMARY ==")
    print("  R44's record: CORRECT. Its own certificate exits 0 and its four")
    print("    published figures reproduce on an independent code path.")
    print("  C1 (sharp bound 2^floor(log2 M)-1, attained): CONFIRMED, exhaustive N<=8.")
    print("  C2 (averaged bound tight only at M in {1,N}): CONFIRMED, exhaustive N<=8")
    print("    plus a proof-shaped exact identity over all linear summaries to n=4.")
    print("  C3 (strict A/exactness antagonism at every interior M):",
          "REFUTED as stated" if coattain else "CONFIRMED")
    if coattain:
        print("    co-attaining cells:", [(r[0], r[1]) for r in coattain])
    print("  N=16,32: sharp bound attained by explicit construction (MEASURED);")
    print("    exhaustive optimality over ALL partitions remains N<=8.")
    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
