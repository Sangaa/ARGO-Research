#!/usr/bin/env python3
"""
THOTH RR-Z joint phase map:
  operational record noise g_Z
  x same-specimen remaining usability v(PARTIAL)

Patch status: 2026-10-08 corrected joint-boundary output.

Authoritative corrected same-specimen H2 boundary:

    v_PARTIAL * (0.76 - 0.56 * g_Z) > 0.53

Equivalently:

    v_crit(g_Z) = 0.53 / (0.76 - 0.56 * g_Z)
    g_Z^crit(v_PARTIAL=1) = 0.410714285714...

Important separation:

    g_Z ~= 0.479166666667 belongs to the record-noise-only slice.
    It is not the corrected same-specimen joint boundary.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class BoundaryPoint:
    g_z: float
    v_partial: float
    margin: float
    survives: bool


def corrected_joint_margin(g_z: float, v_partial: float) -> float:
    """Positive margin means H1 LOW / H2 CLAMP survives under corrected joint semantics."""
    return v_partial * (0.76 - 0.56 * g_z) - 0.53


def vcrit_for_g(g_z: float) -> Optional[float]:
    denom = 0.76 - 0.56 * g_z
    if denom <= 0:
        return None
    vc = 0.53 / denom
    if vc > 1.0:
        return None
    return vc


def gcrit_for_v(v_partial: float) -> Optional[float]:
    if v_partial <= 0:
        return None
    g = (0.76 - (0.53 / v_partial)) / 0.56
    if g < 0 or g > 1:
        return None
    return g


def point(g_z: float, v_partial: float) -> BoundaryPoint:
    margin = corrected_joint_margin(g_z, v_partial)
    return BoundaryPoint(g_z=g_z, v_partial=v_partial, margin=margin, survives=margin > 0)


def main() -> None:
    print("RR-Z corrected joint g_Z x v(PARTIAL) phase map")
    print("boundary: v_PARTIAL * (0.76 - 0.56*g_Z) > 0.53")
    print()

    print("anchors")
    print(f"v_crit(g_Z=0) = {vcrit_for_g(0.0):.12f}")
    print(f"g_Z^crit(v_PARTIAL=1) = {gcrit_for_v(1.0):.12f}")
    print("record_noise_only_g_Z_crit = 0.479166666667  # separate slice, not joint boundary")
    print()

    print("vcrit by g_Z under corrected joint boundary")
    for g in [0.00, 0.10, 0.20, 0.30, 0.40, 0.410714285714, 0.45, 0.47, 0.48, 0.50]:
        vc = vcrit_for_g(g)
        print(f"g={g:.12f} vcrit={vc if vc is None else f'{vc:.12f}'}")

    gvals = [0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.48, 0.50]
    vvals = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]
    print()
    print("phase map: C = corrected joint condition survives; . = not surviving")
    print("gvals", gvals)
    for v in vvals:
        row = []
        for g in gvals:
            row.append("C" if point(g, v).survives else ".")
        print(v, "".join(row))

    tested = 0
    survive = 0
    for gi in range(0, 51):
        g = gi / 100.0
        for vi in range(10, 101):
            v = vi / 100.0
            tested += 1
            if point(g, v).survives:
                survive += 1
    print()
    print("fine grid tested", tested)
    print("fine grid survive", survive)


if __name__ == "__main__":
    main()
