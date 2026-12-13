#!/usr/bin/env python3
"""Bounded exact checks for the R49 recurrence; not a proof of the full theorem."""
from fractions import Fraction as F

print("R49 bounded recurrence checks; exact rational arithmetic")
a = F(1)
print(f"immediate_feedback_alpha={a} next_error_multiplier={1-a} deadbeat={1-a == 0}")
for alpha in (F(1, 4), F(1, 2), F(1), F(5, 4)):
    stable = alpha > 0 and alpha < 1
    print(f"one_step_delay_alpha={alpha} jury_stable={stable}")

# e[t+1] = e[t] - e[t-1], starting with e[-1]=1 and e[0]=0.
values = [F(0)]
previous, current = F(1), F(0)
for _ in range(7):
    following = current - previous
    values.append(following)
    previous, current = current, following
cycle = tuple(values[:6])
assert values[6] == values[0]
assert values[7] == values[1]
print("alpha=1_one_step_delay_cycle=" + ",".join(str(v) for v in cycle))
print("cycle_repeats_after=6")
print("LIMIT: finite arithmetic checks only; Jury theorem supplies the general stability proof.")
