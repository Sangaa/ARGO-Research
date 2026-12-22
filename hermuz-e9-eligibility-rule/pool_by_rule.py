#!/usr/bin/env python3
"""HERMUZ: size of the E9 eligible pool under candidate rules (no task, no relevance).
Reuses THOTH's parser (thoth-eligibility-study/eligibility_routes.py, v2) unchanged.
Reads only the `verifier` and `author` fields for seats (ARGO's card: extractor/transfer name
seats for other reasons). usage: pool_by_rule.py <eligibility_routes.py> <library_dir>
Controls printed: an impossible evidence pattern (must be 0) and a mutant that drops the
author-difference test (must be larger than R2)."""
import sys, re, importlib.util, json, collections
spec=importlib.util.spec_from_file_location("er", sys.argv[1]); er=importlib.util.module_from_spec(spec); spec.loader.exec_module(er)
cards=er.load(sys.argv[2])
EVID=re.compile(r"#\d+|/pull/\d+|/commit/|\b[0-9a-f]{7,40}\b|https?://")
def vc_all(c):
    v=c.get("verifier")
    if not v: return "NO_VERIFIER"
    return er.verifier_class(c)
def vtext(c):
    v=c.get("verifier"); return json.dumps(v) if isinstance(v,(dict,list)) else str(v or "")
st=collections.Counter(c.get("status") for c in cards)
print("n",len(cards),dict(st))
for s in ("VERIFIED_BOUNDED","SOURCE_ONLY","UNRESOLVED","USER_REPORTED"):
    g=[c for c in cards if c.get("status")==s]
    print(s, dict(collections.Counter(vc_all(c) for c in g)))
na=[c for c in cards if vc_all(c)=="NON_AUTHOR_VERIFIER"]
print("R2 non-author verifier, any status:",len(na))
r1=[c for c in na if EVID.search(vtext(c))]
print("R1 + evidence pointer in verifier:",len(r1))
r1b=[c for c in r1 if er.rerun_route(c)]
print("R1 + rerun route:",len(r1b))
print("R1 ids:"); [print("  ",c["id"],c.get("status")) for c in r1]
# vocabulary negative control: a verifier pointer regex that cannot match
print("control impossible-evidence:", sum(1 for c in na if re.search(r"ZZQ_NEVER_\d{9}",vtext(c))))
# mutant: drop author-difference -> should grow
print("mutant (any parsed verifier seat):", sum(1 for c in cards if c.get("verifier") and er.seats(vtext(c))))
rr=[c for c in cards if er.rerun_route(c) and c.get("status") in ("SOURCE_ONLY","VERIFIED_BOUNDED") and vc_all(c)!="NON_AUTHOR_VERIFIER"]
print("rerun-route cards not yet non-author verified (verification-sweep pool):",len(rr))
