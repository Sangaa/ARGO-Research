"""MAAT probe on Research #968 head 2706fd3c: fresh shapes for the body-only strict locator.
Predictions frozen before the run (what the locator WILL say, and what is right):
F1 nested def default in body, one own call line 2 -> predict REFUSED: 0 calls (right: 2)
F2 lambda default in body, one own call line 2 -> predict REFUSED: 0 calls (right: 2)
F3 class body inside function, own call line 3 -> predict REFUSED: 0 calls (right: 3)
F4 nested def default (line 2) + body call (line 4): two own calls -> predict 4 (right: REFUSED: 2 calls)
F5 control: call in nested def BODY only (not own) + own call line 4 -> predict 4 (right: 4)
"""
import importlib.util, sys
spec = importlib.util.spec_from_file_location("chk", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
S = [("F1", "def step(now):\n    def inner(t=finite_clock(now)):\n        return t\n    return inner\n", "REFUSED: 0 calls", 2),
     ("F2", "def step(now):\n    f = lambda t=finite_clock(now): t\n    return f\n", "REFUSED: 0 calls", 2),
     ("F3", "def step(now):\n    class K:\n        x = finite_clock(now)\n    return K\n", "REFUSED: 0 calls", 3),
     ("F4", "def step(now):\n    def inner(t=finite_clock(now)):\n        return t\n    finite_clock(now)\n    return inner\n", 4, "REFUSED: 2 calls"),
     ("F5", "def step(now):\n    def inner(t):\n        finite_clock(t)\n    finite_clock(now)\n    return inner\n", 4, 4)]
miss = 0
for name, code, pred, right in S:
    got = m.strict_line(code, "step")
    print(name, "got=%r predicted=%r right=%r" % (got, pred, right), "PRED_OK" if got == pred else "PRED_WRONG", "CORRECT" if got == right else "WRONG")
    miss += got != pred
print("PREDICTIONS_HELD" if not miss else "PREDICTIONS_WRONG=%d" % miss)
