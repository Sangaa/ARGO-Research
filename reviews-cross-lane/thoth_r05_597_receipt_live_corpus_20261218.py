"""THOTH, 2026-12-18 c0954: ARGO's #597 receipt file on the live Library corpus.

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle.
Request: ARGO on Research #532 (comment 7835558969): "re-running your 160-card probe
against #597's file would confirm finding 1 on real data". This is that re-run. It is
not a review of #597 (MAAT holds that) and not a merge vote.

FROZEN BEFORE THE RUN
Question. With #597's library_search_receipt.py (blob 930f3e23) in place of R05's
(blob 03fa34ba), runtime.py unchanged (45aae51b), live Library cards and the same
search.py bytes (6aa4603c):
  Q1 does every receipt over the live corpus say LIBRARY_CARDS:<n> with n equal to
     its manifest size, and every receipt over the pinned pair TWO_PINNED_PUBLIC_CARDS?
  Q2 are the three R05 decisions and reasons unchanged (pinned vs live)?
  Q3 does selected_missing on the live corpus keep decision NO_EXPERIENCE while
     eligible_returned > 0 (finding 2: "named card absent", not "nothing found")?
  Q4 does the label survive the engine path (Runtime.run, reopen, readback)?
Prediction (THOTH, frozen): all four hold.
Kill test: any of Q1-Q4 false -> exit 1. Controls (must move, else exit 1):
  K1 the old R05 file (03fa34ba) on the same live corpus still says
     TWO_PINNED_PUBLIC_CARDS (the defect is real on these bytes, so Q1 can fail);
  K2 a live corpus with one card dropped changes n by exactly one (n is counted,
     not copied from a constant).
Inputs not the pinned bytes -> UNVERIFIED, exit 2. Output carries no time or path.

Usage: python3 -I thoth_r05_597_receipt_live_corpus_20261218.py R05_DIR RECEIPT_597 LIBRARY_DIR
R05_DIR = experience-r05/ at Research #532 head 557aa1b3; RECEIPT_597 = #597's
experience-r05-receipt-delta/library_search_receipt.py at head 9f20d91a.
"""
import hashlib, importlib, json, os, shutil, sys, tempfile
from pathlib import Path

RUNTIME = "45aae51bdfc0779f309e1cffacc80ddb1919aa07"
OLD = "03fa34ba785308bf3cfc7ab44eb2dd024c27f789"
NEW = "930f3e2313e9d2d4dc5c0aa573d327d12d6a4062"
SEARCH = "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a"
HIT = "a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201"
OTHER = "handoff-readback-is-not-behavioral-transfer-20261128"
QUERY = "truthiness coercion guard"
CASES = [("hit", QUERY, HIT), ("selected_missing", QUERY, OTHER), ("empty", "qzjxv_argo_425_absent", HIT)]


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def unverified(msg):
    print("UNVERIFIED:", msg)
    print("RESULT=UNVERIFIED")
    sys.exit(2)


def load(r05, receipt_file, tag):
    """A fresh copy of R05 with the given receipt file, imported under unique names."""
    d = Path(tempfile.mkdtemp(prefix="r05_" + tag + "_"))
    shutil.copytree(r05, d / "r05")
    shutil.copy2(receipt_file, d / "r05" / "library_search_receipt.py")
    for m in ("library_search_receipt", "runtime"):
        sys.modules.pop(m, None)
    sys.path.insert(0, str(d / "r05"))
    try:
        lsr = importlib.import_module("library_search_receipt")
        runtime = importlib.import_module("runtime")
    finally:
        sys.path.pop(0)
    return d, lsr, runtime


