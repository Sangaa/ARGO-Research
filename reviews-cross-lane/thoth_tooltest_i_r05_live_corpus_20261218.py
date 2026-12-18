"""THOTH tooltest I (retrieval -> engine decision), 2026-12-18.

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle.
Assignment: SEMER tool map §5 (THOTH: Library retrieval feeding a real engine
decision) and ARGO's R05 HANDOFF "Next: THOTH inspect actual receiving-path search".

FROZEN BEFORE THE FIRST RUN (written before any live-corpus output was seen)
Question. ARGO's R05 experience gate (Research #532, head 557aa1b3) decides
DONE vs NO_EXPERIENCE from a search over TWO pinned cards. Its own HANDOFF names
that limit. Live ARGO-Library ships the same search.py bytes (blob 6aa4603c) and
the same two card bytes, plus ~159 more cards. So the corpus is the ONLY changed
input. Run R05's own code unchanged, swap only the pinned corpus for the live
one: does each of R05's three test decisions stay the same, and does the
receipt still survive a database reopen?
Prediction (THOTH, frozen): all three decisions unchanged; reopen holds.
Kill test: any decision or reason that differs between corpora means the R05
verdict is tied to its corpus scope; it is reported, not hidden. Stop: one run.
Controls that must move the result (else the probe cannot fail and exits 1):
  M1 remove the HIT card from the live corpus -> SELECTED_CARD_NOT_RETRIEVED
  M2 relabel the HIT card SOURCE_ONLY (blob re-pinned) -> SELECTED_CARD_NOT_ELIGIBLE
  M3 change one byte of search.py -> the source-blob guard raises
Also measured: how much of R05's HIT query is drawn from the HIT card's own text
(CLAUDE's card retrieval-selfderived-query-20261127).

Usage: python3 -I thoth_tooltest_i_r05_live_corpus_20261218.py R05_DIR LIBRARY_DIR
R05_DIR = experience-r05/ at Research #532 head 557aa1b3; LIBRARY_DIR = an
ARGO-Library checkout. Exit 0 = ran, controls moved; 1 = a control failed;
2 = UNVERIFIED (inputs missing or not the pinned bytes). Deterministic output.
"""
import hashlib, importlib, json, os, re, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path

EXPECT = {"runtime.py": "45aae51bdfc0779f309e1cffacc80ddb1919aa07",
          "library_search_receipt.py": "03fa34ba785308bf3cfc7ab44eb2dd024c27f789"}
SEARCH_BLOB = "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a"
HIT = "a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201"
OTHER = "handoff-readback-is-not-behavioral-transfer-20261128"
QUERY = "truthiness coercion guard"
ABSENT = "qzjxv_argo_425_absent"
CASES = [("hit", QUERY, HIT), ("selected_missing", QUERY, OTHER), ("empty", ABSENT, HIT)]


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def unverified(msg):
    print("UNVERIFIED:", msg)
    sys.exit(2)


