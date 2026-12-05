"""Compare Claude's Decimal enclosure with the HORUS N=16, L=12 run.

The inputs are the committed stdout logs.  A mismatch in the finite-grid
intervals or in the combined tail+alias error budget exits nonzero.
--omit-alias is a destructive control: omitting a required allowance must
make the comparison fail.
"""
from decimal import Decimal, getcontext
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
CLAUDE_LOG = ROOT.parents[1] / "reviews" / "claude_rev_r18_c1_enclosure_independent.log"
HORUS_LOG = ROOT / "alternate_grid_positive.log"


def interval(text, label):
    match = re.search(rf"^\s*{re.escape(label)}\s*=?\s*\[([^,\]]+),\s*([^\]]+)\]", text, re.M)
    if not match:
        raise ValueError(f"missing interval: {label}")
    return Decimal(match.group(1).strip()), Decimal(match.group(2).strip())


def main():
    args = sys.argv[1:]
    if args not in ([], ["--omit-alias"]):
        print("usage: compare_claude_tail_budget.py [--omit-alias]")
        return 2
    getcontext().prec = 90
    claude = CLAUDE_LOG.read_text()
    horus = HORUS_LOG.read_text()
    claude_q = interval(claude, "Q_real")
    horus_q = interval(horus, "finite_grid_q")
    tail = interval(horus, "tail_upper")
    alias = interval(horus, "alias_upper")
    horus_re = interval(horus, "Re_c1_lower")

    if claude_q[0] > horus_q[1] or horus_q[0] > claude_q[1]:
        print("FALSIFIER_FIRED: finite-grid intervals are disjoint")
        return 1

    # Difference between Claude's finite-grid enclosure and HORUS's reported
    # lower-bound interval. The expected allowance includes both omitted terms.
    difference = (claude_q[0] - horus_re[1], claude_q[1] - horus_re[0])
    allowance = (tail[0] + (Decimal(0) if args else alias[0]), tail[1] + (Decimal(0) if args else alias[1]))
    if difference[0] > allowance[1] or allowance[0] > difference[1]:
        print("FALSIFIER_FIRED: difference misses the stated error budget")
        print("difference:", *difference)
        print("combined_allowance:", *allowance)
        return 1

    print("CLAUDE Q_real:", *claude_q)
    print("HORUS finite_grid_q:", *horus_q)
    print("difference interval:", *difference)
    print("tail + alias allowance interval:", *allowance)
    print("RESULT=PASS; intervals overlap and the difference is covered")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
