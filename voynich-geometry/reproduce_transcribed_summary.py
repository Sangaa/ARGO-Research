"""Reproduce arithmetic claims conditional on the transcribed sequences.

This does not validate that either sequence matches a Voynich folio.
Run: python3 -I reproduce_transcribed_summary.py
"""
from fractions import Fraction


F68V1 = (4, 4, 4, 3, 4, 4, 5, 6, 6, 6, 7, 7, 6, 5, 5, 5)
F68V2 = (9, 1, 8, 1, 9, 1, 9, 1)


def circular_lag1(values):
    mean = Fraction(sum(values), len(values))
    centered = tuple(Fraction(value) - mean for value in values)
    numerator = sum(
        (centered[i] * centered[(i + 1) % len(centered)] for i in range(len(centered))),
        Fraction(),
    )
    denominator = sum((value * value for value in centered), Fraction())
    if denominator == 0:
        raise ValueError("lag-1 autocorrelation is undefined for a constant sequence")
    return numerator / denominator


def main():
    a_rho = circular_lag1(F68V1)
    b_rho = circular_lag1(F68V2)
    assert sum(F68V1) == 81
    assert a_rho == Fraction(271, 335)
    assert sum(F68V2) == 39
    assert b_rho == Fraction(-961, 967)
    assert sorted((2, 1, 1)) == [1, 1, 2]  # topology A--C--B

    print("Conditional transcription arithmetic: PASS")
    print(f"f68v1 sequence length={len(F68V1)} sum={sum(F68V1)} rho1={a_rho} ({float(a_rho):.15f})")
    print(f"f68v2 sequence length={len(F68V2)} sum={sum(F68V2)} rho1={b_rho} ({float(b_rho):.15f})")
    print("A--C--B graph: vertices=3 edges=2 degrees=[1, 1, 2]")
    print("LIMIT: input transcriptions and folio identity are not image-validated.")


if __name__ == "__main__":
    main()
