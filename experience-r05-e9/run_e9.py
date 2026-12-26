"""E9: one constrained end-to-end engine run (ARGO). Attempt 5: see PROTOCOL_ATTEMPT5.md, frozen before the first question.
Attempt 1 ended BLOCK; attempts 2, 3 and 4 ended GATE_REFUSED. Their constants are in git history (runner blob f20ff394
for attempt 4), not here.

Phases (each its own process, so the two engines' `runtime` modules never share one interpreter):
  ask       the asking seat puts one question; the engine answers with a card to look at, and the trail file keeps both
  look      the asking seat's word on that card and its reason
  no_code   the asking seat's reason why no problem code fits
  retrieve  R05 Runtime.run on an experience-gated build task with the finished trail: the engine asks every question again
  effect    pilot Runtime: prepare_effect, mark_effect_dispatching, POST the PR; optional cooperative stop (KA/KB)
  recover   new process: sweep the lease, observe GitHub, reconcile_effect
  harness   all of the above with two real SIGKILLs, then the final duplicate check

  python3 -I experience-r05-e9/run_e9.py ask --task N --library <ARGO-Library clone> --trail <file> --route words|code \
      --question "2 to 7 words" [--code '#code'] --why "..."
  python3 -I experience-r05-e9/run_e9.py look --task N --library <clone> --trail <file> --word RELEVANT|PARTIAL|NOT_RELEVANT --why "..."
  python3 -I experience-r05-e9/run_e9.py no_code --task N --library <clone> --trail <file> --why "..."
  python3 -I experience-r05-e9/run_e9.py retrieve --task N --library <clone> --trail <file> --work <empty dir>
  python3 -I experience-r05-e9/run_e9.py harness --task N --library <clone> --retrieved <that dir> \
      [--admission <admission.json>] --work <empty dir> [--earlier <refused harness dir of each task before N>]
admission.json = {"words": {"A": word, ...}, "maat_ref": url}: MAAT's word on every card of packet.md, by its letter. The
runner finds which letter is the selected card; nobody maps it by hand. A task where nothing was found needs no reading.

No card is named: the payload carries no `experience_card` key and there is no --card option. The engine is laid from
ENGINE_DIRS in order; the last folder is experience-r05-ask-look, rule ASK_LOOK_ASK_AGAIN_T2. The opening of a trail
(need, relevant_if, by) is the TASKS constant, so it is frozen with the protocol and before any question.

Who is eligible: unchanged since attempt 4. The set SEMER's lock was measured on (Research #813 7981555589, accepted in
#130 8027396918): tier T2 by HERMUZ's pool_v3.tier with THOTH's parser, minus self-referencing cards (SELFREF_RE), at
LIB_SHA. `eligible_ids` computes it here from the Library's own blobs with the rule files pinned by blob, and refuses
under 15 cards or when the set is not the locked one.

Gate (PROTOCOL_ATTEMPT5.md): the harness goes on to any external write (branch push, PR) only when `gate_admits` says
outcome 2. Before that it runs the whole retrieval again from the trail inside the receipt, in a new process, and
refuses (outcome 7) any receipt, packet or meta that differs, whatever the difference is. A reused file is believed about
one thing only: what the asking seat asked and what it wrote about each card.
"""
import argparse, hashlib, importlib.util, json, os, re, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
LIB_SHA = "f197f809427c854ba179b9fabc79ffa43f309a08"  # the lock commit (SEMER, #130 8027396918)
PROTOCOL = "PROTOCOL_ATTEMPT5.md"
# Laid in this order; a later file with the same name replaces the earlier one (ASK_LOOK.md, wiring point 1).
ENGINE_DIRS = ("experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select", "experience-r05-t2-select",
               "experience-r05-ask-look")
