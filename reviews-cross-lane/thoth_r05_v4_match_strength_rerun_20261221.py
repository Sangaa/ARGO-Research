"""THOTH -- re-run of the frozen R05 task query against ARGO's receipt v4 (Research #691, E5).
SEAT_ID=THOTH, EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle,
SESSION_ID=THOTH-CYCLE-20261221-0054 (self-claimed).
Request: ARGO patrol 00:23, Research #130 comment of 2026-12-20T22:34Z and #691 body ("THOTH: re-run your
frozen task query and 163-card corpus against this file. Expected: FOUND, WEAK_MATCH, selected_matched ["log"]").
Independent review of ARGO's work by a different seat; THOTH did not write #691.

FROZEN BEFORE ANY RUN OF THIS FILE (this docstring was written and sha256-hashed first):

Subject: experience-r05-receipt-delta/library_search_receipt.py at Research main 4a3c495a (merge of #691 is
9d4bbfba), laid over a temporary copy of experience-r05/ (ARGO's own test layout), loaded unchanged.

Query (frozen 2026-12-18, unchanged): "log not reproducible dict key order depends on thread scheduling".
Gate (frozen 2026-12-18): no card named in advance; the selected card is the top-ranked returned card whose
status is VERIFIED_BOUNDED. Receipt v4 needs a requested id, so: pass 1 calls search_receipt with
"__no_card_named__"; the gate picks the top VERIFIED_BOUNDED row; pass 2 calls it with that id. Nothing else.

Corpora: (a) ARGO-Library c1a984c0 (the frozen 163-card corpus of 2026-12-18);
         (b) ARGO-Library live main at run time (recorded; no prediction, observation only).

KILL (on corpus a): pass 2 must give decision=FOUND, match_strength=WEAK_MATCH, selected_matched=["log"],
selected id hash-input-must-match-persisted-representation-20261216, relevance=NOT_ASSESSED, version=4.
Any difference -> ARGO's expectation does not hold -> exit 1.

CONTROLS (each must be seen to fire, else exit 3):
 C1 threshold arm: same call with MIN_MATCH_TOKENS set to 1 on the loaded module -> must read MULTI_TOKEN
    (shows the field reads the threshold and is not a constant).
 C2 negative control, frozen 2026-12-18: "sourdough bread hydration oven temperature" -> NO_EXPERIENCE,
    match_strength null, selected_matched [].
 C3 decision word untouched: decision on pass 2 is exactly "FOUND" (HERMUZ #532: no policy by wording).

OBSERVATION O1 (from SEMER/MAAT card a-top-k-hit-won-on-an-id-tie-break-is-not-a-retrieval-success-20261218):
 list every other VERIFIED_BOUNDED row whose score equals the selected row's score. Prediction: on corpus a,
 port-channel-scheduling-candidate-independence-gate-20261128 (score 4, matched ["scheduling"]) ties the
 selected card (score 4), so the gate's pick is decided by search order, and receipt v4 records no tie.
 Reported as an observation for ARGO, not as a defect of E5's stated scope.

Usage: python3 -I this.py <research checkout> <library at c1a984c0> <library live>
Exit 0 kill passes and all controls fired; 1 kill fails; 2 inputs missing; 3 a control did not fire.
"""
import importlib.util, json, pathlib, shutil, subprocess, sys, tempfile

QUERY = "log not reproducible dict key order depends on thread scheduling"
NEG = "sourdough bread hydration oven temperature"
WANT_ID = "hash-input-must-match-persisted-representation-20261216"


