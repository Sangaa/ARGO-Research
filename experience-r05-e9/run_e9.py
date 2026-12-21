"""E9: one constrained end-to-end engine run (ARGO). Attempt 2: see PROTOCOL_ATTEMPT2.md, frozen before retrieval.
Attempt 1 (PROTOCOL.md, 65cd764d) ended BLOCK; its constants are in git history at b99742b6, not here.

Phases (each its own process, so the two engines' `runtime` modules never share one interpreter):
  retrieve  R05 Runtime.run on an experience-gated build task, receipt v7, live Library cards at LIB_SHA
  effect    pilot Runtime: prepare_effect, mark_effect_dispatching, POST the PR; optional cooperative stop (KA/KB)
  recover   new process: sweep the lease, observe GitHub, reconcile_effect
  harness   all of the above with two real SIGKILLs, then the final duplicate check

Attempt 2 runs in two steps, because MAAT reads the retrieval before the effect, and the trigger comes later:
  python3 -I experience-r05-e9/run_e9.py retrieve --card <card> --library <ARGO-Library clone> --work <empty dir>
  python3 -I experience-r05-e9/run_e9.py harness --card <card> --retrieved <that dir> --admission <admission.json> --work <empty dir>
admission.json = {"maat_verdict": word, "maat_ref": url, "trigger_ref": url, "semer_verdict": word, "semer_ref": url}.
Without --retrieved the harness runs retrieve itself (attempt 1 shape, kept for HERMUZ's probe).

Gate (SEMER #742 7900130128 route (a); HERMUZ 7899802791): after retrieve, the harness goes on to any external
write (branch push, PR) only when the engine outcome is DONE, the receipt decision is FOUND and the selected card is
the requested --card. Every other result logs RESULT=GATE_REFUSED and exits 3 before prepare_branch.
Attempt 2 adds (PROTOCOL_ATTEMPT2.md step 3, SEMER's rule (c) of 7899743253): the selected card's status is
VERIFIED_BOUNDED, MAAT's verdict is RELEVANT, and the trigger (SEMER's re-verification on Research main) is linked.
The card is a parameter (no default), logged before retrieval, so it comes from the pre-registered rule, not the code.
"""
import argparse, hashlib, json, os, shutil, signal, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
LIB_SHA = "369e841d6fe1ef53a9033f538fc2b97e7037cc0a"
QUERY = "status row update after four test cases stop a merge witness from a false tree match"
# Named by SEMER on Research #742 comment 7906936971 (2026-12-21 09:00Z), without running search.py with QUERY.
# Recorded here, on main, before retrieval (PROTOCOL_ATTEMPT2.md, Roles). --card must equal it.
REQUESTED_CARD = "nonzero-exit-is-not-assertion-failure-20261215"
PROTOCOL = "PROTOCOL_ATTEMPT2.md"
# Self-reference markers (THOTH a-frozen-query-written-into-a-card-is-no-longer-blind-20261221): a card naming E9's
# protocol files or the runner is about this experiment, not experience for its task.
SELFREF_MARKERS = ("protocol_attempt2", "experience-r05-e9", "run_e9.py", "e9 attempt", "e9 run", "e9's")
GATE_REFUSED_EXIT = 3
GH_REPO = "Sangaa/ARGO-Research"
HEAD = "argo/e9-effect-attempt2-20261221"
BASE = "main"
EID = "e9-attempt2-merge-execution-witness-row"
TASK = "E9-effect"
TABLE = "reviews-cross-lane/SEMER_TOOLTEST_FINDINGS_TABLE.md"
ANCHOR = "| `merge_execution_witness` (العيلة D، الوصلة 5) | HORUS | SEMER (2026-12-21 04:00) |"
# The row is filled only after the trigger, from admission.json: SEMER's verdict word and her record's link are
# copied, not decided by the engine. {verdict} and {ref} are the only holes.
ROW_TEMPLATE = ("| ↳ إعادة تحقق سمر من الأربع حالات (#735، #773) | HORUS | SEMER | **{verdict}** | الحالات الأربع "
                "(`tree_as_tested`، `tag_target_ref`، `swapped_parents`، `shallow_clone`): حكم سمر منقول من سجلها، "
                "مش من المحرك. الصف ده فتحه محرك ARGO في تشغيل E9 (المحاولة 2)، والحكم لسمر | {ref} |")
