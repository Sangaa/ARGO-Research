#!/usr/bin/env python3
"""
H309 robustness sweep for the frozen finite POMDP.

Bounded purpose:
- reproduce the uniform-prior H=1 -> H=2 CLAMP -> HIGH reversal;
- test whether it is a knife-edge;
- scan a declared local 5D parameter box.

No constitutive-mechanics claim. No originality claim.
"""

import itertools
import math
import numpy as np

P0 = np.ones(3) / 3
LOW = np.full((3, 3), 0.25)
np.fill_diagonal(LOW, 0.50)
HIGH0 = np.full((3, 3), 0.10)
np.fill_diagonal(HIGH0, 0.80)
CLAMP = np.full((3, 3), 0.025)
np.fill_diagonal(CLAMP, 0.95)
HAZ_I0 = np.array([0.15, 0.50, 0.85])
HAZ_P0 = np.array([0.30, 0.65, 0.95])


def entropy(p):
    return -sum(float(x) * math.log2(float(x)) for x in p if x > 0)


def mi(p, channel):
    py = p @ channel
    ans = 0.0
    for i in range(len(p)):
        for j in range(channel.shape[1]):
            if p[i] > 0 and channel[i, j] > 0 and py[j] > 0:
                ans += p[i] * channel[i, j] * math.log2(channel[i, j] / py[j])
    return float(ans)


def posterior_outcomes(p, channel):
    py = p @ channel
    for j, prob in enumerate(py):
        if prob > 1e-15:
            yield float(prob), p * channel[:, j] / prob


def scaled_hazard(base, s):
    mean = float(np.mean(base))
    return np.clip(mean + s * (base - mean), 1e-12, 1 - 1e-12)


def high_outcomes(p, x, g, s, d_high):
    base = HAZ_I0 if x == "I" else HAZ_P0
    hazard = scaled_hazard(base, s)
    analog = (1 - g) * HIGH0 + g * np.ones((3, 3)) / 3

    for a in range(3):
        for h in (0, 1):
            lik = analog[:, a] * (hazard if h else 1 - hazard)
            prob = float(np.sum(p * lik))
            if prob <= 1e-15:
                continue
            post = p * lik / prob
            if h and x == "I":
                x_next = "P"
            elif h and x == "P":
                x_next = "E"
            else:
                x_next = x
            damage = d_high if h else 0.0
            yield prob, post, x_next, damage


def q_h1(p, x, lam, d_clamp, g, s, d_high):
    q = {"STOP": 0.0, "LOW": mi(p, LOW)}
    if x == "E":
        return q

    outs = list(high_outcomes(p, x, g, s, d_high))
    info = entropy(p) - sum(prob * entropy(post) for prob, post, _, _ in outs)
    damage = sum(prob * d for prob, _, _, d in outs)
    q["HIGH"] = info - lam * damage
    q["CLAMP"] = mi(p, CLAMP) - lam * d_clamp
    return q


def q_h2_uniform(lam, d_clamp, g, s, d_high):
    p = P0
    q = {"STOP": 0.0}

    q["LOW"] = mi(p, LOW) + sum(
        prob * max(q_h1(post, "I", lam, d_clamp, g, s, d_high).values())
        for prob, post in posterior_outcomes(p, LOW)
    )

    outs = list(high_outcomes(p, "I", g, s, d_high))
    info = entropy(p) - sum(prob * entropy(post) for prob, post, _, _ in outs)
    damage = sum(prob * d for prob, _, _, d in outs)
    q["HIGH"] = info - lam * damage + sum(
        prob * max(q_h1(post, x_next, lam, d_clamp, g, s, d_high).values())
        for prob, post, x_next, _ in outs
    )

    q["CLAMP"] = mi(p, CLAMP) - lam * d_clamp + sum(
        prob * max(q_h1(post, "E", lam, d_clamp, g, s, d_high).values())
        for prob, post in posterior_outcomes(p, CLAMP)
    )
    return q


def reversal(lam, d_clamp, g, s, d_high):
    q1 = q_h1(P0, "I", lam, d_clamp, g, s, d_high)
    q2 = q_h2_uniform(lam, d_clamp, g, s, d_high)
    return max(q1, key=q1.get) == "CLAMP" and max(q2, key=q2.get) == "HIGH"


def main():
    base = dict(lam=0.8, d_clamp=0.5, g=0.0, s=1.0, d_high=0.45)
    q1 = q_h1(P0, "I", **base)
    q2 = q_h2_uniform(**base)
    print("BASE H1", q1)
    print("BASE H2", q2)

    # Declared local 5D box.
    lams = np.linspace(0.6, 1.0, 9)
    dcs = np.linspace(0.4, 0.6, 9)
    gs = np.linspace(0.0, 0.2, 5)
    ss = np.linspace(0.8, 1.2, 5)
    dhs = np.linspace(0.35, 0.55, 5)

    total = 0
    hits = 0
    for lam, dc, g, s, dh in itertools.product(lams, dcs, gs, ss, dhs):
        total += 1
        hits += int(reversal(float(lam), float(dc), float(g), float(s), float(dh)))

    print("SWEEP", hits, total, hits / total)

    # Interior witness: g>0, strict inequalities.
    interior = dict(lam=0.8, d_clamp=0.5, g=0.01, s=1.0, d_high=0.45)
    q1i = q_h1(P0, "I", **interior)
    q2i = q_h2_uniform(**interior)
    h1_gap = q1i["CLAMP"] - max(v for k, v in q1i.items() if k != "CLAMP")
    h2_gap = q2i["HIGH"] - max(v for k, v in q2i.items() if k != "HIGH")
    print("INTERIOR", q1i, q2i)
    print("INTERIOR_GAPS", h1_gap, h2_gap)


if __name__ == "__main__":
    main()
