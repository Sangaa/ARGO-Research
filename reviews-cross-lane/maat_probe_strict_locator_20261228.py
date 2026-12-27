"""MAAT's own probe on ARGO's check (Research #966, head c9140191): five fresh shapes for the two locators,
none of them in ARGO's four files. Predictions frozen before the first run (PRED below).

  python3 -I -B reviews-cross-lane/maat_probe_strict_locator_20261228.py      (run from the Research root, #966 head)

The two locators are imported from ARGO's script unchanged (v2_line cuts SEMER's call_line out of SEMER's v2 blob).
Exit 0 only if every prediction held."""
import importlib.util, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("argo", ROOT / "reviews-cross-lane/argo_check_card_mutant_order_20261228.py")
argo = importlib.util.module_from_spec(spec); spec.loader.exec_module(argo)

SHAPES = [  # name, file, v2 name, full name, the right answer, PRED v2, PRED strict
    ("S1 redefined function (Python keeps the last)", "def step(now):\n    finite_clock(now)\ndef step(now):\n    work()\n    finite_clock(now)\n",
     "step", "step", 5, 2, "REFUSED: 2 functions"),
    ("S2 call inside a lambda, then the own call", "def step(now):\n    f = lambda: finite_clock(now)\n    finite_clock(now)\n    return f\n",
     "step", "step", 3, 3, 3),
    ("S3 call in a decorator, then the own call", "@memo(finite_clock(0))\ndef step(now):\n    finite_clock(now)\n",
     "step", "step", 3, 1, "REFUSED: 2 calls"),
    ("S4 call only in a default argument (no own call)", "def step(now, t=finite_clock(0)):\n    return t\n",
     "step", "step", None, 1, 1),
    ("S5 own call through an attribute", "class R:\n    def step(self, now):\n        clock.finite_clock(now)\n",
     "step", "R.step", 3, None, "REFUSED: 0 calls"),
]
bad = []
for name, code, f, q, right, pv2, pstrict in SHAPES:
    g2, gs = argo.v2_line(code, f), argo.strict_line(code, q)
    ok = (g2, gs) == (pv2, pstrict)
    if not ok: bad.append(name)
    verdict_s = "right" if gs == right else ("refused" if str(gs).startswith("REFUSED") else "WRONG PLACE")
    print("%s %s: right=%s v2=%s strict=%s -> strict is %s" % ("ok " if ok else "NOT", name, right, g2, gs, verdict_s))
print("RESULT=%s" % ("AS_PREDICTED" if not bad else "NOT_AS_PREDICTED: " + "; ".join(bad)))
sys.exit(1 if bad else 0)