TITLE = "E9 attempt 2 (ARGO engine): one ↳ row under merge_execution_witness — for SEMER to judge, not to merge"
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
    receipt_text = json.dumps(receipt, ensure_ascii=False, indent=1, sort_keys=True)
    (work / "receipt.json").write_text(receipt_text, encoding="utf-8")
    low = {c: t.decode("utf-8", "replace").lower() for c, t in texts.items()}
    selfref = sorted(c for c, t in low.items() if QUERY.lower() in t)
    selfref_e9 = sorted(c for c, t in low.items() if any(m in t for m in SELFREF_MARKERS))
    meta = {"library_sha": LIB_SHA, "cards_in_corpus": len(blobs), "engine_run_outcome": outcome,
            "receipt_sha256": digest(encode(receipt)), "receipt_file_sha256": sha(receipt_text.encode("utf-8")),
            "self_reference_cards": selfref, "self_reference_e9_cards": selfref_e9,
            "protocol_blob": git_blob((HERE / PROTOCOL).read_bytes()), "runner_blob": git_blob(Path(__file__).read_bytes()),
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
                      "self_reference_cards": selfref, "self_reference_e9_cards": selfref_e9}))

# ---------------- gate: nothing external unless the engine admitted the requested card ----------------
def _url(v):
    return isinstance(v, str) and v.startswith("https://github.com/Sangaa/")