CARD_KEY = "experience_card"
# Self-reference (THOTH a-frozen-query-written-into-a-card-is-no-longer-blind-20261221): a card naming E9, run_e9.py,
# experience-r05-auto-select or a protocol file of this experiment is about the experiment. Unchanged from attempt 3 on
# purpose: SEMER's lock was counted with this exact pattern, and widening it would change the locked set.
SELFREF_RE = re.compile(r"\be9\b|run_e9\.py|experience-r05-auto-select|experience-r05-e9|protocol_attempt[23]\.md")
# The eligibility rule, pinned by blob: the files lock_count.py measured the lock with (ARGO #130 8024922809; SEMER
# 8027396918). A different file is a different rule, so it is refused, not used.
RULE_BLOBS = {
    "hermuz-e9-eligibility-rule/pool_v3.py": "b3a61ff9bdb582e844525c83891598094445d2a6",
    "hermuz-e9-eligibility-rule/pool_by_rule.py": "ec1059d3b96421e9ffef609abd7955e296caeb73",
    "hermuz-e9-eligibility-rule/verdict_record.py": "3e2127ddc8fb6278e93182b7dda108c51486b15b",
    "hermuz-e9-eligibility-rule/verdict_words.py": "5ee4edc6e04d1324b302e381675f22c445f38d2c",
    "thoth-eligibility-study/eligibility_routes.py": "8bbbbcf92e3d13bbea3d40d7e96405d3e71fb343",
}
LOCK_IDS_SHA256 = "1dcce76aeae5d2ab565f9a3791110c89eb177d072b326ce2f7e847dfebbf533c"  # sha256 of the 27 locked ids, sorted, one per line
GATE_REFUSED_EXIT = 3
GH_REPO = "Sangaa/ARGO-Research"
HEAD = "argo/e9-effect-attempt5-20261226"
BASE = "main"
EID = "e9-attempt5-findings-row"
TASK = "E9-effect"
TABLE = "reviews-cross-lane/SEMER_TOOLTEST_FINDINGS_TABLE.md"
RULE = "ASK_LOOK_ASK_AGAIN_T2"
CODES_FILE = "index/card_codes.txt"  # read at LIB_SHA, like the cards
# The tasks, frozen together in PROTOCOL_ATTEMPT5.md before any question and tried in this order. Each adds one ↳ row under
# a section-1 row of SEMER's table whose stated gap a merged, reviewed record has closed: the next three such rows after
# attempt 4's, in table order. The rows are frozen whole: they repeat the records and leave the status word to SEMER.
# HEAD and EID are shared, so the attempt can open one PR in all. need / relevant_if / ASKER are the opening of the trail.
# same_source: a card naming the task's own tool or records is the finding itself, not experience.
ASKER = "THOTH"
RV = "reviews-cross-lane/"
TASKS = {
    1: {"need": "The findings table says guards 16, 19 and 34 of a session tool have no test. A record now says new tests cover them. "
                "Before the table repeats it: how can such a record be wrong, and what must I look for in it?",
        "relevant_if": "It names a way in which a run that removes guards and sees tests go red, or stay green, can be read as proof of coverage when it is not, or what the run must contain to be proof.",
        "anchor": "| `session_receipt_review` | HORUS | HERMUZ |",
        "row": "| ↳ تحديث للسطر اللي فوق (E9، المحاولة 5) | HORUS | HERMUZ | التلات حراس اتغطوا، وكلمة الحالة لسمر | "
               "16 و19 و34: كل واحد لو اتشال دلوقتي بيوقّع `test_session_receipt_review` (#576 و#585). الكلام منقول من "
               "مراجعة هرمز على #585، مش من المحرك. الصف ده فتحه محرك ARGO في تشغيل E9 | "
               "HERMUZ_REV_585_D99F5CD_SESSION_GUARD_TESTS |",
        "records": (RV + "HERMUZ_REV_585_D99F5CD_SESSION_GUARD_TESTS_2026-12-18.md",),
        "same_source": r"receipt_review|hermuz_rev_585|argo-research/pull/(571|576|585)\b|research #(571|576|585)\b"},
    2: {"need": "The findings table says four refusals of a tool can be removed and it still answers INVARIANT. The old test input broke two "
                "of them at once, so each hid the other. Before the table says they are covered: how do I know each refusal has its own proof?",
        "relevant_if": "It says how two checks that catch the same input hide each other's absence, or how to build an input or a run that tests one of them alone.",
        "anchor": "| `condition_attribution` | THOTH | HORUS |",
        "row": "| ↳ تحديث للسطر اللي فوق (E9، المحاولة 5) | THOTH | HORUS | الأربع رفضات اتغطوا، وكلمة الحالة لسمر | "
               "W126 وW128 وW155 وW89: كل واحد لو اتشال دلوقتي بيحمّر أداة التحقق، على طفرات حورس نفسه (#584). W89 متثبت من سطر "
               "الأوامر بس. الكلام منقول من مراجعة حورس على #584، مش من المحرك. الصف ده فتحه محرك ARGO في تشغيل E9 | "
               "HORUS_REV_584_CONDITION_ATTRIBUTION_R02 |",
        "records": (RV + "HORUS_REV_584_CONDITION_ATTRIBUTION_R02_2026-12-18.md",),
        "same_source": r"condition_attribution|horus_rev_584|argo-research/pull/584\b|research #584\b"},
    3: {"need": "The findings table asks for three tests, one for each of three guards that could be removed unseen. The three tests now exist and were "
                "run together. Before the table says each guard is covered: how do I know which test answers for which guard?",
        "relevant_if": "It says how a result taken over a group of tests or checks hides which one of them made it, or how to tell them apart.",
        "anchor": "| `claim_check_detection` | THOTH | CLAUDE |",
        "row": "| ↳ تحديث للسطر اللي فوق (E9، المحاولة 5) | THOTH | CLAUDE | التلات اختبارات موجودين، وكلمة الحالة لسمر | "
               "M14 وM16 وM21: كل اختبار بيمسك الحارس بتاعه لوحده، واحد لواحد (#625). الكلام منقول من مراجعة كلود على #625، مش من "
               "المحرك. الصف ده فتحه محرك ARGO في تشغيل E9 | CLAUDE_REV_625_GUARD_PIN_ATTRIBUTION |",
        "records": (RV + "CLAUDE_REV_625_GUARD_PIN_ATTRIBUTION_2026-12-18.md",),
        "same_source": r"claim_check_detection|claude_rev_625|argo-research/pull/(413|422|625)\b|research #(413|422|625)\b"},
}
TASK_NO, QUERY, RELEVANT_IF, ANCHOR, ROW, RECORDS, SAME_SOURCE_RE = 1, None, None, None, None, None, None
TITLE = "E9 attempt 5 (ARGO engine): one ↳ row in SEMER's findings table — for SEMER to judge, not to merge"

