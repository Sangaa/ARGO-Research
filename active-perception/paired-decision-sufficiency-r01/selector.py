"""Exact decision-invariance check over all binary couplings allowed by margins."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Mapping, NamedTuple


class JointTable(NamedTuple):
    neither: int
    a_only: int
    b_only: int
    both: int


Loss = Callable[[JointTable], int | Fraction]


@dataclass(frozen=True)
class DecisionResult:
    feasible_tables: tuple[JointTable, ...]
    optimal_actions_by_table: tuple[tuple[str, ...], ...]
    common_optimal_actions: tuple[str, ...]

    @property
    def pairing_required_for_oracle_optimal_action(self) -> bool:
        return not self.common_optimal_actions


@dataclass(frozen=True)
class RetrievalResult:
    worst_loss_without_pairing: Fraction
    worst_loss_after_pairing_before_cost: Fraction
    retrieval_cost: Fraction

    @property
    def worst_loss_after_pairing(self) -> Fraction:
        return self.worst_loss_after_pairing_before_cost + self.retrieval_cost

    @property
    def gross_value_of_pairing(self) -> Fraction:
        """Worst-case loss reduction before paying for retrieval."""
        return self.worst_loss_without_pairing - self.worst_loss_after_pairing_before_cost

    @property
    def net_value_of_pairing(self) -> Fraction:
        """Worst-case loss reduction after retrieval cost; may be negative."""
        return self.gross_value_of_pairing - self.retrieval_cost

    @property
    def robust_value_of_pairing(self) -> Fraction:
        """Compatibility alias for GROSS value, not the retrieval decision."""
        return self.gross_value_of_pairing

    @property
    def retrieve_is_strictly_better(self) -> bool:
        return self.worst_loss_after_pairing < self.worst_loss_without_pairing


def _integer(value: object, name: str, minimum: int) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def feasible_tables(population_size: int, successes_a: int, successes_b: int) -> tuple[JointTable, ...]:
    """Return every joint table compatible with two binary margins."""
    n = _integer(population_size, "population_size", 1)
    a = _integer(successes_a, "successes_a", 0)
    b = _integer(successes_b, "successes_b", 0)
    if a > n or b > n:
        raise ValueError("success count exceeds population size")
    lo, hi = max(0, a + b - n), min(a, b)
    rows = []
    for both in range(lo, hi + 1):
        a_only = a - both
        b_only = b - both
        neither = n - a_only - b_only - both
        rows.append(JointTable(neither, a_only, b_only, both))
    return tuple(rows)


def assess_decision(
    population_size: int,
    successes_a: int,
    successes_b: int,
    action_losses: Mapping[str, Loss],
) -> DecisionResult:
    """Find actions minimizing declared loss under every compatible pairing.

    A common optimal action means margins suffice to choose an action that is
    optimal for every compatible joint table. Otherwise paired data is required
    for an oracle-optimal action. This does not choose a minimax action.
    """
    if not isinstance(action_losses, Mapping) or not action_losses:
        raise ValueError("action_losses must be a non-empty mapping")
    if any(not isinstance(name, str) or not name.strip() for name in action_losses):
        raise ValueError("action names must be non-empty strings")
    if any(not callable(loss) for loss in action_losses.values()):
        raise ValueError("each action loss must be callable")

    tables = feasible_tables(population_size, successes_a, successes_b)
    optimal_sets = []
    for table in tables:
        losses: dict[str, Fraction] = {}
        for action, loss in action_losses.items():
            value = loss(table)
            if isinstance(value, float) or type(value) not in (int, Fraction):
                raise ValueError("losses must return exact integers or Fractions")
            losses[action] = Fraction(value)
        minimum = min(losses.values())
        optimal_sets.append(tuple(action for action in action_losses if losses[action] == minimum))

    common = set(optimal_sets[0])
    for optimal in optimal_sets[1:]:
        common.intersection_update(optimal)
    return DecisionResult(
        feasible_tables=tables,
        optimal_actions_by_table=tuple(optimal_sets),
        common_optimal_actions=tuple(action for action in action_losses if action in common),
    )


def compare_worst_case_retrieval(
    population_size: int,
    successes_a: int,
    successes_b: int,
    action_losses: Mapping[str, Loss],
    retrieval_cost: int | Fraction,
) -> RetrievalResult:
    """Compare no-ID minimax loss with perfect-pairing minimax loss plus cost.

    This explicitly uses a worst-case criterion over all tables compatible
    with the margins. It does not estimate a probability of any pairing.
    """
    if isinstance(retrieval_cost, float) or type(retrieval_cost) not in (int, Fraction):
        raise ValueError("retrieval_cost must be an exact nonnegative integer or Fraction")
    cost = Fraction(retrieval_cost)
    if cost < 0:
        raise ValueError("retrieval_cost must be nonnegative")
    if not isinstance(action_losses, Mapping) or not action_losses:
        raise ValueError("action_losses must be a non-empty mapping")
    if any(not isinstance(name, str) or not name.strip() for name in action_losses):
        raise ValueError("action names must be non-empty strings")
    if any(not callable(loss) for loss in action_losses.values()):
        raise ValueError("each action loss must be callable")

    tables = feasible_tables(population_size, successes_a, successes_b)
    losses_by_table: list[dict[str, Fraction]] = []
    for table in tables:
        row: dict[str, Fraction] = {}
        for action, loss in action_losses.items():
            value = loss(table)
            if isinstance(value, float) or type(value) not in (int, Fraction):
                raise ValueError("losses must return exact integers or Fractions")
            row[action] = Fraction(value)
        losses_by_table.append(row)
    no_info = min(max(row[action] for row in losses_by_table) for action in action_losses)
    after_info = max(min(row.values()) for row in losses_by_table)
    return RetrievalResult(no_info, after_info, cost)


def zero_regression_gate() -> dict[str, Loss]:
    """Losses encoding: accept B iff no A-only success is lost."""
    return {
        "ACCEPT_B": lambda table: int(table.a_only > 0),
        "KEEP_A": lambda table: int(table.a_only == 0),
    }


def aggregate_score_choice(successes_a: int, successes_b: int) -> dict[str, Loss]:
    """Regret losses for choosing A or B by total success count only."""
    a = _integer(successes_a, "successes_a", 0)
    b = _integer(successes_b, "successes_b", 0)
    return {
        "CHOOSE_A": lambda _table: max(0, b - a),
        "CHOOSE_B": lambda _table: max(0, a - b),
    }