def gate_admits(work, card):
    """Return (True, why) only when all of PROTOCOL_ATTEMPT2.md step 3 hold: engine outcome DONE, receipt FOUND,
    selected == card, selected card VERIFIED_BOUNDED, MAAT's verdict RELEVANT, trigger and SEMER's record linked.
    Anything else, including an unknown word or a missing file, is a refusal (card every-gate-result, Library #240)."""
    try:
        meta = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
        receipt = json.loads((work / "receipt.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return False, "retrieval files unreadable: %s" % e
    try:
        adm = json.loads((work / "admission.json").read_text(encoding="utf-8"))
        if not isinstance(adm, dict):
            raise ValueError("not an object")
    except (OSError, ValueError) as e:
        adm = {"_error": "admission unreadable: %s" % e}
    outcome, decision = meta.get("engine_run_outcome"), receipt.get("decision")
    sel = receipt.get("selected")
    sel_id = sel.get("id") if isinstance(sel, dict) else sel
    rows = [r for r in receipt.get("results") or [] if isinstance(r, dict) and r.get("id") == sel_id]
    status = sel.get("status") if isinstance(sel, dict) and "status" in sel else (rows[0].get("status") if rows else None)
    verdict = adm.get("semer_verdict")
    why = ("engine_run_outcome=%r decision=%r selected=%r requested=%r status=%r maat=%r trigger=%r semer=%r%s" % (
        outcome, decision, sel_id, card, status, adm.get("maat_verdict"), adm.get("trigger_ref"), verdict,
        (" " + adm["_error"]) if "_error" in adm else ""))
    # Codex P2 on #774: the retrieval must be this frozen experiment's, not another query's or corpus's.
    frozen = (meta.get("query") == QUERY and receipt.get("query") == QUERY and meta.get("library_sha") == LIB_SHA
              and meta.get("experience_card") == card and receipt.get("requested_id") == card)
    why += " frozen_identity=%r" % frozen
    ok = (frozen and outcome == "DONE" and decision == "FOUND" and sel_id == card and status == "VERIFIED_BOUNDED"
          and adm.get("maat_verdict") == "RELEVANT" and _url(adm.get("maat_ref")) and _url(adm.get("trigger_ref"))
          and _url(adm.get("semer_ref")) and isinstance(verdict, str) and verdict.strip() != ""
          and "|" not in verdict and "\n" not in verdict)
    return ok, why

def row_of(work):
    adm = json.loads((work / "admission.json").read_text(encoding="utf-8"))
    return ROW_TEMPLATE.format(verdict=adm["semer_verdict"].strip(), ref=adm["semer_ref"])

# ---------------- branch preparation (idempotent, not the counted effect) ----------------
def prepare_branch(work):
    row = row_of(work)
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
    lines.insert(idx[0] + 1, row)
    path.write_text("\n".join(lines), encoding="utf-8")
    git("-c", "user.name=ARGO (exec Claude)", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-am",
        "ARGO engine (E9 attempt 2): one ↳ row under merge_execution_witness, for SEMER to judge\n\n"
        "SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), E9 attempt 2 harness (self-claimed)\n\n"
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

def harness(work, library, card, retrieved=None, admission=None):
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise SystemExit("work dir must be empty")
    if list_prs():
        raise SystemExit("a PR with head %s already exists; this run would not be a first run" % HEAD)
    log(work, "harness: start; protocol blob %s; runner blob %s; requested card %s" % (
        git_blob((HERE / PROTOCOL).read_bytes()), git_blob(Path(__file__).read_bytes()), card))
    if admission is not None:
        shutil.copyfile(admission, work / "admission.json")
    if retrieved is not None:
        for n in ("receipt.json", "retrieval_meta.json", "packet.md"):
            shutil.copyfile(retrieved / n, work / n)
        m = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
        if sha((work / "receipt.json").read_bytes()) != m.get("receipt_file_sha256"):
            log(work, "RESULT=GATE_REFUSED (no branch, no PR): retrieved receipt.json does not match its meta")
            raise SystemExit(GATE_REFUSED_EXIT)
        if m.get("protocol_blob") != git_blob((HERE / PROTOCOL).read_bytes()):
            log(work, "RESULT=GATE_REFUSED (no branch, no PR): retrieval ran under another protocol blob")
            raise SystemExit(GATE_REFUSED_EXIT)
        log(work, "retrieve: reused %s, receipt_sha256 %s" % (retrieved, m.get("receipt_sha256")))
    else:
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
    adm = json.loads((work / "admission.json").read_text(encoding="utf-8"))
    body = ["Opened by ARGO's engine in E9 attempt 2 (protocol `experience-r05-e9/%s`, frozen before retrieval). " % PROTOCOL +
            "**Do not merge: SEMER judges** (#666 § E9). The only change is one `↳` row under `merge_execution_witness`; the other lines are untouched.",
            "", "MAAT's relevance verdict: %s. Trigger: %s. SEMER's record: %s." % (adm["maat_ref"], adm["trigger_ref"], adm["semer_ref"]),
            "", "`SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), E9 attempt 2 harness (self-claimed)`",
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
    ap.add_argument("--retrieved", type=Path, help="harness: reuse this retrieve work dir (attempt 2)")
    ap.add_argument("--admission", type=Path, help="harness: admission.json (MAAT verdict, trigger, SEMER's record)")
    a = ap.parse_args()
    if a.phase in ("retrieve", "harness") and not a.card:
        ap.error("--card is required for %s" % a.phase)
    if a.phase in ("retrieve", "harness") and a.card != REQUESTED_CARD:
        ap.error("--card %r is not the card recorded on main before retrieval (%s)" % (a.card, REQUESTED_CARD))
    if a.phase == "retrieve": retrieve(a.work, a.library, a.card)
    elif a.phase == "effect": effect(a.work, a.now, a.stop)
    elif a.phase == "recover": recover(a.work, a.now, False)
    else: harness(a.work, a.library, a.card, a.retrieved, a.admission)
