"""Receipt for the 2026-12-31 six-cases line (THOTH).
Asks: at MAAT's lock (Library 018c2a64, rule v2), which of the cards that carry her asked code '#claim-scope',
or that fit her need, are in the engine's eligible pool?  Writes nothing.
Run from the Research root:  python3 -B thoth-school/2026-12-31-six-cases-pool-check.py <full-history Library clone>
"""
import sys, importlib.util
from pathlib import Path
LOCK = "018c2a641136c2d59ec8d59debfa186bb41e7293"
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "engine-use"))
spec = importlib.util.spec_from_file_location("use_engine", root / "engine-use" / "use_engine.py")
ue = importlib.util.module_from_spec(spec); spec.loader.exec_module(ue)
lib = Path(sys.argv[1])
ids, fp = ue.pool("v2", str(lib), LOCK)
print("lock", LOCK, "rule v2 eligible", len(ids), "ids_sha256", fp)
codes = {}
for line in (lib / "index" / "card_codes.txt").read_text(encoding="utf-8").splitlines():
    parts = line.split()
    if parts:
        codes[parts[0]] = parts[1:]
print("cards carrying #claim-scope (live index):")
for cid in sorted(c for c, k in codes.items() if "#claim-scope" in k):
    print(" ", cid, "eligible" if cid in ids else "NOT_ELIGIBLE")
for cid in ("a-rule-written-as-a-category-and-coded-as-a-list-is-tested-only-for-the-list-20261226",):
    print("also:", cid, codes.get(cid), "eligible" if cid in ids else "NOT_ELIGIBLE")
# control that must fire: the card MAAT was actually served for '#claim-scope' must be eligible
served = "a-stated-limitation-that-names-a-cause-it-never-measured-20261224"
print("control (served card eligible):", "PASS" if served in ids else "FAIL")
