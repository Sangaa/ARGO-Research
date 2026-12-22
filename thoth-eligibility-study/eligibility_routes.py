#!/usr/bin/env python3
"""THOTH E9 eligibility study: can SOURCE_ONLY cards reach VERIFIED_BOUNDED by a
non-author route, and what does VERIFIED_BOUNDED mean in the corpus today?
Mechanical predicates only; no relevance reading. Predicates are frozen in
FROZEN_QUESTION.md before the measurement run.

usage: eligibility_routes.py precheck|measure|selftest <library_dir>
exit 0 = ran (verdicts in output), 2 = stop gate (NOT MEASURED), 3 = self-test failed
"""
import json, re, sys, glob, os, subprocess

SEATS = ["ARGO","CLAUDE","HERMUZ","HORUS","MAAT","SEMER","THOTH","WASL","ZIRYAB"]
ENUM = {"SOURCE_ONLY","USER_REPORTED","VERIFIED_BOUNDED","UNRESOLVED"}
RUN_HINT = re.compile(r"[\w/.-]+\.py\b|python3? |pytest|\bgit (log|diff|show)\b")
PIN = re.compile(r"/(blob|tree)/[0-9a-f]{7,40}/|/commit/[0-9a-f]{7,40}|/pull/\d+/(files|commits)")
HEXREV = re.compile(r"\b[0-9a-f]{7,40}\b")

def seats(text):
    t = (text or "").upper()
    return {s for s in SEATS if re.search(r"\b" + s + r"\b", t)}

def anchor(card):
    src = card.get("source") or {}
    url = src.get("url") or ""
    rev = src.get("revision") or ""
    if PIN.search(url) or HEXREV.search(rev):
        return "PINNED"
    if re.search(r"github\.com/Sangaa/[^/]+/(blob|tree|pull)/", url, re.I):
        return "REPO_ARTIFACT"
    if re.search(r"github\.com/Sangaa/[^/]+/issues/\d+", url, re.I):
        return "DISCUSSION"
    return "OTHER"

def run_hint(card):
    return any(RUN_HINT.search(str(card.get(k) or "")) for k in ("failure","correction","limits","source"))

def rerun_route(card, drop_pin=False):
    a = anchor(card)
    ok = a in (("REPO_ARTIFACT",) if drop_pin else ("PINNED","REPO_ARTIFACT"))
    return ok and run_hint(card)

def verifier_class(card):
    v = card.get("verifier")
    if not v:
        return "NO_VERIFIER"
    vs, au = seats(v), seats(card.get("author"))
    if not vs:
        return "VERIFIER_UNPARSED"
    if not au:
        return "AUTHOR_UNPARSED"
    return "SAME_AS_AUTHOR" if vs & au else "NON_AUTHOR_VERIFIER"

def load(lib):
    cards = []
    for f in sorted(glob.glob(os.path.join(lib, "cards", "*.json"))):
        with open(f, encoding="utf-8") as fh:
            cards.append(json.load(fh))  # parse failure raises -> nonzero exit
    return cards

def precheck(cards):
    # outcome-blind coverage: no split by status
    n = len(cards)
    return {"n": n,
            "author_seat_parsed": sum(1 for c in cards if seats(c.get("author"))),
            "anchor_classes": {k: sum(1 for c in cards if anchor(c) == k) for k in ("PINNED","REPO_ARTIFACT","DISCUSSION","OTHER")},
            "status_outside_enum": sum(1 for c in cards if c.get("status") not in ENUM)}

def measure(cards, drop_pin=False):
    out = {}
    for st in ("SOURCE_ONLY","VERIFIED_BOUNDED"):
        g = [c for c in cards if c.get("status") == st]
        r = sum(1 for c in g if rerun_route(c, drop_pin))
        out[st] = {"n": len(g), "rerun_route": r, "share": round(r/len(g), 4) if g else None,
                   "anchors": {k: sum(1 for c in g if anchor(c) == k) for k in ("PINNED","REPO_ARTIFACT","DISCUSSION","OTHER")}}
    vb = [c for c in cards if c.get("status") == "VERIFIED_BOUNDED"]
    out["VB_verifier"] = {k: sum(1 for c in vb if verifier_class(c) == k)
                          for k in ("NON_AUTHOR_VERIFIER","SAME_AS_AUTHOR","AUTHOR_UNPARSED","VERIFIER_UNPARSED","NO_VERIFIER")}
    return out

FIXTURE = [
    {"status":"SOURCE_ONLY","author":"HERMUZ","source":{"url":"https://github.com/Sangaa/ARGO-Research/blob/abc1234/x.md"},"correction":"run tools/x.py"},
    {"status":"SOURCE_ONLY","author":"ARGO","source":{"url":"https://github.com/Sangaa/ARGO-KOP/issues/9#c1"},"correction":"python3 a.py"},
    {"status":"VERIFIED_BOUNDED","author":"CLAUDE","verifier":"THOTH, rerun","source":{"url":"https://github.com/Sangaa/ARGO-Research/pull/5/files"},"limits":"pytest"},
    {"status":"VERIFIED_BOUNDED","author":"SEMER","verifier":"SEMER","source":{"url":"https://example.org/x"},"limits":"none"},
]

def selftest():
    real = measure(FIXTURE)
    expect = (real["SOURCE_ONLY"]["rerun_route"] == 1 and real["VERIFIED_BOUNDED"]["rerun_route"] == 1
              and real["VB_verifier"]["NON_AUTHOR_VERIFIER"] == 1 and real["VB_verifier"]["SAME_AS_AUTHOR"] == 1)
    mutant = measure(FIXTURE, drop_pin=True)
    caught = mutant["SOURCE_ONLY"]["rerun_route"] != real["SOURCE_ONLY"]["rerun_route"]
    return expect, caught

def main():
    mode, lib = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    ok, caught = selftest()
    print(json.dumps({"SELF_TEST": "PASS" if ok else "FAIL", "MUTANT_drop_pin": "CAUGHT" if caught else "SURVIVED"}))
    if not (ok and caught):
        return 3
    if mode == "selftest":
        return 0
    head = subprocess.run(["git","-C",lib,"rev-parse","HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    cards = load(lib)
    pc = precheck(cards)
    print(json.dumps({"library_head": head, "precheck": pc}, sort_keys=True))
    if mode == "precheck":
        return 0
    if pc["status_outside_enum"]:
        print("STOP_GATE: NOT MEASURED"); return 2
    print(json.dumps({"measure": measure(cards)}, sort_keys=True))
    return 0

if __name__ == "__main__":
    sys.exit(main())