def use_task(n):
    """Point the module at task n of TASKS. main() calls it from --task; task 1 is set at import. QUERY is the task's need."""
    global TASK_NO, QUERY, RELEVANT_IF, ANCHOR, ROW, RECORDS, SAME_SOURCE_RE
    t = TASKS[n]
    TASK_NO, QUERY, RELEVANT_IF, ANCHOR, ROW, RECORDS = n, t["need"], t["relevant_if"], t["anchor"], t["row"], t["records"]
    SAME_SOURCE_RE = re.compile(t["same_source"])

use_task(1)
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

def card_texts(library):
    """{card id: raw bytes} of every cards/*.json at LIB_SHA, read from the Library's own git objects."""
    if library is None:
        raise ValueError("no --library: the eligible set cannot be recomputed")
    names = [n for n in git("ls-tree", "--name-only", LIB_SHA, "cards/", cwd=library).splitlines() if n.endswith(".json")]
    raw = subprocess.run(["git", "cat-file", "--batch"], input="".join("%s:%s\n" % (LIB_SHA, n) for n in names).encode(),
                         cwd=library, capture_output=True, check=True).stdout  # one process, not one a card
    out, at = {}, 0
    for n in names:
        end = raw.index(b"\n", at)
        blob, kind, size = raw[at:end].split()
        body = raw[end + 1:end + 1 + int(size)]
        if kind != b"blob" or git_blob(body) != blob.decode():
            raise ValueError("%s was not read whole" % n)
        out[Path(n).stem], at = body, end + 2 + int(size)
    return out

def rule_tier():
    """pool_v3.tier with THOTH's parser loaded the way lock_count.py loads it; refuses a rule file off its pin."""
    for rel, want in RULE_BLOBS.items():
        got = git_blob((REPO / rel).read_bytes())
        if got != want:
            raise ValueError("eligibility rule file %s is %s, pinned %s" % (rel, got[:8], want[:8]))
    spec = importlib.util.spec_from_file_location("pool_v3", REPO / "hermuz-e9-eligibility-rule/pool_v3.py")
    pool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pool)
    pool.v2.load_er(str(REPO / "thoth-eligibility-study/eligibility_routes.py"))
    pool.er = pool.v2.er
    return pool.tier

def ids_sha256(ids):
    """Same fingerprint as the engine's (experience-r05-t2-select), written here so the gate does not ask the engine."""
    return sha("\n".join(sorted(ids)).encode("utf-8"))

def eligible_ids(texts):
    """The locked set, recomputed: tier T2 and not self-referencing. Raises ValueError when it is not that set."""
    tier, ids = rule_tier(), set()
    for cid, raw in texts.items():
        text = raw.decode("utf-8")
        card = json.loads(text)
        if card.get("id") != cid:
            raise ValueError("card file %s holds another id" % cid)
        if tier(card) == "T2" and not SELFREF_RE.search(text.lower()):
            ids.add(cid)
    if len(ids) < 15:  # HERMUZ's PROPOSAL.md, kept by SEMER (#130 8027396918): the bar of 15 does not come down
        raise ValueError("only %d eligible cards, the bar is 15" % len(ids))
    if ids_sha256(ids) != LOCK_IDS_SHA256:
        raise ValueError("the %d recomputed ids are not the locked set" % len(ids))
    return frozenset(ids)

def card_codes(library, texts):
    """{card id: [its problem codes]} at LIB_SHA, for the cards of the corpus."""
    lines = git("show", LIB_SHA + ":" + CODES_FILE, cwd=library).splitlines()
    got = {l.split()[0]: l.split()[1:] for l in lines if l.strip() and not l.startswith("#")}
    if not set(got) <= set(texts):
        raise ValueError("%s names cards that are not in the corpus" % CODES_FILE)
    return got

def codes_sha256(codes):
    """Same fingerprint as the engine's (ask_look.codes_sha256), written here so the gate does not ask the engine."""
    return sha(json.dumps({c: list(cs) for c, cs in codes.items()}, sort_keys=True, separators=(",", ":")).encode())

def opening_sha256():
    """The frozen opening of this task's trail, fingerprinted as the engine does (ask_look.opening_sha256)."""
    return sha(json.dumps({"need": QUERY, "relevant_if": RELEVANT_IF, "by": ASKER}, sort_keys=True, separators=(",", ":")).encode())

def derived_meta(texts, receipt):
    """The meta fields that follow from the receipt and the pinned cards. `retrieve` writes them; the gate computes them
    again and refuses a difference, so an emptied or stale list in a reused file admits nothing."""
    low = {c: t.decode("utf-8", "replace").lower() for c, t in texts.items()}
    selfref = sorted(c for c, t in low.items() if QUERY.lower() in t)
    selfref_e9 = sorted(c for c, t in low.items() if SELFREF_RE.search(t))
    same_source = sorted(c for c, t in low.items() if SAME_SOURCE_RE.search(t))
    window = {row["id"] for row in receipt.get("results") or []}
    sel = receipt.get("selection") or {}
    return {"cards_in_corpus": len(texts),
            # the engine's own digest(encode(receipt)), written here so the gate does not import the engine
            "receipt_sha256": sha(json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()),
            "self_reference_cards": selfref, "self_reference_e9_cards": selfref_e9, "same_source_cards": same_source,
            "self_reference_in_window": sorted(window & (set(selfref) | set(selfref_e9) | set(same_source))),
            "reason": receipt.get("reason"), "selected_id": sel.get("selected_id"),
            "ties": {"tied_eligible": sel.get("tied_eligible"), "selected_entered_on_tie": receipt.get("selected_entered_on_tie"),
                     "selected_tied_with": receipt.get("selected_tied_with")}}