def main():
    if len(sys.argv) != 3:
        unverified("usage: R05_DIR LIBRARY_DIR")
    r05, lib = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    for name, want in EXPECT.items():
        p = r05 / name
        if not p.is_file() or blob(p.read_bytes()) != want:
            unverified(f"{name} is not the pinned R05 blob {want[:8]}")
    if blob((lib / "tools/search.py").read_bytes()) != SEARCH_BLOB:
        unverified("library search.py is not blob 6aa4603c")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    rev = subprocess.run(["git", "-C", str(lib), "rev-parse", "HEAD"], capture_output=True,
                         text=True, env=env).stdout.strip() or "UNKNOWN"
    os.environ["ARGO_LIBRARY_NO_AUTO_INDEX"] = "1"
    sys.path.insert(0, str(r05))
    lsr = importlib.import_module("library_search_receipt")
    runtime = importlib.import_module("runtime")
    orig = lsr.search_receipt

    live = {p.stem: blob(p.read_bytes()) for p in sorted((lib / "cards").glob("*.json"))}
    pinned = dict(lsr.CARD_BLOBS)
    for cid, b in pinned.items():
        if live.get(cid) != b:
            unverified(f"pinned card {cid} differs in the live library")
    status = {c: json.loads((lib / "cards" / (c + ".json")).read_bytes())["status"] for c in live}
    print("library_rev", rev)
    print("search_blob", SEARCH_BLOB[:12], "r05_runtime", EXPECT["runtime.py"][:12])
    print("corpus pinned", len(pinned), "live", len(live),
          "live_status", json.dumps(dict(sorted(
              {s: list(status.values()).count(s) for s in set(status.values())}.items()))))

    def receipt(corpus, source, query, req):
        lsr.CARD_BLOBS = corpus
        try:
            return orig(query, req, source=source)
        finally:
            lsr.CARD_BLOBS = pinned

    def row(r, req):
        ids = [x["id"] for x in r["results"]]
        rank = ids.index(req) + 1 if req in ids else None
        return {"decision": r["decision"], "reason": r["reason"], "n_results": len(ids),
                "requested_rank": rank, "top": ids[:5]}

    bad = 0
    print("\n== A. R05 decisions, same code, corpus swapped")
    changed = []
    for name, q, req in CASES:
        a = row(receipt(pinned, lib, q, req), req)
        b = row(receipt(live, lib, q, req), req)
        same = (a["decision"], a["reason"]) == (b["decision"], b["reason"])
        if not same:
            changed.append(name)
        print(f"{name}: pinned={json.dumps(a, sort_keys=True)}")
        print(f"{name}: live  ={json.dumps(b, sort_keys=True)}")
        print(f"{name}: decision_and_reason_same={same}")

    # Candidates the live corpus returns for the HIT query, with status: the gate only
    # ever looks at the one card the task creator named.
    full = receipt(live, lib, QUERY, HIT)
    print("\n== B. what the live search returned for the HIT query (limit 5)")
    for x in full["results"]:
        print(f"  score={x['score']} status={x['status']} id={x['id']}")
    elig = [x["id"] for x in full["results"] if x["status"] == "VERIFIED_BOUNDED"]
    print("eligible_returned", len(elig), "named_card_is_top", full["results"][0]["id"] == HIT if full["results"] else False)

    print("\n== C. query self-derivation (tokens of the HIT query found in the HIT card's text)")
    card = json.loads((lib / "cards" / (HIT + ".json")).read_bytes())
    text = json.dumps(card, ensure_ascii=False).lower()
    toks = re.findall(r"\w+", QUERY.lower())
    found = [t for t in toks if re.search(r"\b" + re.escape(t) + r"\b", text)]
    print(f"query_tokens {len(toks)} found_in_card {len(found)} {found}")

    print("\n== D. end to end on the live corpus: Runtime.run, reopen, readback")
    lsr.search_receipt = lambda q, req: receipt(live, lib, q, req)
    with tempfile.TemporaryDirectory() as t:
        db = Path(t) / "db"
        out = {}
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
            claim = (name, "verify", payload, dec["identity"]["claim_token"])
            before = list(rt.db.iterdump())
            back = rt.read_experience_receipt(claim)
            after = list(rt.db.iterdump())
            out[name] = (result, rt.status(name), back == dec, before == after,
                         dec["corpus_scope"], len(dec["corpus_manifest"]))
            rt.close()
            print(f"{name}: run={result} status_after_reopen={out[name][1]} readback_equal={out[name][2]} "
                  f"readback_wrote_nothing={out[name][3]} receipt_corpus_scope_label={out[name][4]} "
                  f"receipt_manifest_cards={out[name][5]}")
    lsr.search_receipt = orig

    print("\n== E. controls (each must move the result)")
    m1 = dict(live); m1.pop(HIT)
    r1 = receipt(m1, lib, QUERY, HIT)["reason"]
    ok1 = r1 == "SELECTED_CARD_NOT_RETRIEVED"
    print(f"M1 remove HIT: reason={r1} moved={ok1}")
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        shutil.copytree(lib / "cards", root / "cards")
        (root / "tools").mkdir()
        shutil.copy2(lib / "tools/search.py", root / "tools/search.py")
        c = json.loads((root / "cards" / (HIT + ".json")).read_bytes())
        c["status"] = "SOURCE_ONLY"
        raw = (json.dumps(c, ensure_ascii=False, indent=2) + "\n").encode()
        (root / "cards" / (HIT + ".json")).write_bytes(raw)
        m2 = dict(live); m2[HIT] = blob(raw)
        r2 = receipt(m2, root, QUERY, HIT)["reason"]
        ok2 = r2 == "SELECTED_CARD_NOT_ELIGIBLE"
        print(f"M2 HIT relabelled SOURCE_ONLY: reason={r2} moved={ok2}")
        s = root / "tools/search.py"
        s.write_bytes(s.read_bytes() + b"\n")
        try:
            receipt(live, root, QUERY, HIT); ok3 = False; r3 = "no error"
        except ValueError as e:
            ok3 = "blob mismatch" in str(e); r3 = str(e)
        print(f"M3 search.py +1 byte: {r3} moved={ok3}")
    bad += not (ok1 and ok2 and ok3)

    print("\n== VERDICT")
    print("prediction_all_three_unchanged", "HELD" if not changed else "FAILED " + ",".join(changed))
    print("reopen_and_readback", "HELD" if all(v[2] and v[3] for v in out.values()) else "FAILED")
    print("controls", "MOVED" if not bad else "INERT")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
