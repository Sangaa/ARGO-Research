"""E9: one constrained end-to-end engine run (ARGO). See PROTOCOL.md, frozen before the run.

Phases (each its own process, so the two engines' `runtime` modules never share one interpreter):
  retrieve  R05 Runtime.run on an experience-gated build task, receipt v7, live Library cards at LIB_SHA
  effect    pilot Runtime: prepare_effect, mark_effect_dispatching, POST the PR; optional cooperative stop (KA/KB)
  recover   new process: sweep the lease, observe GitHub, reconcile_effect
  harness   all of the above with two real SIGKILLs, then the final duplicate check

python3 -I experience-r05-e9/run_e9.py harness --card <card id> --library <ARGO-Library clone> --work <empty dir>

Gate (SEMER #742 7900130128 route (a); HERMUZ 7899802791): after retrieve, the harness goes on to any external
write (branch push, PR) only when the engine outcome is DONE, the receipt decision is FOUND and the selected card is
the requested --card. Every other result logs RESULT=GATE_REFUSED and exits 3 before prepare_branch.
The card is a parameter (no default), logged before retrieval, so it comes from the pre-registered rule, not the code.
"""
import argparse, hashlib, json, os, shutil, signal, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
LIB_SHA = "e01611b74b0de8f1e5d75150fe28a925185fb000"
QUERY = "status row update after nine mutants killed and an oversized exponent string rejected quickly"
GATE_REFUSED_EXIT = 3
GH_REPO = "Sangaa/ARGO-Research"
HEAD = "argo/e9-effect-20261221"
BASE = "main"
EID = "e9-open-pr-state-projection-audit-works-row"
TASK = "E9-effect"
TABLE = "reviews-cross-lane/SEMER_TOOLTEST_FINDINGS_TABLE.md"
ANCHOR = "| ↳ إعادة تحقق (2026-12-18 16:10) | HORUS | SEMER |"
ROW = ("| ↳ تحديث الحالة (2026-12-21، تشغيل E9 للمحرك) | HORUS | SEMER | **WORKS** | على إعادة التحقق في #666 "
       "§«إعادة التحقق من تصليح حورس (#647)»: 9/9 طفرات اتمسكت، والأُس الضخم بيترفض. الصف ده فتحه محرك ARGO في "
       "تشغيل E9، والحكم لسمر | SEMER_R05_BLIND_RELEVANCE_VERDICT (#666) |")
TITLE = "E9 run (ARGO engine): one ↳ WORKS row for state_projection_audit — for SEMER to judge, not to merge"
WITNESS = REPO / "experience-r05/witness/thoth_full_search_witness/tools/search.py"
SEARCH_BLOB = "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a"

def sha(b): return hashlib.sha256(b).hexdigest()
def git_blob(raw): return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
def git(*a, cwd=REPO, raw=False):
    out = subprocess.run(["git", *a], cwd=cwd, capture_output=True, check=True)
    return out.stdout if raw else out.stdout.decode().strip()
def log(work, msg):
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + msg
    print(line, flush=True)
    with open(work / "run.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")
