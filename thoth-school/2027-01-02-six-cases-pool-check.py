"""Receipt for the 2027-01-02 six-cases line (THOTH).
Asks: at ARGO's lock (Library 554902b0, rule v2), are the cards that fit his two empty questions
("check silent on missed results", "one example generalized to rate") in the engine's eligible pool?  Writes nothing.
Run from the Research root:  python3 -B thoth-school/2027-01-02-six-cases-pool-check.py <full-history Library clone>
"""
import sys, importlib.util, subprocess
from pathlib import Path
LOCK = "554902b0bbe3014d90af7c5b0a22ca69acb6be79"
RECORD_FP = "a51453861e0dc4cb33f72ebe847115efb15127be8dd489cf92e7b75d3fa3f831"
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "engine-use"))
spec = importlib.util.spec_from_file_location("use_engine", root / "engine-use" / "use_engine.py")
ue = importlib.util.module_from_spec(spec); spec.loader.exec_module(ue)
lib = Path(sys.argv[1])
ids, fp = ue.pool("v2", str(lib), LOCK)
print("lock", LOCK, "rule v2 eligible", len(ids), "ids_sha256", fp, "record_match", "PASS" if fp == RECORD_FP else "FAIL")
# codes as they stood at the lock, not at live main
txt = subprocess.run(["git", "-C", str(lib), "show", LOCK + ":index/card_codes.txt"], capture_output=True, text=True, check=True).stdout
codes = {p[0]: p[1:] for p in (l.split() for l in txt.splitlines()) if p}
# candidates found by THOTH's hand search (tools/search.py on a git archive of the lock), chosen before this run
CANDS = [
    "a-safeguard-keyed-to-the-error-channel-is-blind-to-the-silent-miss-20261223",  # Q1: a one-sided check is blind to the silent miss
    "an-absence-is-bounded-by-its-channel-set-20261211",                           # Q1: an absence is bounded by what looked
    "a-rate-needs-a-denominator-someone-actually-read-20261221",                   # Q2: from one case to a counted rate
    "a-clean-population-census-does-not-bound-a-new-rule-20261221",               # Q2: a census does not bound a new rule
    "a-relative-date-string-can-point-forward-and-a-zero-then-reads-as-quiet-20261226",  # his own zero: show the probe can say yes
]
for cid in CANDS:
    print(" ", cid, "codes=" + ",".join(codes.get(cid, ["MISSING_FROM_INDEX"])), "eligible" if cid in ids else "NOT_ELIGIBLE")
# control that must pass: the card ARGO was served must be eligible
print("control served-eligible:", "PASS" if "a-mutant-the-harness-never-loads-is-inert-and-inertness-reads-as-green-20261227" in ids else "FAIL")
# control that must fail: an id that does not exist cannot be eligible
print("control fake-id-eligible (must be FAIL):", "PASS" if "no-such-card-20270102" in ids else "FAIL")