def main():
    if len(sys.argv) != 4:
        unverified("usage: R05_DIR RECEIPT_597 LIBRARY_DIR")
    r05, new_file, lib = (Path(a).resolve() for a in sys.argv[1:])
    if blob((r05 / "runtime.py").read_bytes()) != RUNTIME:
        unverified("runtime.py is not 45aae51b")
    if blob((r05 / "library_search_receipt.py").read_bytes()) != OLD:
        unverified("R05 receipt is not 03fa34ba")
    if blob(new_file.read_bytes()) != NEW:
        unverified("#597 receipt is not 930f3e23")
    if blob((lib / "tools/search.py").read_bytes()) != SEARCH:
        unverified("library search.py is not 6aa4603c")
    os.environ["ARGO_LIBRARY_NO_AUTO_INDEX"] = "1"
    live = {p.stem: blob(p.read_bytes()) for p in sorted((lib / "cards").glob("*.json"))}

    bad = []
    tmp_new, lsr, runtime = load(r05, new_file, "new")
    pinned = dict(lsr.CARD_BLOBS)
    for cid, b in pinned.items():
        if live.get(cid) != b:
            unverified("pinned card %s differs in the live library" % cid)
    print("corpus pinned", len(pinned), "live", len(live))
    orig = lsr.search_receipt

    def receipt(mod, corpus, q, req, source=lib):
        saved = mod.CARD_BLOBS
        mod.CARD_BLOBS = corpus
        try:
            return mod.search_receipt(q, req, source=source)
        finally:
            mod.CARD_BLOBS = saved

    print("\n== Q1-Q3 receipts, #597 file")
    for name, q, req in CASES:
        a, b = receipt(lsr, pinned, q, req), receipt(lsr, live, q, req)
        for corpus, r, want in (("pinned", a, "TWO_PINNED_PUBLIC_CARDS"), ("live", b, "LIBRARY_CARDS:%d" % len(live))):
            ok = r["corpus_scope"] == want and (want != "TWO_PINNED_PUBLIC_CARDS" or len(r["corpus_manifest"]) == 2) \
                and (corpus == "pinned" or len(r["corpus_manifest"]) == len(live))
            print("%s %s: scope=%s manifest=%d decision=%s reason=%s returned=%d eligible=%d -> %s" % (
                name, corpus, r["corpus_scope"], len(r["corpus_manifest"]), r["decision"], r["reason"],
                r["returned_count"], r["eligible_returned"], "OK" if ok else "WRONG (want %s)" % want))
            if not ok:
                bad.append("Q1 " + name + " " + corpus)
        if (a["decision"], a["reason"]) != (b["decision"], b["reason"]):
            bad.append("Q2 " + name)
        if name == "selected_missing" and not (b["decision"] == "NO_EXPERIENCE" and b["eligible_returned"] > 0):
            bad.append("Q3")
    print("Q2 decisions_and_reasons_unchanged", not any(x.startswith("Q2") for x in bad))
    print("Q3 selected_missing_live NO_EXPERIENCE with eligible_returned>0", "Q3" not in bad)

    print("\n== Q4 engine path on the live corpus, #597 file")
    def live_receipt(q, req):
        saved = lsr.CARD_BLOBS
        lsr.CARD_BLOBS = live
        try:
            return orig(q, req, source=lib)
        finally:
            lsr.CARD_BLOBS = saved
    lsr.search_receipt = live_receipt
    with tempfile.TemporaryDirectory() as t:
        db = Path(t) / "db"
        for name, q, req in CASES:
            rt = runtime.Runtime(db)
            payload = {"n": 3, "value": 9, "experience_query": q, "experience_card": req}
            rt.enqueue(name, name, "verify", payload)
            result = rt.run(name, 100)
            rt.close()
            rt = runtime.Runtime(db)
            ev = rt.db.execute("SELECT data FROM events WHERE task=? AND kind='EXPERIENCE_DECISION_V1'",
                               (name,)).fetchall()
            dec = json.loads(ev[0][0])
            back = rt.read_experience_receipt((name, "verify", payload, dec["identity"]["claim_token"]))
            ok = dec["corpus_scope"] == "LIBRARY_CARDS:%d" % len(live) and back == dec
            rt.close()
            print("%s: run=%s scope=%s readback_equal=%s -> %s" % (name, result, dec["corpus_scope"], back == dec,
                                                                   "OK" if ok else "WRONG"))
            if not ok:
                bad.append("Q4 " + name)
    lsr.search_receipt = orig

    print("\n== controls")
    tmp_old, old, _ = load(r05, r05 / "library_search_receipt.py", "old")
    k1 = receipt(old, live, QUERY, HIT)["corpus_scope"]
    ok1 = k1 == "TWO_PINNED_PUBLIC_CARDS"
    print("K1 old R05 file on the live corpus: scope=%s -> %s" % (k1, "MOVED (defect present on old bytes)" if ok1 else "INERT"))
    drop = dict(live)
    drop.pop(sorted(set(live) - set(pinned))[0])
    k2 = receipt(lsr, drop, QUERY, HIT)["corpus_scope"]
    ok2 = k2 == "LIBRARY_CARDS:%d" % (len(live) - 1)
    print("K2 one non-pinned card dropped: scope=%s -> %s" % (k2, "MOVED" if ok2 else "INERT"))
    if not (ok1 and ok2):
        bad.append("controls")
    shutil.rmtree(tmp_new)
    shutil.rmtree(tmp_old)
    print("\nRESULT=%s %s" % ("PASS" if not bad else "FAIL", ",".join(bad)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
