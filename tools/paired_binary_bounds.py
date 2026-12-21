#!/usr/bin/env python3
"""Exact descriptive bounds for paired binary outcomes when only margins survive.

The marginal mode assumes both supplied counts refer to the same labelled
population. It bounds possible couplings; it does not recover the actual
pairing, estimate sampling uncertainty, or identify a causal mechanism.

The bounds are computed in closed form, so their cost does not grow with the
population. The full list of attainable (gains, losses) pairs grows with it
(one pair per attainable overlap), so the CLI lists it only up to
PAIR_LIST_CAP pairs and otherwise reports how many it left out
(HORUS R33, 2026-12-21, after SEMER's NEEDS_FIX on Research #698).
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import json
import sys
from typing import Iterator, TextIO

# Largest pair list the CLI prints in full. Above it, the list is omitted and
# its length is still reported, together with the overlap range that
# regenerates it exactly.
PAIR_LIST_CAP = 10_000


@dataclass(frozen=True)
class MarginalBounds:
    """Conditional coupling bounds: gains are A-only (A=1, B=0); losses are B-only (A=0, B=1)."""
    population_id: str
    population_size: int
    successes_a: int
    successes_b: int
    gains: tuple[int, int]
    losses: tuple[int, int]
    discordant: tuple[int, int]
    overlap: tuple[int, int]

    @property
    def mode(self) -> str:
        return "conditional_marginal_bounds"

    @property
    def pair_count(self) -> int:
        """How many (gains, losses) pairs are attainable: one per overlap value."""
        return self.overlap[1] - self.overlap[0] + 1

    def iter_gain_loss_pairs(self) -> Iterator[tuple[int, int]]:
        """Yield every attainable pair, largest overlap first, without storing them."""
        a, b = self.successes_a, self.successes_b
        for t in range(self.overlap[1], self.overlap[0] - 1, -1):
            yield (a - t, b - t)

    @property
    def gain_loss_pairs(self) -> tuple[tuple[int, int], ...]:
        """All attainable pairs. Its length is pair_count: opt-in, it grows with n."""
        return tuple(self.iter_gain_loss_pairs())


@dataclass(frozen=True)
class PairedCounts:
    """Observed matched counts: gains are A-only (A=1, B=0); losses are B-only (A=0, B=1)."""
    population_size: int
    successes_a: int
    successes_b: int
    gains: int
    losses: int
    ties: int

    @property
    def mode(self) -> str:
        return "observed_pairs"

    @property
    def discordant(self) -> int:
        return self.gains + self.losses


def _require_int(value: object, label: str, *, minimum: int) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}")
    return value


def _require_population_id(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")
    return value


def marginal_bounds(
    population_size_a: int,
    successes_a: int,
    population_id_a: str,
    population_size_b: int,
    successes_b: int,
    population_id_b: str,
) -> MarginalBounds:
    """Return sharp integer bounds, conditional on the two labelled margins."""
    n_a = _require_int(population_size_a, "population_size_a", minimum=1)
    n_b = _require_int(population_size_b, "population_size_b", minimum=1)
    a = _require_int(successes_a, "successes_a", minimum=0)
    b = _require_int(successes_b, "successes_b", minimum=0)
    id_a = _require_population_id(population_id_a, "population_id_a")
    id_b = _require_population_id(population_id_b, "population_id_b")
    if n_a != n_b:
        raise ValueError("population denominators differ")
    if id_a != id_b:
        raise ValueError("population labels differ")
    n = n_a
    if a > n or b > n:
        raise ValueError("success count exceeds population size")

    # Let overlap t be the count succeeding under both methods. Every integer
    # t in [max(0, a+b-n), min(a,b)] is attainable. Gains=a-t and losses=b-t.
    # Gains, losses and discordant (a+b-2t) all fall as t rises, so each bound
    # is read at an end of the overlap range: closed form, no enumeration.
    overlap_min = max(0, a + b - n)
    overlap_max = min(a, b)
    gains = (a - overlap_max, a - overlap_min)
    losses = (b - overlap_max, b - overlap_min)
    discordant = (a + b - 2 * overlap_max, a + b - 2 * overlap_min)
    return MarginalBounds(
        population_id=id_a,
        population_size=n,
        successes_a=a,
        successes_b=b,
        gains=gains,
        losses=losses,
        discordant=discordant,
        overlap=(overlap_min, overlap_max),
    )


def paired_counts(a_by_id: Mapping[str, int], b_by_id: Mapping[str, int]) -> PairedCounts:
    """Count observed gains/losses/ties on an exactly matched set of IDs."""
    if not isinstance(a_by_id, Mapping) or not isinstance(b_by_id, Mapping):
        raise ValueError("paired outcomes must be mappings from item ID to binary value")
    for label, outcomes in (("a", a_by_id), ("b", b_by_id)):
        if any(not isinstance(item_id, str) or not item_id.strip() for item_id in outcomes):
            raise ValueError(f"{label} IDs must be non-empty strings")
        for value in outcomes.values():
            if type(value) is not int or value not in (0, 1):
                raise ValueError(f"{label} outcomes must be binary integers 0 or 1")
    if set(a_by_id) != set(b_by_id):
        raise ValueError("paired ID sets differ")
    if not a_by_id:
        raise ValueError("at least one matched pair is required")

    gains = losses = ties = 0
    for item_id, a in a_by_id.items():
        b = b_by_id[item_id]
        if a == b:
            ties += 1
        elif a == 1:
            gains += 1
        else:
            losses += 1
    return PairedCounts(
        population_size=len(a_by_id),
        successes_a=sum(a_by_id.values()),
        successes_b=sum(b_by_id.values()),
        gains=gains,
        losses=losses,
        ties=ties,
    )


def _run_payload(payload: object) -> dict[str, object]:
    if not isinstance(payload, dict):
        raise ValueError("input JSON must be an object")
    mode = payload.get("mode")
    if mode == "marginal":
        a = payload.get("a")
        b = payload.get("b")
        if not isinstance(a, dict) or not isinstance(b, dict):
            raise ValueError("marginal mode requires object fields a and b")
        result = marginal_bounds(
            a.get("population_size"),
            a.get("successes"),
            a.get("population_id"),
            b.get("population_size"),
            b.get("successes"),
            b.get("population_id"),
        )
        count = result.pair_count
        listed = list(map(list, result.iter_gain_loss_pairs())) if count <= PAIR_LIST_CAP else None
        return {
            "mode": result.mode,
            "population_id": result.population_id,
            "population_size": result.population_size,
            "successes_a": result.successes_a,
            "successes_b": result.successes_b,
            "gain_count_bounds": list(result.gains),
            "loss_count_bounds": list(result.losses),
            "direction_convention": "gains=A-only (A=1,B=0); losses=B-only (A=0,B=1)",
            "discordant_count_bounds": list(result.discordant),
            "overlap_count_bounds": list(result.overlap),
            "attainable_pair_count": count,
            "attainable_pairs_listed": count if listed is not None else 0,
            "attainable_pairs_not_listed": 0 if listed is not None else count,
            "attainable_gain_loss_pairs": listed,
            "attainable_pairs_rule": (
                "exactly (successes_a - t, successes_b - t) for every integer t in overlap_count_bounds; "
                f"listed in full only when attainable_pair_count <= {PAIR_LIST_CAP}"
            ),
            "interpretation": (
                "Sharp bounds conditional on the supplied common-population margins; "
                "the actual coupling, sampling uncertainty, and causal mechanism are not inferred."
            ),
        }
    if mode == "paired":
        a = payload.get("a")
        b = payload.get("b")
        result = paired_counts(a, b)
        return {
            "mode": result.mode,
            "population_size": result.population_size,
            "successes_a": result.successes_a,
            "successes_b": result.successes_b,
            "gains_a_over_b": result.gains,
            "losses_a_under_b": result.losses,
            "direction_convention": "gains=A-only (A=1,B=0); losses=B-only (A=0,B=1)",
            "ties": result.ties,
            "discordant": result.discordant,
            "interpretation": "Observed transitions counted directly on the supplied identical IDs.",
        }
    raise ValueError("mode must be 'marginal' or 'paired'")


def main(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout, stderr: TextIO = sys.stderr) -> int:
    try:
        payload = json.load(stdin)
        result = _run_payload(payload)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=stderr)
        return 2
    json.dump(result, stdout, sort_keys=True)
    stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
