"""Regression for the gross/net retrieval-value boundary in PR #246."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from selector import compare_worst_case_retrieval, zero_regression_gate


def main():
    for cost, expected in ((Fraction(1, 2), Fraction(1, 2)),
                           (Fraction(1), Fraction(0)),
                           (Fraction(3, 2), Fraction(-1, 2))):
        result = compare_worst_case_retrieval(4, 2, 2, zero_regression_gate(), cost)
        assert result.gross_value_of_pairing == 1
        assert result.net_value_of_pairing == expected, "net value must include cost"
        assert result.robust_value_of_pairing == result.gross_value_of_pairing
        assert result.retrieve_is_strictly_better == (expected > 0)
        print(f"cost={cost} gross={result.gross_value_of_pairing} net={result.net_value_of_pairing} retrieve={result.retrieve_is_strictly_better}")
    count = 0
    for n in range(1, 13):
        for a in range(n + 1):
            for b in range(n + 1):
                for cost in (Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3, 2)):
                    result = compare_worst_case_retrieval(n, a, b, zero_regression_gate(), cost)
                    assert result.gross_value_of_pairing >= 0
                    assert result.robust_value_of_pairing == result.gross_value_of_pairing
                    assert result.net_value_of_pairing == result.worst_loss_without_pairing - result.worst_loss_after_pairing
                    assert result.retrieve_is_strictly_better == (result.net_value_of_pairing > 0)
                    count += 1
    assert count == 3272
    print(f"bounded combinations={count}; RESULT=PASS")


if __name__ == "__main__":
    main()
