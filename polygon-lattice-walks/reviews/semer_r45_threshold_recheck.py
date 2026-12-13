#!/usr/bin/env python3
"""Exact recheck of the R45 reliability threshold at c = 1/10.

Enumerates all 127 unordered two-cell partitions of the eight three-bit states.
Each partition loss is piecewise affine in r. The script collects every local
retrieval breakpoint and every pairwise affine crossing, then checks the exact
lower envelope at all such points and in every open interval between them.
Standard library only; no network or external data.
"""
from fractions import Fraction as F
from itertools import combinations

STATES = tuple(range(8))
QUERIES = tuple(range(1, 8))
COST = F(1, 10)
COORDINATE = 85
ONE_STATE = 1
R_STAR = F(29, 30)


def cells(mask):
    return (
        tuple(x for x in STATES if mask >> x & 1),
        tuple(x for x in STATES if not (mask >> x & 1)),
    )


def terms(mask):
    out = []
    for cell in cells(mask):
        for query in QUERIES:
            ones = sum((query & state).bit_count() % 2 for state in cell)
            error = F(min(ones, len(cell) - ones), len(cell))
            weight = F(len(cell), 56)  # P(cell) * P(query)
            out.append((error, weight))
    return tuple(out)


MASKS = tuple(range(1, 255, 2))  # state 0 is in the first cell; complements counted once
TERMS = {mask: terms(mask) for mask in MASKS}
assert len(MASKS) == 127


def loss(mask, r):
    return sum(
        weight * min(error, COST + (1 - r) * error)
        for error, weight in TERMS[mask]
    )


def affine_loss(mask, r_inside):
    """Return (intercept, slope) on the interval containing r_inside."""
    intercept = F(0)
    slope = F(0)
    for error, weight in TERMS[mask]:
        if r_inside * error > COST:  # retrieval is strictly better inside this interval
            intercept += weight * (COST + error)
            slope -= weight * error
        else:
            intercept += weight * error
    return intercept, slope


def exact_winners(r):
    values = {mask: loss(mask, r) for mask in MASKS}
    best = min(values.values())
    return best, tuple(mask for mask, value in values.items() if value == best)


def envelope_check_points():
    # Local min() branch changes only at r = COST/error.
    kinks = {F(0), F(1)}
    for mask in MASKS:
        for error, _ in TERMS[mask]:
            if error:
                point = COST / error
                if 0 < point < 1:
                    kinks.add(point)
    kinks = sorted(kinks)

    # Between adjacent local kinks every mask has one affine loss. The global
    # winner can change only where two such lines cross.
    critical = set(kinks)
    pair_crossings = 0
    for left, right in zip(kinks, kinks[1:]):
        middle = (left + right) / 2
        lines = {mask: affine_loss(mask, middle) for mask in MASKS}
        for i, first in enumerate(MASKS):
            a1, b1 = lines[first]
            for second in MASKS[i + 1:]:
                a2, b2 = lines[second]
                if b1 == b2:
                    continue
                crossing = (a2 - a1) / (b1 - b2)
                if left < crossing < right:
                    critical.add(crossing)
                    pair_crossings += 1

    ordered = sorted(critical)
    checks = set(ordered)
    checks.update((left + right) / 2 for left, right in zip(ordered, ordered[1:]))
    return kinks, ordered, sorted(checks), pair_crossings


def main():
    kinks, critical, checks, pair_crossings = envelope_check_points()

    # The exact transition is inclusive as an envelope tie at r=29/30.
    for r in checks:
        _, winners = exact_winners(r)
        if r > R_STAR:
            assert COORDINATE in winners, (r, winners)
        elif r < R_STAR:
            assert COORDINATE not in winners, (r, winners)
        else:
            assert COORDINATE in winners and ONE_STATE in winners, winners

    best_star, star_winners = exact_winners(R_STAR)
    assert best_star == F(1, 10)
    assert COORDINATE in star_winners and ONE_STATE in star_winners

    # In the interval called the "fourth summary" region in the earlier review,
    # the exact envelope is the one-state/seven-state partition.
    lower, upper = F(4, 5), F(19, 20)
    interval_checks = [r for r in checks if lower < r < upper]
    assert interval_checks
    for r in interval_checks:
        _, winners = exact_winners(r)
        assert all(mask.bit_count() in (1, 7) for mask in winners), (r, winners)

    best_19, winners_19 = exact_winners(F(19, 20))
    coord_19 = loss(COORDINATE, F(19, 20))
    one_19 = loss(ONE_STATE, F(19, 20))
    assert ONE_STATE in winners_19 and COORDINATE not in winners_19
    assert coord_19 == F(3, 28)
    assert one_19 == F(17, 160)
    assert coord_19 - one_19 == F(1, 1120)

    best_39, winners_39 = exact_winners(F(39, 40))
    assert COORDINATE in winners_39
    assert best_39 == F(27, 280)

    print("unordered two-cell partitions:", len(MASKS))
    print("local r breakpoints:", len(kinks), "affine intervals:", len(kinks) - 1)
    print("pairwise affine crossings examined:", pair_crossings)
    print("critical r values:", len(critical), "exact point/interval checks:", len(checks))
    print("fourth-summary interval (4/5, 19/20): one-state / seven-state")
    print("coordinate-to-singleton envelope boundary:", R_STAR)
    print("at r=29/30: coordinate loss =", loss(COORDINATE, R_STAR),
          "one-state loss =", loss(ONE_STATE, R_STAR), "tie =", best_star)
    print("at r=19/20: coordinate =", coord_19, "one-state =", one_19,
          "coordinate excess =", coord_19 - one_19)
    print("at r=39/40: coordinate is optimal; minimum =", best_39)
    print("all exact assertions passed")


if __name__ == "__main__":
    main()