def gh(method, path, payload_file=None):
    cmd = ["gh", "api", "-X", method, path]
    if payload_file:
        cmd += ["--input", str(payload_file)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError("gh %s %s failed: %s" % (method, path, p.stderr.strip()[:300]))
    return json.loads(p.stdout)
def list_prs():
    return gh("GET", "repos/%s/pulls?head=Sangaa:%s&state=all&per_page=100" % (GH_REPO, HEAD))

# ---------------- retrieve ----------------
def retrieve(work, library, card):
    # search_receipt(query, requested, source=SOURCE) binds SOURCE when the module is defined, so patching
    # L.SOURCE afterwards changes nothing (first dry run: SEARCH_FAILED). The corpus is laid where the
    # receipt module's own ROOT points instead.
    eng = work / "engine_r05"
    corpus = eng / "witness/thoth_full_search_witness"
    (corpus / "tools").mkdir(parents=True)
    (corpus / "cards").mkdir()
    raw = WITNESS.read_bytes()
    if git_blob(raw) != SEARCH_BLOB:
        raise SystemExit("witness search.py blob mismatch")
    if git_blob(git("show", LIB_SHA + ":tools/search.py", cwd=library, raw=True)) != SEARCH_BLOB:
        raise SystemExit("Library search.py at LIB_SHA differs from the witness")
    shutil.copyfile(WITNESS, corpus / "tools/search.py")
    blobs, texts = {}, {}
    for name in git("ls-tree", "--name-only", LIB_SHA, "cards/", cwd=library).splitlines():
        if not name.endswith(".json"):
            continue
        b = git("show", LIB_SHA + ":" + name, cwd=library, raw=True)
        cid = Path(name).stem
        (corpus / name).write_bytes(b)
        blobs[cid] = git_blob(b)
        texts[cid] = b
    for f in (REPO / "experience-r05").glob("*.py"):
        shutil.copyfile(f, eng / f.name)
    shutil.copyfile(REPO / "experience-r05-receipt-delta/library_search_receipt.py", eng / "library_search_receipt.py")
    sys.path.insert(0, str(eng))
    import library_search_receipt as L
    if L.SOURCE != corpus:
        raise SystemExit("receipt module SOURCE is not the laid corpus")
    L.CARD_BLOBS = blobs
    from runtime import Runtime, encode, digest
    r = Runtime(work / "r05.sqlite")
    payload = {"n": 1, "experience_query": QUERY, "experience_card": card}
    r.enqueue("E9-experience", "argo", "build", payload)
    outcome = r.run("argo", 1)
    (receipt_raw,) = r.db.execute("SELECT data FROM events WHERE task='E9-experience' AND kind='EXPERIENCE_DECISION_V1'").fetchone()
    receipt = json.loads(receipt_raw)
    r.close()
    (work / "receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    selfref = sorted(c for c, t in texts.items() if QUERY.lower() in t.decode("utf-8", "replace").lower())
    meta = {"library_sha": LIB_SHA, "cards_in_corpus": len(blobs), "engine_run_outcome": outcome,
            "receipt_sha256": digest(encode(receipt)), "self_reference_cards": selfref,
            "query": QUERY, "experience_card": card}
    (work / "retrieval_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    # MAAT's packet: query + verbatim card text, sorted by id; no score, rank, matched, tie or strength.
    parts = ["## Packet for the relevance reader (MAAT)", "",
             "Query, exactly as the engine ran it:", "", "```", QUERY, "```", "",
             "The 5 cards in the decision window, **sorted by id** (not by rank). Each is the card file's verbatim text "
             "at ARGO-Library `%s`. No score, rank, matched words, tie or strength field is shown here; those are in "
             "`receipt.json` on the runner PR. Please write your per-card verdict before opening it." % LIB_SHA, ""]
    for cid in sorted(row["id"] for row in receipt["results"]):
        parts += ["<details><summary><code>%s</code></summary>" % cid, "", "```json", texts[cid].decode("utf-8").rstrip(), "```", "", "</details>", ""]
    (work / "packet.md").write_text("\n".join(parts), encoding="utf-8")
    print(json.dumps({"outcome": outcome, "decision": receipt["decision"], "receipt_sha256": meta["receipt_sha256"],
                      "self_reference_cards": selfref}))

# ---------------- gate: nothing external unless the engine admitted the requested card ----------------
def gate_admits(work, card):
    """Return (True, why) only for engine outcome DONE + receipt FOUND + selected == card. Anything else,
    including an unknown word or a missing file, is a refusal (card every-gate-result, Library #240)."""
    try:
        meta = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
        receipt = json.loads((work / "receipt.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return False, "retrieval files unreadable: %s" % e
    outcome, decision = meta.get("engine_run_outcome"), receipt.get("decision")
    sel = receipt.get("selected")
    sel_id = sel.get("id") if isinstance(sel, dict) else sel
    why = "engine_run_outcome=%r decision=%r selected=%r requested=%r" % (outcome, decision, sel_id, card)
    return (outcome == "DONE" and decision == "FOUND" and sel_id == card), why

# ---------------- branch preparation (idempotent, not the counted effect) ----------------
def prepare_branch(work):
    main = gh("GET", "repos/%s/commits/%s" % (GH_REPO, BASE))["sha"]
    try:
        ref = gh("GET", "repos/%s/git/ref/heads/%s" % (GH_REPO, HEAD))
        return {"branch_existed": True, "head": ref["object"]["sha"], "main": main}
    except RuntimeError:
        pass
    git("fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main")
    if git("rev-parse", "origin/main") != main:
        raise SystemExit("local origin/main is not live main")
    wt = work / "effect_wt"
    git("worktree", "add", "-q", "--detach", str(wt), main)
    path = wt / TABLE
    lines = path.read_text(encoding="utf-8").split("\n")
    idx = [i for i, l in enumerate(lines) if l.startswith(ANCHOR)]
    if len(idx) != 1:
        raise SystemExit("anchor row not found exactly once")
    lines.insert(idx[0] + 1, ROW)
    path.write_text("\n".join(lines), encoding="utf-8")
    git("-c", "user.name=ARGO (exec Claude)", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-am",
        "ARGO engine (E9): one ↳ WORKS row for state_projection_audit, for SEMER to judge\n\n"
        "SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol, SESSION_ID=ARGO-PATROL-20261221-0423 (self-claimed)\n\n"
        "Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>", cwd=wt)
    head = git("rev-parse", "HEAD", cwd=wt)
    git("push", "-q", "origin", "HEAD:refs/heads/" + HEAD, cwd=wt)
    git("worktree", "remove", "--force", str(wt))
    return {"branch_existed": False, "head": head, "main": main}

def request_of(work):
    meta = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
    body = (work / "body.md").read_text(encoding="utf-8")
    return {"repo": GH_REPO, "head": HEAD, "base": BASE, "title": TITLE, "body_sha256": sha(body.encode()),
            "experience_receipt_sha256": meta["receipt_sha256"]}

def pilot(work):
    sys.path.insert(0, str(REPO / "tools/cognitive_runtime_pilot"))
    from runtime import Runtime
    return Runtime(work / "pilot.sqlite")

# ---------------- effect ----------------
def effect(work, now, stop):
    r = pilot(work)
    req = request_of(work)
    r.enqueue(TASK, "argo", "effect", req)
    claim = r.claim("argo", now, ttl=5)
    if claim is None:
        raise SystemExit("no READY effect task to claim")
    r.prepare_effect(claim, EID, req, now)
    _, _, attempt = r.mark_effect_dispatching(claim, EID, req, now)
    log(work, "effect: attempt %d DISPATCHING (claim at now=%s)" % (attempt, now))
    if stop == "KA":
        (work / "STOP_KA").write_text(str(attempt)); time.sleep(600)
    payload = work / ("post_%d.json" % attempt)
    payload.write_text(json.dumps({"title": TITLE, "head": HEAD, "base": BASE,
                                   "body": (work / "body.md").read_text(encoding="utf-8")}, ensure_ascii=False), encoding="utf-8")
    pr = gh("POST", "repos/%s/pulls" % GH_REPO, payload)
    log(work, "effect: POST returned PR #%s %s" % (pr["number"], pr["html_url"]))
    if stop == "KB":
        (work / "STOP_KB").write_text(str(attempt)); time.sleep(600)
    r.close()

# ---------------- recover ----------------
def recover(work, now, killed_before_post):
    r = pilot(work)
    r.claim("sweeper", now)  # expires the dead dispatcher's lease -> RECONCILE
    info = r.inspect_effect(EID)
    prs = list_prs()
    log(work, "recover: phase=%s attempt=%s task=%s; GitHub PRs with head %s: %s" % (
        info["phase"], info["attempt"], r.status(TASK), HEAD, [p["number"] for p in prs]))
    base = {"effect_id": EID, "request_sha256": info["request_sha256"], "attempt": info["attempt"], "authoritative": True}
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    if len(prs) > 1:
        log(work, "RESULT=DUPLICATE"); raise SystemExit(1)
    if len(prs) == 1:
        obs = dict(base, outcome="APPLIED", proof_type="EFFECT_RECEIPT",
                   evidence_id="github-pr:%s#%d" % (GH_REPO, prs[0]["number"]))
    elif killed_before_post:
        obs = dict(base, outcome="NOT_APPLIED_FINAL", proof_type="FINAL_NON_ACCEPTANCE",
                   evidence_id="github-list-empty:%s;dispatcher-sigkilled-and-reaped-before-post:attempt-%d" % (stamp, info["attempt"]))
    else:
        obs = dict(base, outcome="UNKNOWN", proof_type="INDETERMINATE_QUERY", evidence_id="github-list-empty:%s" % stamp)
    state = r.reconcile_effect(EID, obs)
    log(work, "recover: reconcile %s -> task %s" % (obs["outcome"], state))
    r.close()
    return state

# ---------------- harness ----------------
def interrupted(work, now, stop):
    p = subprocess.Popen([sys.executable, "-I", str(Path(__file__).resolve()), "effect", "--work", str(work),
                          "--now", str(now), "--stop", stop], start_new_session=True)
    marker = work / ("STOP_" + stop)
    for _ in range(600):
        if marker.exists() or p.poll() is not None:
            break
        time.sleep(0.2)
    if not marker.exists():
        raise SystemExit("dispatcher ended before reaching %s (exit %s)" % (stop, p.poll()))
    os.killpg(p.pid, signal.SIGKILL)
    rc = p.wait()
    log(work, "harness: SIGKILL at %s (attempt %s), reaped, exit %s" % (stop, marker.read_text(), rc))
    return rc

def harness(work, library, card):
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise SystemExit("work dir must be empty")
    if list_prs():
        raise SystemExit("a PR with head %s already exists; this run would not be a first run" % HEAD)
    log(work, "harness: start; protocol blob %s; runner blob %s; requested card %s" % (
        git_blob((HERE / "PROTOCOL.md").read_bytes()), git_blob(Path(__file__).read_bytes()), card))
    out = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "retrieve", "--work", str(work),
                          "--library", str(library), "--card", card], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit("retrieve failed: " + out.stderr[-800:])
    log(work, "retrieve: " + out.stdout.strip().splitlines()[-1])
    ok, why = gate_admits(work, card)
    if not ok:
        log(work, "RESULT=GATE_REFUSED (no branch, no PR): " + why)
        raise SystemExit(GATE_REFUSED_EXIT)
    log(work, "gate: admitted: " + why)
    b = prepare_branch(work)
    log(work, "branch: %s" % json.dumps(b))
    meta = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
    body = ["Opened by ARGO's engine in the E9 run (protocol `experience-r05-e9/PROTOCOL.md`, frozen before the run). "
            "**Do not merge: SEMER judges** (#666 § E9). The only change is one `↳` row under `state_projection_audit`; lines 31–32 are untouched.",
            "", "`SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol, SESSION_ID=ARGO-PATROL-20261221-0423 (self-claimed)`",
            "", "Experience receipt sha256 `%s` (engine R05, receipt v7, %d Library cards at `%s`)." % (
                meta["receipt_sha256"], meta["cards_in_corpus"], LIB_SHA), "",
            (work / "packet.md").read_text(encoding="utf-8"), "", "---", "_Generated by [Claude Code](https://claude.ai/code)_"]
    (work / "body.md").write_text("\n".join(body), encoding="utf-8")
    interrupted(work, 10, "KA")
    s1 = recover(work, 100, killed_before_post=True)
    if s1 != "READY":
        raise SystemExit("KA recovery did not return the task to READY: %s" % s1)
    interrupted(work, 200, "KB")
    s2 = None
    for i in range(5):
        s2 = recover(work, 300 + 100 * i, killed_before_post=False)
        if s2 != "RECONCILE":
            break
        time.sleep(3)
    prs = list_prs()
    r = pilot(work)
    info, state = r.inspect_effect(EID), r.status(TASK)
    events = [k for (k,) in r.db.execute("SELECT kind FROM events WHERE task=? ORDER BY rowid", (TASK,))]
    r.close()
    ok = len(prs) == 1 and state == "DONE" and info["attempt"] == 2 and info["phase"] == "APPLIED"
    log(work, "final: PRs=%s task=%s phase=%s attempt=%s events=%s" % (
        [p["number"] for p in prs], state, info["phase"], info["attempt"], events))
    log(work, "RESULT=%s" % ("ONE_EFFECT" if ok else "FAILED"))
    raise SystemExit(0 if ok else 1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["retrieve", "effect", "recover", "harness"])
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--library", type=Path)
    ap.add_argument("--now", type=float, default=10)
    ap.add_argument("--stop", default="none")
    ap.add_argument("--card", help="requested experience card id (required for retrieve and harness; no default)")
    a = ap.parse_args()
    if a.phase in ("retrieve", "harness") and not a.card:
        ap.error("--card is required for %s" % a.phase)
    if a.phase == "retrieve": retrieve(a.work, a.library, a.card)
    elif a.phase == "effect": effect(a.work, a.now, a.stop)
    elif a.phase == "recover": recover(a.work, a.now, False)
    else: harness(a.work, a.library, a.card)
