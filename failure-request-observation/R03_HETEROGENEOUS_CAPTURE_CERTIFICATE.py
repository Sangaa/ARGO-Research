#!/usr/bin/env python3
"""Exact finite certificate: equal average capture does not fix the count law."""
from fractions import Fraction


def poisson_binomial(probabilities):
    masses = [Fraction(1)]
    for p in probabilities:
        updated = [Fraction(0)] * (len(masses) + 1)
        for count, mass in enumerate(masses):
            updated[count] += mass * (1 - p)
            updated[count + 1] += mass * p
        masses = updated
    return masses


vectors = {
    "homogeneous": [Fraction(1, 2), Fraction(1, 2)],
    "heterogeneous": [Fraction(1), Fraction(0)],
}

laws = {name: poisson_binomial(qs) for name, qs in vectors.items()}
means = {name: sum(qs, Fraction(0)) for name, qs in vectors.items()}

assert means["homogeneous"] == means["heterogeneous"]
assert laws["homogeneous"] == [Fraction(1, 4), Fraction(1, 2), Fraction(1, 4)]
assert laws["heterogeneous"] == [Fraction(0), Fraction(1), Fraction(0)]

print("probability vectors have equal mean:", means["homogeneous"])
for name in vectors:
    print(name, "P(X=0..2) =", ", ".join(str(value) for value in laws[name]))