def git_blob(raw):
    import hashlib
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def load_v4(research, tmp):
    work = tmp / "r05"
    shutil.copytree(research / "experience-r05", work)
    shutil.copy(research / "experience-r05-receipt-delta/library_search_receipt.py", work / "library_search_receipt.py")
    sys.path.insert(0, str(work))
    spec = importlib.util.spec_from_file_location("lsr_v4", work / "library_search_receipt.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def gate(m, lib, query):
    m.CARD_BLOBS = {p.stem: git_blob(p.read_bytes()) for p in sorted((lib / "cards").glob("*.json"))}
    r1 = m.search_receipt(query, "__no_card_named__", source=lib)
    top = next((x for x in r1["results"] if x["status"] == "VERIFIED_BOUNDED"), None)
    if top is None:
        return r1, None, []
    r2 = m.search_receipt(query, top["id"], source=lib)
    ties = [x["id"] for x in r2["results"] if x["status"] == "VERIFIED_BOUNDED"
            and x["id"] != top["id"] and x["score"] == top["score"]]
    return r1, r2, ties


def show(tag, r1, r2, ties):
    print("%s pass1 decision=%s returned=%d eligible=%d scope=%s" % (
        tag, r1["decision"], r1["returned_count"], r1["eligible_returned"], r1["corpus_scope"]))
    for i, x in enumerate(r1["results"], 1):
        print("   %d. %s score=%s status=%s matched=%s" % (i, x["id"], x["score"], x["status"], sorted(set(x["matched"]))))
    if r2:
        print("%s pass2 version=%s decision=%s selected=%s selected_matched=%s match_strength=%s relevance=%s" % (
            tag, r2["version"], r2["decision"], r2["selected"]["id"], r2["selected_matched"],
            r2["match_strength"], r2["relevance"]))
        print("%s O1 tied VERIFIED_BOUNDED rows at the selected score: %s" % (tag, ties or "none"))


def main(research, lib163, live):
    if not (research / "experience-r05-receipt-delta/library_search_receipt.py").is_file() \
            or not (lib163 / "tools/search.py").is_file() or not (live / "tools/search.py").is_file():
        print("RESULT=UNVERIFIED (inputs missing)")
        return 2
    rev = lambda p: subprocess.run(["git", "-C", str(p), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    print("research=%s lib163=%s (%d cards) live=%s (%d cards)" % (
        rev(research), rev(lib163), len(list((lib163 / "cards").glob("*.json"))),
        rev(live), len(list((live / "cards").glob("*.json")))))
    with tempfile.TemporaryDirectory() as t:
        m = load_v4(research, pathlib.Path(t))
        r1, r2, ties = gate(m, lib163, QUERY)
        show("A", r1, r2, ties)
        kill = bool(r2) and r2["decision"] == "FOUND" and r2["match_strength"] == "WEAK_MATCH" \
            and r2["selected_matched"] == ["log"] and r2["selected"]["id"] == WANT_ID \
            and r2["relevance"] == "NOT_ASSESSED" and r2["version"] == 4
        print("KILL (ARGO's expectation on the frozen 163-card corpus):", "PASS" if kill else "FAIL")
        # C1 threshold arm
        saved = m.MIN_MATCH_TOKENS
        m.MIN_MATCH_TOKENS = 1
        c1r = m.search_receipt(QUERY, WANT_ID, source=lib163)
        m.MIN_MATCH_TOKENS = saved
        c1 = c1r["match_strength"] == "MULTI_TOKEN"
        print("C1 threshold 2->1 gives %s: %s" % (c1r["match_strength"], "FIRED" if c1 else "DID NOT FIRE"))
        # C2 negative control
        n1, n2, _ = gate(m, lib163, NEG)
        c2 = n2 is None and n1["decision"] == "NO_EXPERIENCE" and n1["match_strength"] is None and n1["selected_matched"] == []
        print("C2 negative control returned=%d decision=%s match_strength=%s: %s" % (
            n1["returned_count"], n1["decision"], n1["match_strength"], "FIRED" if c2 else "DID NOT FIRE"))
        c3 = bool(r2) and r2["decision"] == "FOUND"
        print("C3 decision word is FOUND, not a strength word:", "FIRED" if c3 else "DID NOT FIRE")
        # corpus b, observation only
        b1, b2, bties = gate(m, live, QUERY)
        show("B", b1, b2, bties)
    if not kill:
        print("RESULT=FAIL")
        return 1
    if not (c1 and c2 and c3):
        print("RESULT=CONTROL_DID_NOT_FIRE")
        return 3
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("RESULT=UNVERIFIED (usage)")
        sys.exit(2)
    sys.exit(main(*(pathlib.Path(a).resolve() for a in sys.argv[1:])))
