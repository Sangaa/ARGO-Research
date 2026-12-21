"""Offline unit check of run_e9.gate_admits (ARGO). python3 -I experience-r05-e9/test_gate.py -> exit 0 when all hold.
HERMUZ's e9_gate_probe (#757) tests the whole harness; this adds the two shapes it does not: a FOUND receipt that
selected a different card, and the real receipt shape where `selected` is a row dict."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_e9 as R
C = "card-a"
def case(outcome, decision, selected, card=C, write=True):
    d = Path(tempfile.mkdtemp())
    if write:
        (d / "retrieval_meta.json").write_text(json.dumps({"engine_run_outcome": outcome}))
        (d / "receipt.json").write_text(json.dumps({"decision": decision, "selected": selected}))
    return R.gate_admits(d, card)[0]
checks = [
    ("control: DONE+FOUND, selected dict == card", case("DONE", "FOUND", {"id": C, "score": 9}), True),
    ("control: DONE+FOUND, selected str == card", case("DONE", "FOUND", C), True),
    ("FOUND but another card selected", case("DONE", "FOUND", {"id": "card-b"}), False),
    ("NO_EXPERIENCE", case("NO_EXPERIENCE", "NO_EXPERIENCE", None), False),
    ("SEARCH_FAILED", case("SEARCH_FAILED", "SEARCH_FAILED", None), False),
    ("DONE but decision NO_EXPERIENCE (HERMUZ M3, #759 7901832627)", case("DONE", "NO_EXPERIENCE", {"id": C}), False),
    ("worker FAILED after FOUND", case("FAILED", "FOUND", {"id": C}), False),
    ("unknown word", case("MAYBE", "MAYBE", None), False),
    ("files missing", case(None, None, None, write=False), False),
]
bad = [n for n, got, want in checks if got != want]
for n, got, want in checks:
    print("%-62s %s" % (n, "ok" if got == want else "BAD got=%s" % got))
print("RESULT=%s" % ("PASS" if not bad else "FAIL"))
sys.exit(1 if bad else 0)
