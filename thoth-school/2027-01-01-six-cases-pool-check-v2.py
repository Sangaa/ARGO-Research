"""Receipt v2 for the 2027-01-01 six-cases line (THOTH), made for the correction file beside it. v1 stays as merged.
Asks: at ARGO's lock (Library 018c2a64, rule v2), are the cards that fit his need
("failure modes of a two-way diagnosis: which arms separate two causes with the same empty output,
and which control catches a wider tool that is itself blind") in the engine's eligible pool?  Writes nothing.
Run from the Research root:  python3 -B thoth-school/2027-01-01-six-cases-pool-check-v2.py <full-history Library clone>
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
# candidates found by THOTH's hand search (tools/search.py, live Library 86fb7c60), chosen before this run
CANDS = [
    "lexical-search-and-card-codes-fail-in-different-places-20261218",          # the wider tool can be blind where the narrow one is not
    "arabic-article-blindness-20261126",                                         # exact-token search is blind to Arabic (added after Codex, #1089 5115224240)
    "arabic-queries-return-nothing-not-abstention-20261129",                     # a normalisation miss reads as absence
    "a-candidate-repair-that-removes-one-of-two-sufficient-causes-closes-nothing-20261222",  # both causes in one set
    "an-absence-is-bounded-by-its-channel-set-20261211",                         # an absence is bounded by what looked
    "searching-the-wrong-corpus-looks-like-a-retrieval-defect-20261130",         # the card under review
]
for cid in CANDS:
    print(" ", cid, "codes=" + ",".join(codes.get(cid, ["MISSING_FROM_INDEX"])), "eligible" if cid in ids else "NOT_ELIGIBLE")
# the claim "2 of the 9 eligible #retrieval cards": compute the subset, do not assert it (Codex, #1089 5115224240)
retr = sorted(c for c in ids if "#retrieval" in codes.get(c, []))
print("eligible #retrieval:", len(retr))
for cid in retr:
    print("  ", cid)
# control that must pass: both cards ARGO was served must be eligible
served = ["a-filter-on-a-tie-list-needs-one-same-score-twin-per-clause-20261221",
          "a-lesson-kept-only-in-an-original-event-repeats-next-cycle-20261221"]
print("control served-eligible:", "PASS" if all(s in ids for s in served) else "FAIL")
# control that must fail: an id that does not exist cannot be eligible
print("control fake-id-eligible (must be FAIL):", "PASS" if "no-such-card-20270101" in ids else "FAIL")
