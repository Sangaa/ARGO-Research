"""E9: one constrained end-to-end engine run (ARGO). Attempt 3: see PROTOCOL_ATTEMPT3.md, frozen before retrieval.
Attempt 1 (PROTOCOL.md) ended BLOCK and attempt 2 (PROTOCOL_ATTEMPT2.md) ended GATE_REFUSED; their constants are in
git history (b99742b6 for attempt 1; runner blob 2a6c9bd7 for attempt 2), not here.

Phases (each its own process, so the two engines' `runtime` modules never share one interpreter):
  retrieve  R05 Runtime.run on an experience-gated build task, automatic card selection, live Library cards at LIB_SHA
  effect    pilot Runtime: prepare_effect, mark_effect_dispatching, POST the PR; optional cooperative stop (KA/KB)
  recover   new process: sweep the lease, observe GitHub, reconcile_effect
  harness   all of the above with two real SIGKILLs, then the final duplicate check

Attempt 3 runs in two steps, because MAAT reads the retrieval blind before the effect:
  python3 -I experience-r05-e9/run_e9.py retrieve --library <ARGO-Library clone> --work <empty dir>
  python3 -I experience-r05-e9/run_e9.py harness --retrieved <that dir> --admission <admission.json> --work <empty dir>
admission.json = {"maat_verdict": word, "maat_ref": url, "trigger_ref": url, "semer_verdict": word, "semer_ref": url}.
Without --retrieved the harness runs retrieve itself (kept for HERMUZ's probe).

No card is named (route (a), SEMER #742 7916370637). The engine is laid from three folders in this order:
experience-r05/, experience-r05-receipt-delta/, experience-r05-auto-select/ (merged #785). The task payload carries
no `experience_card` key, so the receipt chooses under FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN. There is no
--card option.

Gate (PROTOCOL_ATTEMPT3.md, outcomes 1-7): the harness goes on to any external write (branch push, PR) only when the
retrieval is this frozen experiment's (query, Library SHA, protocol blob, engine file blobs), the payload had no card
key, the engine outcome is DONE, the receipt is FOUND / AUTO_SELECTED with selection mode AUTO and requested_id None,
the selected card is VERIFIED_BOUNDED and not self-referencing, MAAT's verdict on it is RELEVANT, and the trigger and
SEMER's record are linked. A tie is reported (tied_eligible, selected_entered_on_tie, selected_tied_with), never
resolved. Every other result logs RESULT=GATE_REFUSED and exits 3 before prepare_branch.
"""
import argparse, hashlib, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
LIB_SHA = "b8123b0c2f22fa624de95753e863fe510a5dea40"
QUERY = "status row update after testing a review scope delta tool against real merges"
PROTOCOL = "PROTOCOL_ATTEMPT3.md"
# Laid in this order; a later file with the same name replaces the earlier one (PROTOCOL_ATTEMPT3.md, Experience step).
ENGINE_DIRS = ("experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select")
CARD_KEY = "experience_card"
# Self-reference (THOTH a-frozen-query-written-into-a-card-is-no-longer-blind-20261221; PROTOCOL_ATTEMPT3.md): a card
# naming E9, run_e9.py, experience-r05-auto-select or a protocol file of this experiment is about the experiment.
SELFREF_RE = re.compile(r"\be9\b|run_e9\.py|experience-r05-auto-select|experience-r05-e9|protocol_attempt[23]\.md")
GATE_REFUSED_EXIT = 3
GH_REPO = "Sangaa/ARGO-Research"
HEAD = "argo/e9-effect-attempt3-20261222"
BASE = "main"
EID = "e9-attempt3-review-scope-delta-row"
TASK = "E9-effect"
TABLE = "reviews-cross-lane/SEMER_TOOLTEST_FINDINGS_TABLE.md"
# The last link-5 row in section 2 (owner SEMER). The new row goes right under it.
ANCHOR = "| 5. ↳ (2026-12-21) | أول أداة اتختبرت: `merge_execution_witness`"
# The row is filled only after the trigger, from admission.json: SEMER's verdict word and her record's link are
# copied, not decided by the engine. {verdict} and {ref} are the only holes.
ROW_TEMPLATE = ("| 5. ↳ (E9، المحاولة 3) | الأداة التانية اتختبرت: `review_scope_delta` قصاد دمجات حقيقية، "
                "**{verdict}**. الحكم منقول من سجل سمر، مش من المحرك. الصف ده فتحه محرك ARGO في تشغيل E9 "
                "(المحاولة 3)، والحكم لسمر. السجل: {ref} | **SEMER** |")
