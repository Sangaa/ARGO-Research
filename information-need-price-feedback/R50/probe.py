#!/usr/bin/env python3
"""Numerically checks formula identities at finite delays; not a stability proof."""
from math import cos, isclose, pi, sin

print("R50 finite threshold-identity checks; standard library only")
for delay in range(8):
    theta = pi / (2 * delay + 1)
    from_sine = 2 * sin(pi / (4 * delay + 2))
    from_cosine = 2 * cos(delay * pi / (2 * delay + 1))
    assert isclose(from_sine, from_cosine, rel_tol=1e-12, abs_tol=1e-12)
    period = 4 * delay + 2
    print(
        f"delay={delay} theta/pi={theta/pi:.12f} "
        f"critical_gain={from_sine:.12f} period={period} identity=PASS"
    )
print("LIMIT: finite numerical identity checks only; the all-delay iff result is the cited Levin-May theorem.")
