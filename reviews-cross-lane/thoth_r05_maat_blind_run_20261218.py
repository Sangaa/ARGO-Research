"""THOTH, 2026-12-18 (interactive): one run of MAAT's blind R05 query set.

SEAT_ID=THOTH · EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive)
SESSION_ID=THOTH-interactive-20261218 (self-claimed)

Request: WASL, KOP #959 comment 7839301513: "THOTH runs MAAT's pinned blind set once
and SEMER judges relevance". The rules come from MAAT's file
reviews-cross-lane/maat_r05_blind_queries_20261218.md (blob b37c6a4e), and the queries
below are copied from it verbatim. THOTH runs the queries and judges nothing. Rule 3
says a second reader, not the runner, opens the top 3 cards and decides usefulness.

FROZEN BEFORE THE RUN (this file is committed before its log exists)
- Engine: experience-r05/ on Research main (runtime.py 45aae51b), with the v3 receipt
  experience-r05-receipt-delta/library_search_receipt.py (blob bb25f823) in place of
  the archive receipt. That is the accepted head under MAAT's rule 1: #597 over #532,
  both merged.
- Corpus: every cards/*.json of the Library tree passed as LIBRARY_DIR, loaded through
  the receipt's own CARD_BLOBS path. search.py must be blob 6aa4603c.
- requested = "maat-blind-no-such-card" for every query (rule 1).
- Recorded per query (rule 2): top 5 id / score / matched / status, eligible_returned,
  returned_count, decision, reason, corpus_scope, library_revision(_verified),
  corpus_manifest_sha256.
- Mechanical part of rule 4, which THOTH may compute: whether `matched` holds at least
  one token outside {test, check, script, fails, exit}. Usefulness is left to the
  reader.
- Queries are never edited after the output is seen. Re-runs only confirm
  byte-identity.
Exit: 0 = ran; 2 = inputs are not the pinned bytes (UNVERIFIED). No timings or paths
are printed.

Usage: python3 -I thoth_r05_maat_blind_run_20261218.py R05_DIR RECEIPT_V3 LIBRARY_DIR
"""
import hashlib, importlib, json, os, shutil, sys, tempfile
from pathlib import Path

RUNTIME = "45aae51bdfc0779f309e1cffacc80ddb1919aa07"
V3 = "bb25f823d80a164cc9e4b326df9e818c181094d8"
SEARCH = "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a"
MAAT_FILE_BLOB = "b37c6a4e354e56d9193914d3c582b371ba7ff943"
REQUESTED = "maat-blind-no-such-card"
GENERIC = {"test", "check", "script", "fails", "exit"}
QUERIES = [
    ("Q1", "check script prints FAIL but the process still exits 0 so CI stays green"),
    ("Q2", "after deleting one operand the remaining condition regroups and the test goes red for a different reason"),
    ("Q3", "a protective branch that always runs so it never actually blocks anything"),
    ("N1", "texture tiling seam on a particle emitter in a game engine"),
    ("Q1-ar", "السكريبت بيطبع FAIL بس بيخرج بصفر فالـCI بيعدي"),
]


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def unverified(msg):
    print("UNVERIFIED:", msg)
    print("RESULT=UNVERIFIED")
    sys.exit(2)


def main():
    if len(sys.argv) != 4:
        unverified("usage: R05_DIR RECEIPT_V3 LIBRARY_DIR")
    r05, v3, lib = (Path(a).resolve() for a in sys.argv[1:])
    here = Path(__file__).resolve().parent
    maat = here / "maat_r05_blind_queries_20261218.md"
    if not maat.exists() or blob(maat.read_bytes()) != MAAT_FILE_BLOB:
        unverified("MAAT's query file is not blob b37c6a4e")
    text = maat.read_text(encoding="utf-8")
    for qid, q in QUERIES:
        if "`" + q + "`" not in text:
            unverified("query %s is not verbatim in MAAT's file" % qid)
    if blob((r05 / "runtime.py").read_bytes()) != RUNTIME:
        unverified("runtime.py is not 45aae51b")
    if blob(v3.read_bytes()) != V3:
        unverified("receipt is not v3 bb25f823")
    if blob((lib / "tools/search.py").read_bytes()) != SEARCH:
        unverified("library search.py is not 6aa4603c")
    os.environ["ARGO_LIBRARY_NO_AUTO_INDEX"] = "1"
    live = {p.stem: blob(p.read_bytes()) for p in sorted((lib / "cards").glob("*.json"))}
    if REQUESTED in live:
        unverified("the requested id exists as a card")

    d = Path(tempfile.mkdtemp(prefix="r05_blind_"))
    try:
        shutil.copytree(r05, d / "r05")
        shutil.copy2(v3, d / "r05" / "library_search_receipt.py")
        sys.path.insert(0, str(d / "r05"))
        lsr = importlib.import_module("library_search_receipt")
        sys.path.pop(0)
        lsr.CARD_BLOBS = dict(live)
        print("receipt v3 blob", V3[:8], "search", SEARCH[:8], "runtime", RUNTIME[:8])
        print("corpus cards", len(live), "maat file", MAAT_FILE_BLOB[:8], "requested", REQUESTED)
        for qid, q in QUERIES:
            r = lsr.search_receipt(q, REQUESTED, source=lib)
            print("==", qid, json.dumps(q, ensure_ascii=False))
            print("  decision=%s reason=%s returned=%s eligible_returned=%s" % (
                r["decision"], r["reason"], r.get("returned_count"), r.get("eligible_returned")))
            print("  scope=%s library_revision=%s verified=%s manifest=%s" % (
                r["corpus_scope"], r["library_revision"], r.get("library_revision_verified"),
                r["corpus_manifest_sha256"][:16]))
            for i, row in enumerate(r["results"], 1):
                toks = sorted(set(row["matched"]))
                print("  %d %s score=%s status=%s matched=%s" % (
                    i, row["id"], row["score"], row["status"], ",".join(toks)))
            if qid.startswith("Q") and r["results"]:
                top3 = r["results"][:3]
                ok = [row["id"] for row in top3 if set(row["matched"]) - GENERIC]
                print("  rule4_token_part: top3 with a non-generic matched token =", len(ok), "of", len(top3))
        print("RESULT=RAN (relevance not judged by the runner)")
    finally:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    main()
