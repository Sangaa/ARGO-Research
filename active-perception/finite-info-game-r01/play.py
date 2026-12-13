"""Play one synthetic finite information-acquisition puzzle in a terminal."""

from __future__ import annotations

import argparse
import importlib.util
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

_HERE = Path(__file__).parent
_SPEC = importlib.util.spec_from_file_location("finite_info_game_solver", _HERE / "solver.py")
_SOLVER = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = _SOLVER
_SPEC.loader.exec_module(_SOLVER)


def sample(distribution: tuple[Fraction, ...], rng: random.Random) -> int:
    scale = 1
    for p in distribution:
        scale = scale * p.denominator // __import__("math").gcd(scale, p.denominator)
    counts = [p.numerator * (scale // p.denominator) for p in distribution]
    pick = rng.randrange(sum(counts))
    for i, count in enumerate(counts):
        if pick < count:
            return i
        pick -= count
    raise AssertionError("categorical sampler fell through")


def play(puzzle: _SOLVER.Puzzle, seed: int) -> None:
    rng = random.Random(seed)
    hidden_i = sample(puzzle.prior, rng)
    hidden_state = puzzle.states[hidden_i]
    belief = puzzle.prior
    remaining = sum((1 << i) for i, q in enumerate(puzzle.questions) if q.available)
    total_question_cost = Fraction()
    history: list[str] = []
    print(f"Puzzle: {puzzle.name}  |  objective: question cost + terminal loss")
    print("Choose a question name to inspect, a terminal action to stop, or 'help'.")

    while True:
        recommendation = _SOLVER.solve(puzzle, belief, remaining)
        print(f"\nCurrent exact optimum: {_SOLVER.show(Fraction(recommendation['value']))}; "
              f"recommended next: {recommendation['optimal_first_action']}")
        for i, q in enumerate(puzzle.questions):
            if remaining & (1 << i):
                print(f"  {q.name}: cost={_SOLVER.show(q.cost)}")
        print("  actions: " + ", ".join(puzzle.actions))
        try:
            choice = input("> ").strip()
        except EOFError:
            print("Input ended; game closed without a terminal decision.")
            return
        if choice == "help":
            print("Observation outcomes are sampled from the declared likelihoods; the hidden state stays concealed until you stop.")
            continue
        q_index = next((i for i, q in enumerate(puzzle.questions)
                        if q.name == choice and remaining & (1 << i)), None)
        if q_index is not None:
            question = puzzle.questions[q_index]
            outcome_i = sample(question.likelihoods[hidden_i], rng)
            outcome = question.outcomes[outcome_i]
            p_out = sum((belief[si] * question.likelihoods[si][outcome_i]
                         for si in range(len(puzzle.states))), Fraction())
            belief = tuple(
                belief[si] * question.likelihoods[si][outcome_i] / p_out
                for si in range(len(puzzle.states))
            )
            total_question_cost += question.cost
            remaining &= ~(1 << q_index)
            history.append(f"{question.name}={outcome}")
            print(f"Observed {question.name} -> {outcome}")
            continue
        if choice in puzzle.actions:
            action_i = puzzle.actions.index(choice)
            terminal_loss = puzzle.losses[action_i][hidden_i]
            total = total_question_cost + terminal_loss
            optimum = Fraction(recommendation["value"])
            print(f"History: {', '.join(history) if history else '(no questions)'}")
            print(f"Hidden state: {hidden_state}; chosen action: {choice}")
            print(f"Realized cost + loss: {_SOLVER.show(total)}; current optimal expected value: {_SOLVER.show(optimum)}")
            return
        if choice in {"quit", "exit"}:
            print("Game ended without a terminal decision.")
            return
        print("Unknown or unavailable choice. Type 'help' for instructions.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", type=Path, default=_HERE / "examples.json")
    parser.add_argument("--example", type=int, default=0, help="zero-based example index")
    parser.add_argument("--seed", type=int, default=1, help="hidden-state/outcome sampling seed")
    args = parser.parse_args()
    suite = json.loads(args.examples.read_text(encoding="utf-8"))
    try:
        data = suite["examples"][args.example]["puzzle"]
    except IndexError:
        parser.error("example index is outside the file")
    play(_SOLVER.load_puzzle(data), args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