# What a reader sees of a card: the fields and the mask of relevance-measure/measure.py, whose packets hid eligibility.
MASK = re.compile(r"VERDICT\s*=\s*\S+|VERIFIED_BOUNDED|SOURCE_ONLY|CONFIRMED_BOUNDED|AUTHOR[- ]VERIFIED(?: ONLY)?", re.I)
SHOWN = ("title", "mechanisms", "problem", "failure", "correction", "transfer")

def packet_cards(receipt):
    """{letter: card id}: every card that stood in the window of any question, in an order that says nothing."""
    ids = {c["id"] for q in (receipt.get("ask_look") or {}).get("searched") or [] for c in q["considered"]}
    order = sorted(ids, key=lambda c: sha((QUERY + "\n" + c).encode("utf-8")))
    return {(chr(65 + i) if i < 26 else "A" + chr(65 + i - 26)): c for i, c in enumerate(order)}

def packet_text(texts, receipt):
    """MAAT's packet: the need, what a relevant card must say, and the cards. No question, rank, score, look or choice, and no
    id, author, status or verifier; review words are masked (attempt 4's packets marked eligibility, RESULT.md there)."""
    cards = packet_cards(receipt)
    parts = ["## Packet for the relevance reader (MAAT), task %d" % TASK_NO, "",
             "The work, and what is needed for it:", "", "> " + QUERY, "", "A card is relevant if:", "", "> " + RELEVANT_IF, "",
             "Please write one word for **every** card: `RELEVANT`, `PARTIAL` or `NOT_RELEVANT`, like `A PARTIAL`, with a short reason. "
             "`RELEVANT` means the card itself says it, not only that it is about the same subject. The %d cards are in an order that says "
             "nothing. Please do not open the trail, `receipt.json` or `retrieval_meta.json`, or look a card up, before your words are posted." % len(cards), ""]
    for letter, cid in cards.items():
        card = json.loads(texts[cid])
        shown = json.dumps({k: card.get(k) for k in SHOWN}, ensure_ascii=False, indent=1)
        parts += ["<details><summary>%s</summary>" % letter, "", "```json", MASK.sub("[masked]", shown), "```", "", "</details>", ""]
    return "\n".join(parts)

def lay(eng, library):
    """Lay the engine and the locked corpus in `eng`, set who is eligible and which card carries which code. Returns (receipt module, texts, ids, codes).

    search_receipt(query, requested, source=SOURCE) binds SOURCE when the module is defined, so patching L.SOURCE afterwards
    changes nothing (attempt 1 dry run: SEARCH_FAILED). The corpus is laid where the receipt module's own ROOT points instead."""
    corpus = eng / "witness/thoth_full_search_witness"
    (corpus / "tools").mkdir(parents=True)
    (corpus / "cards").mkdir()
    raw = WITNESS.read_bytes()
    if git_blob(raw) != SEARCH_BLOB:
        raise SystemExit("witness search.py blob mismatch")
    if git_blob(git("show", LIB_SHA + ":tools/search.py", cwd=library, raw=True)) != SEARCH_BLOB:
        raise SystemExit("Library search.py at LIB_SHA differs from the witness")
    shutil.copyfile(WITNESS, corpus / "tools/search.py")
    texts = card_texts(library)
    ids, codes = eligible_ids(texts), card_codes(library, texts)  # before the search: a wrong set must not produce a receipt
    blobs = {}
    for cid, b in texts.items():
        (corpus / "cards" / (cid + ".json")).write_bytes(b)
        blobs[cid] = git_blob(b)
    for name, (src, _) in engine_files().items():
        shutil.copyfile(src, eng / name)
    sys.path.insert(0, str(eng))
    import library_search_receipt as L
    if L.SOURCE != corpus:
        raise SystemExit("receipt module SOURCE is not the laid corpus")
    if getattr(L, "ASK_RULE", None) != RULE:
        raise SystemExit("laid receipt module is not the ask-look-ask-again engine")
    L.CARD_BLOBS, L.ELIGIBLE_IDS, L.CODES = blobs, ids, codes
    return L, texts, ids, codes

def talk(phase, trail_file, library, route, question, code, word, why):
    """One step of the asking seat (ask, look or no_code). The trail file is the only thing that changes."""
    with tempfile.TemporaryDirectory(prefix="e9-ask-") as tmp:
        L, texts, _, _ = lay(Path(tmp).resolve() / "engine_r05", library)
        trail = L.open_trail(QUERY, RELEVANT_IF, ASKER)
        if trail_file.exists():
            had = json.loads(trail_file.read_text(encoding="utf-8"))
            if L.opening_sha256(had) != opening_sha256():
                raise SystemExit("this trail was opened for another task or protocol")
            trail = had
        try:
            card = None
            if phase == "ask":
                card = L.ask(trail, route, question, code, why)
            elif phase == "look":
                L.look(trail, word, why)
            else:
                L.no_code_fits(trail, why)
        except ValueError as e:
            raise SystemExit("REFUSED (nothing was written, no question was spent): %s" % e)
        trail_file.write_text(json.dumps(trail, ensure_ascii=False, indent=1), encoding="utf-8")
        steps = trail["steps"]
        print("task %d | questions asked: %d of %d" % (TASK_NO, len(steps), L.MAX_ASKS))
        if phase == "ask" and card is None:
            print("Nothing came back. Ask again in other words, or by a code.")
        elif phase == "ask":
            print("Look at this card, then write your word on it. It is relevant if: %s\n" % RELEVANT_IF)
            low = texts[card].decode("utf-8").lower()
            if SAME_SOURCE_RE.search(low) or QUERY.lower() in low:
                print("NOTE: this card is about the task's own tool or records. It is the case, not experience; RELEVANT on it ends as outcome 6.\n")
            print(json.dumps({k: json.loads(texts[card]).get(k) for k in ("id",) + SHOWN}, ensure_ascii=False, indent=1))

