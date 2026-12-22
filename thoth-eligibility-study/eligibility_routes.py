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
# v3 (post-merge, after ARGO's non-author check on Research #130 7952622121): the older
# seat name TOTO is reported as a variant only; the frozen verdicts use SEATS above.
SEATS_WITH_TOTO = SEATS + ["TOTO"]
ENUM = {"SOURCE_ONLY","USER_REPORTED","VERIFIED_BOUNDED","UNRESOLVED"}
RUN_HINT = re.compile(r"[\w/.-]+\.py\b|python3? |pytest|\bgit (log|diff|show)\b")
PIN = re.compile(r"/(blob|tree)/[0-9a-f]{7,40}/|/commit/[0-9a-f]{7,40}|/pull/\d+/(files|commits)")
HEXREV = re.compile(r"\b[0-9a-f]{7,40}\b")

def seats(text, raw=False, toto=False):
    """Seats named as identities. v2 (after Codex review on #812): executor
    metadata and credits are not identities -- drop parentheticals, anything
    after 'credit', 'exec ...' phrases and 'Claude Opus/Code/...' product names."""
    t = text or ""
    if not raw:
        t = re.sub(r"\([^)]*\)", " ", t)
        t = re.split(r"(?i)\bcredit", t)[0]
        t = re.sub(r"(?i)\bexec(utor)?\b[^,;|]*", " ", t)
        t = re.sub(r"(?i)\bclaude\s+(opus|sonnet|haiku|code|fable)\b[^,;|]*", " ", t)
    t = t.upper()
    return {s for s in (SEATS_WITH_TOTO if toto else SEATS) if re.search(r"\b" + s + r"\b", t)}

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

def verifier_class(card, raw=False, toto=False):
    v = card.get("verifier")
    if not v:
        return "NO_VERIFIER"
    vs, au = seats(v, raw, toto), seats(card.get("author"), raw, toto)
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

def measure(cards, drop_pin=False, raw=False, toto=False):
    out = {}
    for st in ("SOURCE_ONLY","VERIFIED_BOUNDED"):
        g = [c for c in cards if c.get("status") == st]
        r = sum(1 for c in g if rerun_route(c, drop_pin))
        out[st] = {"n": len(g), "rerun_route": r, "share": round(r/len(g), 4) if g else None,
                   "anchors": {k: sum(1 for c in g if anchor(c) == k) for k in ("PINNED","REPO_ARTIFACT","DISCUSSION","OTHER")}}
    vb = [c for c in cards if c.get("status") == "VERIFIED_BOUNDED"]
    out["VB_verifier"] = {k: sum(1 for c in vb if verifier_class(c, raw, toto) == k)
                          for k in ("NON_AUTHOR_VERIFIER","SAME_AS_AUTHOR","AUTHOR_UNPARSED","VERIFIER_UNPARSED","NO_VERIFIER")}
    return out

FIXTURE = [
    {"status":"SOURCE_ONLY","author":"HERMUZ","source":{"url":"https://github.com/Sangaa/ARGO-Research/blob/abc1234/x.md"},"correction":"run tools/x.py"},
    {"status":"SOURCE_ONLY","author":"ARGO","source":{"url":"https://github.com/Sangaa/ARGO-KOP/issues/9#c1"},"correction":"python3 a.py"},
    {"status":"VERIFIED_BOUNDED","author":"CLAUDE","verifier":"THOTH, rerun","source":{"url":"https://github.com/Sangaa/ARGO-Research/pull/5/files"},"limits":"pytest"},
    {"status":"VERIFIED_BOUNDED","author":"SEMER","verifier":"SEMER","source":{"url":"https://example.org/x"},"limits":"none"},
    # v2 shapes (Codex on #812): executor name and credits must not count as the CLAUDE seat
    {"status":"VERIFIED_BOUNDED","author":"THOTH (exec Claude Opus, Claude Code cloud)","verifier":"CLAUDE, rerun","source":{"url":"https://example.org/y"},"limits":"none"},
    {"status":"VERIFIED_BOUNDED","author":"HORUS; credited Owner, SEMER and CLAUDE","verifier":"HERMUZ, EXECUTOR=Claude Opus","source":{"url":"https://example.org/z"},"limits":"none"},
    # v3 shapes (ARGO on Research #130): older seat name TOTO
    {"status":"VERIFIED_BOUNDED","author":"TOTO","verifier":"HORUS, bounded","source":{"url":"https://example.org/t1"},"limits":"none"},
    {"status":"VERIFIED_BOUNDED","author":"TOTO","verifier":"TOTO; no independent reviewer","source":{"url":"https://example.org/t2"},"limits":"none"},
]

def selftest():
    real = measure(FIXTURE)
    expect = (real["SOURCE_ONLY"]["rerun_route"] == 1 and real["VERIFIED_BOUNDED"]["rerun_route"] == 1
              and real["VB_verifier"]["NON_AUTHOR_VERIFIER"] == 3 and real["VB_verifier"]["SAME_AS_AUTHOR"] == 1
              and real["VB_verifier"]["AUTHOR_UNPARSED"] == 1 and real["VB_verifier"]["VERIFIER_UNPARSED"] == 1)
    tv = measure(FIXTURE, toto=True)["VB_verifier"]
    expect = expect and tv["NON_AUTHOR_VERIFIER"] == 4 and tv["SAME_AS_AUTHOR"] == 2 and tv["AUTHOR_UNPARSED"] == 0
    mutant = measure(FIXTURE, drop_pin=True)
    caught = mutant["SOURCE_ONLY"]["rerun_route"] != real["SOURCE_ONLY"]["rerun_route"]
    raw = measure(FIXTURE, raw=True)  # mutant: v1 raw seat parsing
    caught = caught and raw["VB_verifier"]["SAME_AS_AUTHOR"] != real["VB_verifier"]["SAME_AS_AUTHOR"]
    return expect, caught

def main():
    mode, lib = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    ok, caught = selftest()
    print(json.dumps({"SELF_TEST": "PASS" if ok else "FAIL", "MUTANTS_drop_pin_and_raw_seats": "CAUGHT" if caught else "SURVIVED"}))
    if not (ok and caught):
        return 3
    if mode == "selftest":
        return 0
    head = subprocess.run(["git","-C",lib,"rev-parse","HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    dirty = subprocess.run(["git","-C",lib,"status","--porcelain","--","cards"], capture_output=True, text=True, check=True).stdout.strip()
    if dirty:  # v2 (Codex on #812): measure the commit we name, not a modified tree
        print("STOP_GATE: cards/ differs from HEAD; NOT MEASURED"); return 2
    cards = load(lib)
    pc = precheck(cards)
    print(json.dumps({"library_head": head, "precheck": pc}, sort_keys=True))
    if mode == "precheck":
        return 0
    if pc["status_outside_enum"]:
        print("STOP_GATE: NOT MEASURED"); return 2
    print(json.dumps({"measure": measure(cards)}, sort_keys=True))
    print(json.dumps({"v1_raw_seat_parsing_VB_verifier": measure(cards, raw=True)["VB_verifier"]}, sort_keys=True))
    print(json.dumps({"v3_variant_with_TOTO_VB_verifier": measure(cards, toto=True)["VB_verifier"]}, sort_keys=True))
    return 0

if __name__ == "__main__":
    sys.exit(main())