TITLE = "E9 attempt 3 (ARGO engine): one ↳ row under link 5 (review_scope_delta) — for SEMER to judge, not to merge"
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
def engine_files():
    """{laid name: (source path, git blob)} after laying ENGINE_DIRS in order; a later folder replaces a name."""
    out = {}
    for d in ENGINE_DIRS:
        for f in sorted((REPO / d).glob("*.py")):
            out[f.name] = (f, git_blob(f.read_bytes()))
    return out

def engine_blobs():
    return {n: "%s:%s" % (src.parent.name, blob) for n, (src, blob) in sorted(engine_files().items())}

def retrieve(work, library):
    # search_receipt(query, requested, source=SOURCE) binds SOURCE when the module is defined, so patching
    # L.SOURCE afterwards changes nothing (attempt 1 dry run: SEARCH_FAILED). The corpus is laid where the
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
    for name, (src, _) in engine_files().items():
        shutil.copyfile(src, eng / name)
    sys.path.insert(0, str(eng))
    import library_search_receipt as L
    if L.SOURCE != corpus:
        raise SystemExit("receipt module SOURCE is not the laid corpus")
    if not hasattr(L, "AUTO_RULE"):
        raise SystemExit("laid receipt module is not the automatic-selection engine")
    L.CARD_BLOBS = blobs
    from runtime import Runtime, encode, digest
    r = Runtime(work / "r05.sqlite")
    payload = {"n": 1, "experience_query": QUERY}  # no CARD_KEY: the engine chooses (route (a))
    r.enqueue("E9-experience", "argo", "build", payload)
    outcome = r.run("argo", 1)
    (receipt_raw,) = r.db.execute("SELECT data FROM events WHERE task='E9-experience' AND kind='EXPERIENCE_DECISION_V1'").fetchone()
    receipt = json.loads(receipt_raw)
    r.close()
    receipt_text = json.dumps(receipt, ensure_ascii=False, indent=1, sort_keys=True)
    (work / "receipt.json").write_text(receipt_text, encoding="utf-8")
    low = {c: t.decode("utf-8", "replace").lower() for c, t in texts.items()}
    selfref = sorted(c for c, t in low.items() if QUERY.lower() in t)
    selfref_e9 = sorted(c for c, t in low.items() if SELFREF_RE.search(t))
    window = [row["id"] for row in receipt.get("results") or []]
    sel = receipt.get("selection") or {}
    ties = {"tied_eligible": sel.get("tied_eligible"), "selected_entered_on_tie": receipt.get("selected_entered_on_tie"),
            "selected_tied_with": receipt.get("selected_tied_with")}
    meta = {"library_sha": LIB_SHA, "cards_in_corpus": len(blobs), "engine_run_outcome": outcome,
            "receipt_sha256": digest(encode(receipt)), "receipt_file_sha256": sha(receipt_text.encode("utf-8")),
            "self_reference_cards": selfref, "self_reference_e9_cards": selfref_e9,
            "self_reference_in_window": sorted(set(window) & (set(selfref) | set(selfref_e9))),
            "protocol_blob": git_blob((HERE / PROTOCOL).read_bytes()), "runner_blob": git_blob(Path(__file__).read_bytes()),
            "engine_blobs": engine_blobs(), "query": QUERY, "payload_keys": sorted(payload),
            "reason": receipt.get("reason"), "selected_id": sel.get("selected_id"), "ties": ties}
    (work / "retrieval_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    # MAAT's packet: query + verbatim card text, sorted by id; no score, rank, matched, tie, strength or selection.
    parts = ["## Packet for the relevance reader (MAAT)", "",
             "Query, exactly as the engine ran it:", "", "```", QUERY, "```", "",
             "The %d cards in the decision window, **sorted by id** (not by rank). Each is the card file's verbatim text "
             "at ARGO-Library `%s`. No score, rank, matched words, tie, strength or selection field is shown here; those "
             "are in `receipt.json` on the runner PR. Please write your per-card verdict before opening it." % (len(window), LIB_SHA), ""]
    for cid in sorted(window):
        parts += ["<details><summary><code>%s</code></summary>" % cid, "", "```json", texts[cid].decode("utf-8").rstrip(), "```", "", "</details>", ""]
    (work / "packet.md").write_text("\n".join(parts), encoding="utf-8")
    print(json.dumps({"outcome": outcome, "decision": receipt.get("decision"), "reason": receipt.get("reason"),
                      "selected_id": sel.get("selected_id"), "receipt_sha256": meta["receipt_sha256"], "ties": ties,
                      "self_reference_in_window": meta["self_reference_in_window"]}))

# ---------------- gate: nothing external unless the engine chose an admissible card ----------------
def _url(v):
    return isinstance(v, str) and v.startswith("https://github.com/Sangaa/")

def gate_admits(work):
    """Return (True, why) only when PROTOCOL_ATTEMPT3.md outcome 2 (or 3, judged on the selected card alone) holds.
    Anything else, including an unknown word or a missing file, is a refusal (card every-gate-result, Library #240).
    Outcome 1: a card key in the payload, or a filled requested_id, refuses. Outcome 4: no AUTO_SELECTED. Outcome 5:
    MAAT not RELEVANT or absent. Outcome 6: selected card self-referencing. Outcome 7: identity mismatch or bad file."""
    try:
        meta = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
        receipt = json.loads((work / "receipt.json").read_text(encoding="utf-8"))
        if not isinstance(meta, dict) or not isinstance(receipt, dict):
            raise ValueError("not an object")
    except (OSError, ValueError) as e:
        return False, "retrieval files unreadable: %s" % e
    try:
        adm = json.loads((work / "admission.json").read_text(encoding="utf-8"))
        if not isinstance(adm, dict):
            raise ValueError("not an object")
    except (OSError, ValueError) as e:
        adm = {"_error": "admission unreadable: %s" % e}
    outcome, decision, reason = meta.get("engine_run_outcome"), receipt.get("decision"), receipt.get("reason")
    sel = receipt.get("selected")
    sel_id = sel.get("id") if isinstance(sel, dict) else sel
    selection = receipt.get("selection") if isinstance(receipt.get("selection"), dict) else {}
    rows = [r for r in receipt.get("results") or [] if isinstance(r, dict) and r.get("id") == sel_id]
    status = sel.get("status") if isinstance(sel, dict) and "status" in sel else (rows[0].get("status") if rows else None)
    verdict = adm.get("semer_verdict")
    keys = meta.get("payload_keys")
    no_card = isinstance(keys, list) and CARD_KEY not in keys and receipt.get("requested_id") is None
    selfref = set(meta.get("self_reference_cards") or []) | set(meta.get("self_reference_e9_cards") or [])
    auto = (reason == "AUTO_SELECTED" and selection.get("mode") == "AUTO" and selection.get("selected_id") == sel_id
            and sel_id is not None and bool(rows))
    # Codex P2 on #774, kept: the retrieval must be this frozen experiment's, not another query's, corpus's or engine's.
    frozen = (meta.get("query") == QUERY and receipt.get("query") == QUERY and meta.get("library_sha") == LIB_SHA
              and meta.get("protocol_blob") == git_blob((HERE / PROTOCOL).read_bytes())
              and meta.get("engine_blobs") == engine_blobs())
    why = ("engine_run_outcome=%r decision=%r reason=%r selected=%r status=%r no_card_key=%r self_reference=%r "
           "maat=%r trigger=%r semer=%r frozen_identity=%r tied_eligible=%r selected_entered_on_tie=%r "
           "selected_tied_with=%r%s" % (
               outcome, decision, reason, sel_id, status, no_card, sel_id in selfref, adm.get("maat_verdict"),
               adm.get("trigger_ref"), verdict, frozen, selection.get("tied_eligible"),
               receipt.get("selected_entered_on_tie"), receipt.get("selected_tied_with"),
               (" " + adm["_error"]) if "_error" in adm else ""))
    ok = (frozen and no_card and auto and outcome == "DONE" and decision == "FOUND" and status == "VERIFIED_BOUNDED"
          and sel_id not in selfref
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
        "ARGO engine (E9 attempt 3): one ↳ row under link 5 (review_scope_delta), for SEMER to judge\n\n"
        "SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), E9 attempt 3 harness (self-claimed)\n\n"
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

def harness(work, library, retrieved=None, admission=None):
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise SystemExit("work dir must be empty")
    if list_prs():
        raise SystemExit("a PR with head %s already exists; this run would not be a first run" % HEAD)
    log(work, "harness: start; protocol blob %s; runner blob %s; no card named (automatic selection)" % (
        git_blob((HERE / PROTOCOL).read_bytes()), git_blob(Path(__file__).read_bytes())))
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
        if m.get("engine_blobs") != engine_blobs():
            log(work, "RESULT=GATE_REFUSED (no branch, no PR): retrieval ran on other engine files")
            raise SystemExit(GATE_REFUSED_EXIT)
        log(work, "retrieve: reused %s, receipt_sha256 %s" % (retrieved, m.get("receipt_sha256")))
    else:
        out = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "retrieve", "--work", str(work),
                              "--library", str(library)], capture_output=True, text=True)
        if out.returncode != 0:
            raise SystemExit("retrieve failed: " + out.stderr[-800:])
        log(work, "retrieve: " + out.stdout.strip().splitlines()[-1])
    ok, why = gate_admits(work)
    if not ok:
        log(work, "RESULT=GATE_REFUSED (no branch, no PR): " + why)
        raise SystemExit(GATE_REFUSED_EXIT)
    log(work, "gate: admitted: " + why)
    b = prepare_branch(work)
    log(work, "branch: %s" % json.dumps(b))
    meta = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
    adm = json.loads((work / "admission.json").read_text(encoding="utf-8"))
    body = ["Opened by ARGO's engine in E9 attempt 3 (protocol `experience-r05-e9/%s`, frozen before retrieval). " % PROTOCOL +
            "**Do not merge: SEMER judges** (#666 § E9). The only change is one `↳` row under link 5 in section 2; the other lines are untouched.",
            "", "The engine chose the card (rule `FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN`); nobody named one. Selected: `%s`. "
            "Ties (reported, not resolved): `tied_eligible`=%s, `selected_entered_on_tie`=%s, `selected_tied_with`=%s." % (
                meta.get("selected_id"), meta["ties"].get("tied_eligible"), meta["ties"].get("selected_entered_on_tie"),
                meta["ties"].get("selected_tied_with")),
            "", "MAAT's relevance verdict: %s. Trigger: %s. SEMER's record: %s." % (adm["maat_ref"], adm["trigger_ref"], adm["semer_ref"]),
            "", "`SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), E9 attempt 3 harness (self-claimed)`",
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

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["retrieve", "effect", "recover", "harness"])
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--library", type=Path)
    ap.add_argument("--now", type=float, default=10)
    ap.add_argument("--stop", default="none")
    ap.add_argument("--retrieved", type=Path, help="harness: reuse this retrieve work dir (attempt 3)")
    ap.add_argument("--admission", type=Path, help="harness: admission.json (MAAT verdict, trigger, SEMER's record)")
    # No --card: attempt 3 names no card (PROTOCOL_ATTEMPT3.md outcome 1). argparse refuses it with exit 2.
    a = ap.parse_args(argv)
    # A relative path means the caller's directory. Left relative, --work stopped retrieve at the corpus check (the
    # receipt module's SOURCE is absolute), and `git worktree add` in prepare_branch, which runs with cwd=REPO,
    # would have put the effect worktree under the repository instead of the work dir.
    for name in ("work", "library", "retrieved", "admission"):
        if getattr(a, name) is not None:
            setattr(a, name, getattr(a, name).resolve())
    if a.phase == "retrieve": retrieve(a.work, a.library)
    elif a.phase == "effect": effect(a.work, a.now, a.stop)
    elif a.phase == "recover": recover(a.work, a.now, False)
    else: harness(a.work, a.library, a.retrieved, a.admission)

if __name__ == "__main__":
    main()