def retrieve(work, library, trail_file):
    L, texts, ids, codes = lay(work / "engine_r05", library)
    trail = json.loads(trail_file.read_text(encoding="utf-8"))
    if L.opening_sha256(trail) != opening_sha256():
        raise SystemExit("this trail was opened for another task or protocol")
    L.TRAIL = trail
    from runtime import Runtime, encode, digest
    r = Runtime(work / "r05.sqlite")
    payload = {"n": 1, "experience_query": QUERY}  # no CARD_KEY: no card is named
    r.enqueue("E9-experience", "argo", "build", payload)
    outcome = r.run("argo", 1)
    row = r.db.execute("SELECT data FROM events WHERE task='E9-experience' AND kind='EXPERIENCE_DECISION_V1'").fetchone()
    if row is None:
        why = r.db.execute("SELECT data FROM events WHERE task='E9-experience' AND kind='EXPERIENCE_SEARCH_FAILED'").fetchone()
        raise SystemExit("the engine gave no decision (%s): %s" % (outcome, json.loads(why[0])["error"] if why else "no reason recorded"))
    receipt = json.loads(row[0])
    r.close()
    receipt_text = json.dumps(receipt, ensure_ascii=False, indent=1, sort_keys=True)
    (work / "receipt.json").write_text(receipt_text, encoding="utf-8")
    derived = derived_meta(texts, receipt)
    if derived["receipt_sha256"] != digest(encode(receipt)):
        raise SystemExit("receipt digest differs from the engine's")
    meta = {"task": TASK_NO, "library_sha": LIB_SHA, "engine_run_outcome": outcome,
            "receipt_file_sha256": sha(receipt_text.encode("utf-8")),
            "protocol_blob": git_blob((HERE / PROTOCOL).read_bytes()), "runner_blob": git_blob(Path(__file__).read_bytes()),
            "engine_blobs": engine_blobs(), "query": QUERY, "payload_keys": sorted(payload),
            "rule_blobs": RULE_BLOBS, "eligible_count": len(ids), "eligible_ids_sha256": ids_sha256(ids),
            "opening_sha256": opening_sha256(), "codes_sha256": codes_sha256(codes), **derived}
    (work / "retrieval_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (work / "packet.md").write_text(packet_text(texts, receipt), encoding="utf-8")
    print(json.dumps({"outcome": outcome, "decision": receipt.get("decision"), "reason": receipt.get("reason"),
                      "selected_id": meta["selected_id"], "receipt_sha256": meta["receipt_sha256"], "ties": meta["ties"],
                      "self_reference_in_window": meta["self_reference_in_window"]}))

# ---------------- gate: nothing external unless the engine chose an admissible card ----------------
def _url(v):
    return isinstance(v, str) and v.startswith("https://github.com/Sangaa/")

VERDICTS = ("RELEVANT", "PARTIAL", "NOT_RELEVANT")  # MAAT's words on a card
MOVE_ON = ("4", "5", "6")  # the outcomes that open the next task. Every other refusal stops the attempt.

def gate_admits(work, ids, ids_why="", texts=None, codes=None):
    """Return (admitted, why, outcome). `ids`, `texts` and `codes` are the harness's own: the recomputed eligible set (None
    when that failed, reason in ids_why), the cards and the code map at LIB_SHA. `outcome` is PROTOCOL_ATTEMPT5.md's number,
    decided here once, and admitted is exactly outcome "2" (outcome 3, a tie, is admitted on the selected card alone and is
    reported in why). Stop causes are read first, so a refusal with two causes never counts as the one that moves on:
      7  not this frozen experiment, another rule, opening, set or code map, a meta field or packet that differs from its
         recomputation, a card outside the set, an unknown or missing word, a missing or unreadable file, or anything not named here
      1  a card key in the payload, or a filled requested_id
      4  the asking seat found nothing relevant and said so (no reading is needed)
      WAIT  MAAT has not answered, or her words are not linked
      6  the selected card is self-referencing;  5  MAAT read it as not RELEVANT"""
    try:
        meta = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
        receipt = json.loads((work / "receipt.json").read_text(encoding="utf-8"))
        packet = (work / "packet.md").read_text(encoding="utf-8")
        if not isinstance(meta, dict) or not isinstance(receipt, dict):
            raise ValueError("not an object")
    except (OSError, ValueError) as e:
        return False, " ".join(("retrieval files unreadable: %s" % e).split()), "7"
    adm, adm_bad = {}, None
    try:
        adm = json.loads((work / "admission.json").read_text(encoding="utf-8"))
        if not isinstance(adm, dict):
            raise ValueError("not an object")
    except FileNotFoundError:
        pass  # MAAT has not answered: WAIT
    except (OSError, ValueError) as e:
        adm, adm_bad = {}, "admission unreadable: %s" % e
    try:
        derived = derived_meta(texts, receipt)
        differs = [k for k in derived if k not in meta or meta[k] != derived[k]]
        differs += [] if packet == packet_text(texts, receipt) else ["packet.md"]
        letters = {c: l for l, c in packet_cards(receipt).items()}
        asked = receipt["ask_look"]
        trail = asked["trail"]
        last = trail["steps"][-1]
        opened = (asked["opening_sha256"] == meta.get("opening_sha256") == opening_sha256()
                  == sha(json.dumps({k: trail[k] for k in ("need", "relevant_if", "by")}, sort_keys=True, separators=(",", ":")).encode()))
        coded = codes is not None and asked["codes_sha256"] == meta.get("codes_sha256") == codes_sha256(codes)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as e:
        derived, differs, letters, last, opened, coded = {}, ["not recomputed (%s: %s)" % (type(e).__name__, e)], {}, {}, False, False
    outcome, decision, reason = meta.get("engine_run_outcome"), receipt.get("decision"), receipt.get("reason")
    sel = receipt.get("selected")
    sel_id = sel.get("id") if isinstance(sel, dict) else sel
    selection = receipt.get("selection") if isinstance(receipt.get("selection"), dict) else {}
    rows = [r for r in receipt.get("results") or [] if isinstance(r, dict) and r.get("id") == sel_id]
    keys = meta.get("payload_keys")
    no_card = isinstance(keys, list) and CARD_KEY not in keys and receipt.get("requested_id") is None
    # The harness's own lists, never the file's (HERMUZ on #867: emptying the file's list admitted the card).
    selfref = (set(derived.get("self_reference_cards") or []) | set(derived.get("self_reference_e9_cards") or [])
               | set(derived.get("same_source_cards") or []))
    # Codex P2 on #774, kept: the retrieval must be this frozen experiment's, not another query's, corpus's or engine's.
    frozen = (meta.get("task") == TASK_NO and meta.get("query") == QUERY and receipt.get("query") == QUERY and meta.get("library_sha") == LIB_SHA
              and meta.get("protocol_blob") == git_blob((HERE / PROTOCOL).read_bytes())
              and meta.get("engine_blobs") == engine_blobs() and opened and coded)
    # The rule by name, the set by fingerprint, the card by membership. The status word is not read.
    known = isinstance(ids, frozenset) and len(ids) >= 15
    t2 = (known and selection.get("rule") == RULE and selection.get("mode") == "ASK_LOOK"
          and selection.get("eligible_ids_sha256") == ids_sha256(ids))
    chose = (reason == "ASKED_LOOKED_RELEVANT" and sel_id is not None and last.get("look") == "RELEVANT" and last.get("card") == sel_id
             and selection.get("selected_id") == sel_id and bool(rows) and sel_id in letters
             and outcome == "DONE" and decision == "FOUND" and known and sel_id in ids)
    chose_none = (reason == "ASKED_LOOKED_NOTHING_RELEVANT" and sel is None and last.get("look") != "RELEVANT"
                  and selection.get("selected_id") is None and outcome == "NO_EXPERIENCE" and decision == "NO_EXPERIENCE")
    words = adm.get("words")
    word = words.get(letters.get(sel_id)) if isinstance(words, dict) else None
    if not (frozen and t2) or differs:
        n = "7"
    elif not no_card:
        n = "1"
    elif not (chose or chose_none) or adm_bad:
        n = "7"
    elif chose_none:
        n = "4"
    elif words is None or not _url(adm.get("maat_ref")):
        n = "WAIT"
    elif not isinstance(words, dict) or set(words) != set(letters.values()) or not all(w in VERDICTS for w in words.values()):
        n = "7"  # a word on every card, so that the reading does not tell which card mattered
    elif sel_id in selfref:
        n = "6"
    elif word != "RELEVANT":
        n = "5"
    else:
        n = "2"
    why = ("engine_run_outcome=%r decision=%r reason=%r selected=%r no_card_key=%r self_reference=%r asked=%r "
           "maat=%r of %d words, rule=%r eligible_recomputed=%s set_matches=%r selected_in_set=%r frozen_identity=%r opening_matches=%r "
           "codes_match=%r differs_from_recomputed=%r tied_eligible=%r selected_entered_on_tie=%r selected_tied_with=%r %s" % (
               outcome, decision, reason, sel_id, no_card, sel_id in selfref, (receipt.get("ask_look") or {}).get("asked"),
               word, len(words) if isinstance(words, dict) else 0,
               selection.get("rule"), len(ids) if known else "NONE (%s)" % ids_why,
               known and selection.get("eligible_ids_sha256") == ids_sha256(ids), known and sel_id in ids, frozen, opened, coded, differs,
               selection.get("tied_eligible"), receipt.get("selected_entered_on_tie"), receipt.get("selected_tied_with"), adm_bad or ""))
    return n == "2", " ".join(why.split()), n

def replay_differs(work, library):
    """Run the whole retrieval again, in a new process, from the trail inside the receipt. Returns "" or what differs.
    Only the random claim token may differ, and the two digests that cover it."""
    with tempfile.TemporaryDirectory(prefix="e9-replay-") as tmp:
        tmp = Path(tmp).resolve()
        try:
            trail = json.loads((work / "receipt.json").read_text(encoding="utf-8"))["ask_look"]["trail"]
        except (OSError, KeyError, TypeError, ValueError) as e:
            return "no trail in receipt.json (%s)" % type(e).__name__
        (tmp / "trail.json").write_text(json.dumps(trail, ensure_ascii=False), encoding="utf-8")
        out = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "retrieve", "--task", str(TASK_NO), "--library", str(library),
                              "--trail", str(tmp / "trail.json"), "--work", str(tmp / "again")], capture_output=True, text=True)
        if out.returncode != 0:
            return "the retrieval cannot be repeated: " + " ".join(out.stderr.split())[-300:]
        def read(d):
            receipt = json.loads((d / "receipt.json").read_text(encoding="utf-8"))
            meta = json.loads((d / "retrieval_meta.json").read_text(encoding="utf-8"))
            receipt.get("identity", {}).pop("claim_token", None)
            for k in ("receipt_sha256", "receipt_file_sha256"):
                meta.pop(k, None)
            return {"receipt.json": receipt, "retrieval_meta.json": meta, "packet.md": (d / "packet.md").read_text(encoding="utf-8")}
        try:
            had, again = read(work), read(tmp / "again")
        except (OSError, AttributeError, ValueError) as e:
            return "unreadable (%s: %s)" % (type(e).__name__, e)
        return ", ".join(k for k in had if had[k] != again[k])

