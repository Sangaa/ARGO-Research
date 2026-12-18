"""R08 containment check: R03/R04's interval matrix is the textbook column-C1 case.

The R04 packing dual has constraint matrix M^T: one row per gap k (k=2..n), one
column per interval (j,i), with ones in rows j+1..i (consecutive). The textbook
transformation (Engau & Hamacher 2006, citing Nemhauser & Wolsey 1988 and
Schrijver 2003) appends a zero row and subtracts from each row its predecessor.
If every column is consecutive, each transformed column has exactly one +1 and
one -1, so the result is a node-arc incidence matrix (a network). This probe
checks that, and that the arc for (j,i) joins the same nodes R04 uses (j and i),
on ALL interval sets' columns for n=2..9 vessels. A negative control with a
non-consecutive column must be reported as NOT a network column.

Run: python3 -I probe.py   (exit 0 iff every check holds; stdout is byte-stable)
"""
import sys


def column(n, j, i):
    # gaps k=2..n -> row index k-2 ; interval (j,i) covers gaps j+1..i
    return [1 if j < k <= i else 0 for k in range(2, n + 1)]


def difference(col):
    ext = list(col) + [0]
    return [ext[0]] + [ext[r] - ext[r - 1] for r in range(1, len(ext))]


def as_arc(dcol):
    plus = [r for r, v in enumerate(dcol) if v == 1]
    minus = [r for r, v in enumerate(dcol) if v == -1]
    other = [v for v in dcol if v not in (0, 1, -1)]
    if len(plus) == 1 and len(minus) == 1 and not other:
        return plus[0], minus[0]
    return None


def main():
    failures = 0
    checked = 0
    for n in range(2, 10):
        for j in range(1, n + 1):
            for i in range(j + 1, n + 1):
                arc = as_arc(difference(column(n, j, i)))
                checked += 1
                # transformed rows r=0..n-1 correspond to nodes 1..n (node = r+1)
                if arc is None or (arc[0] + 1, arc[1] + 1) != (j, i):
                    failures += 1
                    print("FAIL n=%d interval=(%d,%d) arc=%r" % (n, j, i, arc))
    print("interval columns checked: %d (n=2..9, every j<i)" % checked)
    print("network columns with arc (j,i): %d" % (checked - failures))
    # negative control: gaps {2,4} without 3 is not consecutive
    bad = [1, 0, 1, 0]
    ctrl = as_arc(difference(bad))
    print("control non-consecutive column -> %s" % ("NOT_NETWORK" if ctrl is None else "NETWORK"))
    if ctrl is not None:
        failures += 1
    print("RESULT", "PASS" if failures == 0 else "FAIL")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
