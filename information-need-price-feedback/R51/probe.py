#!/usr/bin/env python3
"""Exact finite check of the R51 observational-equivalence construction."""
from collections import Counter
from fractions import Fraction as F

worlds = (0, 1)
prob = F(1, 2)

def model_a_observed(d):
    signal = 1 if d else None  # the fixed baseline truth is S=1
    a1 = d
    a2 = d
    y = F(a1 + a2, 2)
    return (d, signal, a1, a2, y)

def model_b_observed(u):
    d = u
    signal = 1 if d else None  # truthful whenever disclosed; S=1 in both models
    a1 = u
    a2 = u
    y = F(a1 + a2, 2)
    return (d, signal, a1, a2, y)

obs_a = Counter({model_a_observed(w): prob for w in worlds})
obs_b = Counter({model_b_observed(w): prob for w in worlds})
assert obs_a == obs_b

def model_a_do(d):
    return F(d)

def model_b_do(d):
    # Intervention changes disclosure only; common cause U still drives both actions.
    return sum((F(u) * F(1, 2) for u in worlds), F(0))

means_a = (model_a_do(0), model_a_do(1))
means_b = (model_b_do(0), model_b_do(1))
ate_a = means_a[1] - means_a[0]
ate_b = means_b[1] - means_b[0]
assert ate_a == 1
assert ate_b == 0

print("R51 exact observational-equivalence check; Fraction arithmetic")
for model_name, dist in (("A_randomized_disclosure_and_response", obs_a), ("B_common_cause_disclosure_and_response", obs_b)):
    print(model_name)
    for state, mass in sorted(dist.items(), key=lambda item: str(item[0])):
        print(f"  observed={state} probability={mass}")
print(f"observed_distributions_equal={obs_a == obs_b}")
print(f"model_A_do_means={means_a} ATE={ate_a}")
print(f"model_B_do_means={means_b} ATE={ate_b}")
print("LIMIT: verifies this constructed pair only; it is not an empirical study or a general identification theorem.")