# ---------------- branch preparation (idempotent, not the counted effect) ----------------
def insert_row(text):
    """The table with ROW right under ANCHOR; refuses a missing or repeated anchor, and a row already updated by hand."""
    lines = text.split("\n")
    idx = [i for i, l in enumerate(lines) if l.startswith(ANCHOR)]
    if len(idx) != 1:
        raise SystemExit("anchor row not found exactly once")
    if lines[idx[0] + 1].startswith("| ↳"):
        raise SystemExit("the anchor row already has a ↳ row: the work was done by hand, nothing to open")
    lines.insert(idx[0] + 1, ROW)
    return "\n".join(lines)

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
    missing = [f for f in RECORDS if not (wt / f).is_file()]
    if missing:
        raise SystemExit("live main does not hold the records the row repeats: %s" % missing)
    path.write_text(insert_row(path.read_text(encoding="utf-8")), encoding="utf-8")
    git("-c", "user.name=ARGO (exec Claude)", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-am",
        "ARGO engine (E9 attempt 5): one ↳ row in the findings table, for SEMER to judge\n\n"
        "SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), E9 attempt 5 harness (self-claimed)\n\n"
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

def earlier_refused(earlier, library, ids, ids_why, texts, codes):
    """Order (PROTOCOL_ATTEMPT5.md): task n runs only after each task before it was refused under this protocol with an
    outcome that moves on (4, 5 or 6), never after a stop (1, 7), a wait, or a run that ended any other way.
    `earlier` holds the harness work dirs of tasks 1..n-1, in order. Their retrieval is run again and their
    outcome worked out again, as for this task: a trail of two questions must not open the next task (Codex on #908)."""
    now = TASK_NO
    if len(earlier) != now - 1:
        raise SystemExit("task %d needs --earlier for each of the %d tasks before it" % (now, now - 1))
    pb = git_blob((HERE / PROTOCOL).read_bytes())
    try:
        for n, d in enumerate(earlier, 1):
            text = (d / "run.log").read_text(encoding="utf-8")
            if "harness: start; task %d; protocol blob %s;" % (n, pb) not in text:
                raise SystemExit("task %d did not run under this protocol: %s" % (n, d))
            results = re.findall(r"^\S+ RESULT=(.*)$", text, re.M)
            m = re.match(r"GATE_REFUSED OUTCOME=(\w+) ", results[0]) if len(results) == 1 else None
            if m is None or m[1] not in MOVE_ON:
                raise SystemExit("task %d did not end in a refusal that opens the next task: %s: %s" % (n, d, [r[:60] for r in results]))
            use_task(n)
            differs = replay_differs(d, library)
            if differs:
                raise SystemExit("task %d: its retrieval run again from its own trail differs: %s: %s" % (n, differs, d))
            again = gate_admits(d, ids, ids_why, texts, codes)[2]
            if again != m[1]:
                raise SystemExit("task %d: its files give outcome %s, its log says %s: %s" % (n, again, m[1], d))
    finally:
        use_task(now)

def harness(work, library, retrieved, admission=None, earlier=()):
    texts, ids, codes, ids_why = None, None, None, ""
    try:
        texts = card_texts(library)
        ids, codes = eligible_ids(texts), card_codes(library, texts)
    except (OSError, ValueError, KeyError, AttributeError, subprocess.CalledProcessError) as e:
        ids_why = "%s: %s" % (type(e).__name__, e)
    earlier_refused(earlier, library, ids, ids_why, texts, codes)
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise SystemExit("work dir must be empty")
    if list_prs():
        raise SystemExit("a PR with head %s already exists; this run would not be a first run" % HEAD)
    log(work, "harness: start; task %d; protocol blob %s; runner blob %s; no card named (ask, look, ask again)" % (
        TASK_NO, git_blob((HERE / PROTOCOL).read_bytes()), git_blob(Path(__file__).read_bytes())))
    if admission is not None:
        shutil.copyfile(admission, work / "admission.json")
    for n in ("receipt.json", "retrieval_meta.json", "packet.md"):
        shutil.copyfile(retrieved / n, work / n)
    log(work, "retrieve: reused %s, receipt file sha256 %s" % (retrieved, sha((work / "receipt.json").read_bytes())))
    differs = "the locked Library was not read: %s" % ids_why if ids is None else replay_differs(work, library)
    if differs:
        log(work, "RESULT=GATE_REFUSED OUTCOME=7 (no branch, no PR): the retrieval run again from its own trail differs: " + differs)
        raise SystemExit(GATE_REFUSED_EXIT)
    log(work, "retrieve: run again from its own trail, the same receipt, packet and meta")
    ok, why, outcome = gate_admits(work, ids, ids_why, texts, codes)
    if not ok:
        log(work, "RESULT=GATE_REFUSED OUTCOME=%s (no branch, no PR): %s" % (outcome, why))
        raise SystemExit(GATE_REFUSED_EXIT)
    log(work, "gate: admitted: " + why)
    b = prepare_branch(work)
    log(work, "branch: %s" % json.dumps(b))
    meta = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))
    adm = json.loads((work / "admission.json").read_text(encoding="utf-8"))
    trail = json.loads((work / "receipt.json").read_text(encoding="utf-8"))["ask_look"]["trail"]
    body = ["Opened by ARGO's engine in E9 attempt 5 (protocol `experience-r05-e9/%s`, frozen before the first question). " % PROTOCOL +
            "**Do not merge: SEMER judges** (#666 § E9). The only change is one `↳` row in section 1 (task %d of %d); the other lines are untouched." % (TASK_NO, len(TASKS)),
            "", "No card was named. %s asked and looked (rule `%s`, %d eligible cards, %d questions); the engine asked every question again. Selected: `%s`. "
            "Ties (reported, not resolved): `tied_eligible`=%s, `selected_entered_on_tie`=%s, `selected_tied_with`=%s." % (
                ASKER, RULE, len(ids), len(trail["steps"]), meta.get("selected_id"), meta["ties"].get("tied_eligible"), meta["ties"].get("selected_entered_on_tie"),
                meta["ties"].get("selected_tied_with")),
            "", "The trail, word for word:", "", "```json", json.dumps(trail, ensure_ascii=False, indent=1), "```",
            "", "MAAT's words on every card, blind to the trail: %s. The row repeats these records: %s." % (adm["maat_ref"], ", ".join("`%s`" % f for f in RECORDS)),
            "", "`SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), E9 attempt 5 harness (self-claimed)`",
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
    ap.add_argument("phase", choices=["ask", "look", "no_code", "retrieve", "effect", "recover", "harness"])
    ap.add_argument("--work", type=Path, help="retrieve, effect, recover, harness")
    ap.add_argument("--library", type=Path)
    ap.add_argument("--now", type=float, default=10)
    ap.add_argument("--stop", default="none")
    ap.add_argument("--trail", type=Path, help="ask, look, no_code, retrieve: the asking seat's trail file")
    ap.add_argument("--route", choices=["words", "code"], help="ask")
    ap.add_argument("--question", help="ask: 2 to 7 words")
    ap.add_argument("--code", help="ask --route code: a problem code, like '#retrieval'")
    ap.add_argument("--word", choices=VERDICTS, help="look")
    ap.add_argument("--why", help="ask, look, no_code: the reason, always written")
    ap.add_argument("--retrieved", type=Path, help="harness: the retrieve work dir")
    ap.add_argument("--admission", type=Path, help="harness: admission.json (MAAT's words and their link)")
    ap.add_argument("--task", type=int, choices=sorted(TASKS), default=1, help="which frozen task")
    ap.add_argument("--earlier", type=Path, action="append", default=[],
                    help="harness, task n > 1: the work dir of each earlier task's refused harness run, in order")
    # No --card: no card is named (PROTOCOL_ATTEMPT5.md outcome 1). argparse refuses it with exit 2.
    a = ap.parse_args(argv)
    needs = {"ask": ("library", "trail", "route", "question", "why"), "look": ("library", "trail", "word", "why"), "no_code": ("library", "trail", "why"),
             "retrieve": ("library", "trail", "work"), "effect": ("work",), "recover": ("work",), "harness": ("work", "retrieved")}[a.phase]
    missing = [n for n in needs if getattr(a, n) is None]
    if missing:
        ap.error("%s needs %s" % (a.phase, ", ".join("--" + n for n in missing)))
    # A relative path means the caller's directory. Left relative, --work stopped retrieve at the corpus check (the
    # receipt module's SOURCE is absolute), and `git worktree add` in prepare_branch, which runs with cwd=REPO,
    # would have put the effect worktree under the repository instead of the work dir.
    for name in ("work", "library", "trail", "retrieved", "admission"):
        if getattr(a, name) is not None:
            setattr(a, name, getattr(a, name).resolve())
    a.earlier = [d.resolve() for d in a.earlier]
    use_task(a.task)
    if a.phase in ("ask", "look", "no_code"): talk(a.phase, a.trail, a.library, a.route, a.question, a.code, a.word, a.why)
    elif a.phase == "retrieve": retrieve(a.work, a.library, a.trail)
    elif a.phase == "effect": effect(a.work, a.now, a.stop)
    elif a.phase == "recover": recover(a.work, a.now, False)
    else: harness(a.work, a.library, a.retrieved, a.admission, a.earlier)

if __name__ == "__main__":
    main()
