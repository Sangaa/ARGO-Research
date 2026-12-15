"""Recheck the published R18 first-harmonic lower margin in exact decimals."""

from decimal import Decimal, localcontext


def main() -> None:
    # Outward-rounded endpoints reported in ARGO-Research #215 comment 7317945542.
    q_lower = Decimal("6.814256234417453e-05")
    tail_upper = Decimal("1.703866025267011e-09")
    alias_upper = Decimal("8.124146846658828e-22")
    target = Decimal("0.000068140")

    with localcontext() as ctx:
        ctx.prec = 50
        margin_lower = q_lower - tail_upper - alias_upper
        gap_lower = margin_lower - target

    print("margin_lower =", format(margin_lower, "f"))
    print("threshold_gap =", format(gap_lower, "f"))
    assert gap_lower > 0, "published lower endpoints do not clear the target"
    print("PASS: exact-decimal lower bound exceeds threshold")


if __name__ == "__main__":
    main()
