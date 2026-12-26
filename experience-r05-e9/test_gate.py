"""Offline unit check of run_e9.gate_admits for E9 attempt 5 (ARGO). python3 -I experience-r05-e9/test_gate.py -> exit 0.
One line (or more) per outcome of PROTOCOL_ATTEMPT5.md, plus the wiring points of experience-r05-ask-look/ASK_LOOK.md (the
old rule names, another opening, another code map, another set, a card outside the set, under 15), the task order, the
rule-file pins and the row insertion. That the harness obeys the gate, and that it runs the retrieval again from the
trail, is tested by attempt5/offline_e2e.py on the real Library. No Library clone is needed here.
Each gate arm names the OUTCOME NUMBER it must get, not only "refused": a refusal for another cause is a failed arm.
Attempt 4's version of this file is in git history (Research main 8220d1ba)."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_e9 as R
C, D = "card-a", "card-b"
U = "https://github.com/Sangaa/ARGO-Research/pull/742#issuecomment-1"
ADM = {"maat_ref": U}
VB = "VERIFIED_BOUNDED"
IDS = frozenset([C] + ["card-%02d" % i for i in range(14)])  # 15 ids: the bar, exactly
PB = R.git_blob((HERE / R.PROTOCOL).read_bytes())
EB = R.engine_blobs()

# The harness's own card texts. derived_meta and packet_text read these, so self-reference arms change a card, not a list.
TEXTS = {C: b'{"id": "card-a"}', D: b'{"id": "card-b"}'}

CODES = {C: ["#test-oracle"], D: ["#retrieval"]}
def step(card, look, reason="r", route="words", code=None):
    return {"route": route, "question": "q q", "code": code, "why": "w", "card": card, "look": look, "reason": reason if card else None}

def control():
    """A passing attempt-5 retrieval built from the runner's own constants; each refuse arm changes one field. D was looked at
    first and turned down, C second and found relevant."""
    meta = {"task": 1, "engine_run_outcome": "DONE", "query": R.QUERY, "library_sha": R.LIB_SHA, "protocol_blob": PB,
            "engine_blobs": EB, "payload_keys": ["experience_query", "n"], "opening_sha256": R.opening_sha256(), "codes_sha256": R.codes_sha256(CODES)}
    seen = [{"id": C, "score": 9}, {"id": D, "score": 7}]
    receipt = {"decision": "FOUND", "reason": "ASKED_LOOKED_RELEVANT", "query": R.QUERY, "requested_id": None,
               "selected": {"id": C, "score": 9, "status": "SOURCE_ONLY"},
               "results": [{"id": C, "score": 9, "status": "SOURCE_ONLY"}, {"id": D, "score": 7, "status": VB}],
               "selection": {"mode": "ASK_LOOK", "rule": "ASK_LOOK_ASK_AGAIN_T2", "selected_id": C,
                             "eligible_ids_sha256": R.ids_sha256(IDS), "eligible_count": len(IDS), "tied_eligible": []},
               "selected_entered_on_tie": False, "selected_tied_with": [],
               "ask_look": {"trail": {"need": R.QUERY, "relevant_if": R.RELEVANT_IF, "by": R.ASKER, "no_code": None,
                                      "steps": [step(D, "PARTIAL"), step(C, "RELEVANT")]},
                            "opening_sha256": R.opening_sha256(), "codes_sha256": R.codes_sha256(CODES), "asked": 2, "max_asks": 4,
                            "searched": [{"question": "q q", "considered": seen}, {"question": "q q", "considered": seen}]}}
    return meta, receipt, dict(ADM)

def read(receipt, a, **by_card):
    """MAAT's words, written by card here and by letter in the file. A card not named gets NOT_RELEVANT."""
    a["words"] = {l: by_card.get("c" if c == C else "d", "NOT_RELEVANT") for l, c in R.packet_cards(receipt).items()}

def run(meta=None, receipt=None, adm=None, raw_adm=None, write=True, ids=IDS, texts=TEXTS, packet=None, codes=CODES):
    d = Path(tempfile.mkdtemp())
    if write:
        (d / "retrieval_meta.json").write_text(json.dumps(meta))
        (d / "receipt.json").write_text(json.dumps(receipt))
        (d / "packet.md").write_text(packet if packet is not None else R.packet_text(TEXTS if texts is None else texts, receipt))
    if raw_adm is not None:
        (d / "admission.json").write_text(raw_adm)
    elif adm is not None:
        (d / "admission.json").write_text(json.dumps(adm))
    ok, _, n = R.gate_admits(d, ids, "test", texts, codes)
    assert ok == (n == "2"), (ok, n)
    return n

def arm(fn, ids=IDS, texts=TEXTS, packet=None, codes=CODES):
    """One change to a passing retrieval. The derived meta fields are written after the change, as `retrieve` would,
    so a receipt arm is refused for its own cause and not for a stale meta; `stale` below is the arm for that."""
    m, r, a = control()
    read(r, a, c="RELEVANT")
    out = fn(m, r, a)
    return run(dict(R.derived_meta(TEXTS if texts is None else texts, r), **m), r, a if out != "NO_ADM" else None, ids=ids, texts=texts, packet=packet, codes=codes)

def stale(key, value, texts=TEXTS):
    """An otherwise valid reused retrieval with one derived meta field edited."""
    m, r, a = control(); read(r, a, c="RELEVANT")
    return run(dict(dict(m, **R.derived_meta(texts, r)), **{key: value}), r, a, texts=texts)

def drop(key):
    m, r, a = control(); read(r, a, c="RELEVANT")
    full = dict(m, **R.derived_meta(TEXTS, r))
    full.pop(key)
    return run(full, r, a)

def with_text(cid, extra):
    return dict(TEXTS, **{cid: json.dumps({"id": cid, "problem": extra}).encode()})

def nothing(m, r, a):
    """The honest end: four questions, the last card turned down, nothing chosen, no reading."""
    m.update(engine_run_outcome="NO_EXPERIENCE")
    r.update(decision="NO_EXPERIENCE", selected=None, reason="ASKED_LOOKED_NOTHING_RELEVANT")
    r["selection"]["selected_id"] = None
    r["ask_look"]["trail"]["steps"][-1]["look"] = "PARTIAL"
    a.clear()

OUT = frozenset("card-%02d" % i for i in range(15))  # 15 ids, C not among them
FEW = IDS - {"card-00"}                               # C and 13 others

def opening(**kw):
    def fn(m, r, a):
        t = r["ask_look"]["trail"]; t.update(kw)
        r["ask_look"]["opening_sha256"] = R.sha(json.dumps({k: t[k] for k in ("need", "relevant_if", "by")}, sort_keys=True, separators=(",", ":")).encode())
        m["opening_sha256"] = r["ask_look"]["opening_sha256"]
    return fn

checks = [
    ("control: found by asking and looking, MAAT RELEVANT", arm(lambda m, r, a: None), "2"),
    ("control (outcome 3): tie reported, selected card admissible",
     arm(lambda m, r, a: (r["selection"].update(tied_eligible=[D]), r.update(selected_entered_on_tie=True, selected_tied_with=[D]))), "2"),
    ("control: her word on the other card does not matter", arm(lambda m, r, a: read(r, a, c="RELEVANT", d="RELEVANT")), "2"),
    ("control: status VERIFIED_BOUNDED does not matter", arm(lambda m, r, a: (r["selected"].update(status=VB), r["results"][0].update(status=VB))), "2"),
    ("outcome 1: card key in payload", arm(lambda m, r, a: m.update(payload_keys=["experience_card", "experience_query", "n"])), "1"),
    ("outcome 1: requested_id filled", arm(lambda m, r, a: r.update(requested_id=C)), "1"),
    ("outcome 1: payload keys missing", arm(lambda m, r, a: m.pop("payload_keys")), "1"),
    ("rule: attempt 4's rule name", arm(lambda m, r, a: r["selection"].update(rule="FIRST_IN_WINDOW_T2_MULTI_TOKEN")), "7"),
    ("rule: attempt 3's rule name", arm(lambda m, r, a: r["selection"].update(rule="FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN")), "7"),
    ("rule: no rule name", arm(lambda m, r, a: r["selection"].pop("rule")), "7"),
    ("rule: mode AUTO", arm(lambda m, r, a: r["selection"].update(mode="AUTO")), "7"),
    ("rule: reason AUTO_SELECTED", arm(lambda m, r, a: r.update(reason="AUTO_SELECTED")), "7"),
    ("rule: no selection object", arm(lambda m, r, a: r.pop("selection")), "7"),
    ("rule: no ask_look record", run(*(lambda m, r, a: (dict(m, **R.derived_meta(TEXTS, r)), {k: v for k, v in r.items() if k != "ask_look"}, a))(*control())), "7"),
    ("trail: another need", arm(opening(need="another need")), "7"),
    ("trail: another relevant_if", arm(opening(relevant_if="anything")), "7"),
    ("trail: another asking seat", arm(opening(by="ARGO")), "7"),
    ("trail: the text changed, the fingerprint kept", arm(lambda m, r, a: r["ask_look"]["trail"].update(relevant_if="anything")), "7"),
    ("trail: the last look was PARTIAL", arm(lambda m, r, a: r["ask_look"]["trail"]["steps"][-1].update(look="PARTIAL")), "7"),
    ("trail: the last look was at another card", arm(lambda m, r, a: r["ask_look"]["trail"]["steps"][-1].update(card=D)), "7"),
    ("trail: no steps", arm(lambda m, r, a: r["ask_look"]["trail"].update(steps=[])), "7"),
    ("codes: receipt made with another map", arm(lambda m, r, a: r["ask_look"].update(codes_sha256="0" * 64)), "7"),
    ("codes: the locked map says otherwise", arm(lambda m, r, a: None, codes={C: ["#retrieval"], D: ["#retrieval"]}), "7"),
    ("codes: the harness could not read the map", arm(lambda m, r, a: None, codes=None), "7"),
    ("set: receipt made with another set", arm(lambda m, r, a: r["selection"].update(eligible_ids_sha256="0" * 64)), "7"),
    ("set: receipt carries no set fingerprint", arm(lambda m, r, a: r["selection"].pop("eligible_ids_sha256")), "7"),
    ("set: selected card outside the set", arm(lambda m, r, a: r["selection"].update(eligible_ids_sha256=R.ids_sha256(OUT)), ids=OUT), "7"),
    ("set: 14 eligible cards, under the bar", arm(lambda m, r, a: r["selection"].update(eligible_ids_sha256=R.ids_sha256(FEW)), ids=FEW), "7"),
    ("set: the harness could not recompute it", arm(lambda m, r, a: None, ids=None), "7"),
    ("selection.selected_id differs from selected", arm(lambda m, r, a: r["selection"].update(selected_id=D)), "7"),
    ("selected card not in results", arm(lambda m, r, a: r.update(results=r["results"][1:])), "7"),
    ("engine outcome not DONE", arm(lambda m, r, a: m.update(engine_run_outcome="FAILED")), "7"),
    ("outcome 4: nothing relevant, and no reading is needed", arm(nothing), "4"),
    ("outcome 4: nothing chosen, yet the last look was RELEVANT", arm(lambda m, r, a: (nothing(m, r, a), r["ask_look"]["trail"]["steps"][-1].update(look="RELEVANT"))), "7"),
    ("outcome 4: DONE but decision NO_EXPERIENCE", arm(lambda m, r, a: r.update(decision="NO_EXPERIENCE")), "7"),
    ("outcome 5: MAAT PARTIAL", arm(lambda m, r, a: read(r, a, c="PARTIAL")), "5"),
    ("outcome 5: MAAT NOT_RELEVANT on it, RELEVANT on the other", arm(lambda m, r, a: read(r, a, d="RELEVANT")), "5"),
    ("WAIT: no words", arm(lambda m, r, a: a.pop("words")), "WAIT"),
    ("WAIT: words not linked", arm(lambda m, r, a: a.pop("maat_ref")), "WAIT"),
    ("WAIT: no admission file", arm(lambda m, r, a: "NO_ADM"), "WAIT"),
    ("words: one card has none", arm(lambda m, r, a: a["words"].pop({c: l for l, c in R.packet_cards(r).items()}[D])), "7"),
    ("words: a letter that is not in the packet", arm(lambda m, r, a: a["words"].update(Z="PARTIAL")), "7"),
    ("words: a word that is not hers", arm(lambda m, r, a: read(r, a, c="RELEVANT", d="yes")), "7"),
    ("words: a list", arm(lambda m, r, a: a.update(words=["RELEVANT", "RELEVANT"])), "7"),
    ("outcome 6: selected card quotes the need", arm(lambda m, r, a: None, texts=with_text(C, "we asked: " + R.QUERY)), "6"),
    ("outcome 6: selected card names E9", arm(lambda m, r, a: None, texts=with_text(C, "seen in E9")), "6"),
    ("outcome 6: selected card is about the task's own records", arm(lambda m, r, a: None, texts=with_text(C, "session_receipt_review")), "6"),
    ("outcome 6 control: another card self-referencing", arm(lambda m, r, a: None, texts=with_text(D, "seen in E9")), "2"),
    ("outcome 7: unknown decision", arm(lambda m, r, a: r.update(decision="MAYBE")), "7"),
    ("outcome 7: retrieval files missing", run(write=False, adm=ADM), "7"),
    ("outcome 7: admission not JSON", (lambda m, r, a: run(dict(m, **R.derived_meta(TEXTS, r)), r, raw_adm="{nope"))(*control()), "7"),
    ("outcome 7: another query (meta)", arm(lambda m, r, a: m.update(query="other")), "7"),
    ("outcome 7: another query (receipt)", arm(lambda m, r, a: r.update(query="other")), "7"),
    ("outcome 7: another task's retrieval", arm(lambda m, r, a: m.update(task=2)), "7"),
    ("outcome 7: another Library SHA", arm(lambda m, r, a: m.update(library_sha="other")), "7"),
    ("outcome 7: another protocol blob", arm(lambda m, r, a: m.update(protocol_blob="0" * 40)), "7"),
    ("outcome 7: another engine file blob", arm(lambda m, r, a: m.update(engine_blobs=dict(EB, **{"runtime.py": "x:0"}))), "7"),
    # A stop cause wins over a cause that moves on (MAAT and Codex on #867).
    ("stop wins: PARTIAL and another protocol blob", arm(lambda m, r, a: (read(r, a, c="PARTIAL"), m.update(protocol_blob="0" * 40))), "7"),
    ("stop wins: nothing found, from another set", arm(lambda m, r, a: (nothing(m, r, a), r["selection"].update(eligible_ids_sha256="0" * 64))), "7"),
    ("stop wins: PARTIAL and a card key in the payload", arm(lambda m, r, a: (read(r, a, c="PARTIAL"), m.update(payload_keys=["experience_card", "n"]))), "1"),
    # The reused file's derived fields are recomputed (HERMUZ on #867).
    ("reuse: list emptied, the card quotes the need", stale("self_reference_cards", [], with_text(C, R.QUERY)), "7"),
    ("reuse: list emptied, the card names E9", stale("self_reference_e9_cards", [], with_text(C, "seen in E9")), "7"),
    ("reuse: list emptied, the card is the task's own record", stale("same_source_cards", [], with_text(C, "session_receipt_review")), "7"),
    ("reuse: a list the file does not carry", drop("same_source_cards"), "7"),
    ("reuse: another selected_id in the meta", stale("selected_id", D), "7"),
    ("reuse: another receipt digest in the meta", stale("receipt_sha256", "0" * 64), "7"),
    ("reuse: ties edited in the meta", stale("ties", {}), "7"),
    ("reuse: the packet is not this retrieval's", arm(lambda m, r, a: None, packet="another packet"), "7"),
    ("reuse: the harness holds no card texts", arm(lambda m, r, a: None, texts=None), "7"),
]
# The packet: every card seen, in an order that says nothing, and nothing that tells the choice or who is eligible.
m, r, a = control()
marked = {C: json.dumps({"id": C, "title": "T-c", "author": "AUTH", "status": "VERIFIED_BOUNDED", "verifier": "VERDICT=CONFIRMED_BOUNDED SEAT=X",
                         "failure": "it was VERDICT=CONFIRMED_BOUNDED and source_only"}).encode(), D: b'{"id": "card-b", "title": "T-d"}'}
text = R.packet_text(marked, r)
r2 = json.loads(json.dumps(r)); r2["ask_look"]["trail"]["steps"] = [step(C, "PARTIAL"), step(D, "RELEVANT")]; r2["selected"] = {"id": D}
checks += [
    ("packet: both cards, the need and relevant_if", all(x in text for x in ("T-c", "T-d", R.QUERY, R.RELEVANT_IF)), True),
    ("packet: no id, author, status, verdict or question", [x for x in (C, D, "AUTH", "BOUNDED", "source_only", "SEAT=", "q q") if x in text], []),
    ("packet: the same whatever was chosen and looked at", R.packet_text(marked, r2) == text, True),
]
# Self-reference pattern: names E9 / the runner / the engine folder / a protocol file; not a hex run containing "e9".
pat = R.SELFREF_RE
checks += [
    ("self-ref pattern: 'E9 attempt 3' matches", bool(pat.search("e9 attempt 3")), True),
    ("self-ref pattern: 'experience-r05-auto-select' matches", bool(pat.search("see experience-r05-auto-select/")), True),
    ("self-ref pattern: hex 'ae9f01' does not match", bool(pat.search("blob ae9f01 and 1e9")), False),
]
# The engine is laid from ENGINE_DIRS, ask-look last; runtime.py stays auto-select's.
ef = R.engine_files()
checks += [
    ("engine layout: runtime.py from experience-r05-auto-select", ef["runtime.py"][0].parent.name == "experience-r05-auto-select", True),
    ("engine layout: library_search_receipt.py from experience-r05-ask-look", ef["library_search_receipt.py"][0].parent.name == "experience-r05-ask-look", True),
]
def raises(fn, *a):
    try:
        fn(*a)
    except (SystemExit, ValueError) as e:
        return str(e) or "raised"
    return None

# The rule files at their pins load and tier a card; one byte off a pin is refused by name.
tier = R.rule_tier()
rec = 'VERDICT=CONFIRMED_BOUNDED SEAT=HERMUZ WITNESS=https://github.com/Sangaa/ARGO-Research/pull/1 SCOPE="x"'
good = dict(R.RULE_BLOBS)
R.RULE_BLOBS = dict(good, **{"hermuz-e9-eligibility-rule/pool_v3.py": "0" * 40})
off_pin = raises(R.rule_tier)
R.RULE_BLOBS = good
def corpus(n, **extra):
    return {"c%02d" % i: json.dumps(dict({"id": "c%02d" % i, "author": "ARGO", "verifier": rec}, **extra)).encode() for i in range(n)}
checks += [
    ("rule: tier T2 for a non-author record", tier({"id": "x", "author": "ARGO", "verifier": rec}) == "T2", True),
    ("rule: not T2 for the author's own record", tier({"id": "x", "author": "HERMUZ", "verifier": rec}) == "T2", False),
    ("rule: a file off its pin is refused by name", "pool_v3.py" in (off_pin or ""), True),
    ("set: 14 eligible cards refused, naming the bar", "the bar is 15" in (raises(R.eligible_ids, corpus(14)) or ""), True),
    ("set: 15 eligible cards that are not the lock refused", "not the locked set" in (raises(R.eligible_ids, corpus(15)) or ""), True),
    ("set: self-referencing cards do not count", "only 0 eligible" in (raises(R.eligible_ids, corpus(15, problem="seen in run_e9.py")) or ""), True),
    ("set: no --library refused", "--library" in (raises(R.card_texts, None) or ""), True),
]
lock = R.LOCK_IDS_SHA256
R.LOCK_IDS_SHA256 = R.ids_sha256("c%02d" % i for i in range(15))
checks.append(("set control: 15 eligible cards that are the lock admitted", len(R.eligible_ids(corpus(15))) == 15, True))
R.LOCK_IDS_SHA256 = lock

# The three tasks: each row goes in once, under its own anchor, with the table's column count, and nothing else moves.
table = (R.REPO / R.TABLE).read_text(encoding="utf-8")
for n in sorted(R.TASKS):
    R.use_task(n)
    new = R.insert_row(table)
    old_l, new_l = table.split("\n"), new.split("\n")
    at = [i for i, l in enumerate(new_l) if l == R.ROW]
    checks += [
        ("task %d: one row, right under its anchor, rest unchanged" % n,
         len(at) == 1 and new_l[at[0] - 1].startswith(R.ANCHOR) and new_l[:at[0]] + new_l[at[0] + 1:] == old_l, True),
        ("task %d: row has the table's six columns" % n, R.ROW.count("|") == 7, True),
        ("task %d: records are in the repository" % n, all((R.REPO / f).is_file() for f in R.RECORDS), True),
        ("task %d: refuses when the ↳ row is already there" % n, "by hand" in (raises(R.insert_row, new) or ""), True),
        ("task %d: its own tool name is same-source" % n, bool(R.SAME_SOURCE_RE.search(R.ANCHOR.lower())), True),
    ]
R.use_task(1)

# The openings: different, none of them a question the loop could ask, and none quotes a record's own tool name.
R_open = [(t["need"], t["relevant_if"]) for t in R.TASKS.values()]
checks.append(("openings: three different ones", len(set(R_open)), 3))
for n in sorted(R.TASKS):
    R.use_task(n)
    checks.append(("task %d: the opening does not name its own tool" % n, bool(R.SAME_SOURCE_RE.search((R.QUERY + R.RELEVANT_IF).lower())), False))
R.use_task(1)

# Order: task 2 needs task 1's refused run, and task 1's files must give the outcome its log says.
def refused_run(fn=lambda m, r, a: read(r, a, c="PARTIAL"), task=1, pb=PB, result="GATE_REFUSED OUTCOME=5", more=""):
    d = Path(tempfile.mkdtemp())
    R.use_task(1)
    m, r, a = control(); read(r, a, c="RELEVANT"); fn(m, r, a)
    (d / "receipt.json").write_text(json.dumps(r)); (d / "packet.md").write_text(R.packet_text(TEXTS, r))
    (d / "retrieval_meta.json").write_text(json.dumps(dict(R.derived_meta(TEXTS, r), **m)))
    if a:
        (d / "admission.json").write_text(json.dumps(a))
    (d / "run.log").write_text("T harness: start; task %d; protocol blob %s; runner blob x\nT RESULT=%s (no branch, no PR): x\n%s" % (task, pb, result, more))
    return d
replayed = []
def replay(d, library, says=""):
    """No Library here: a stand-in that records which task it was asked about. The real one runs in attempt5/offline_e2e.py."""
    replayed.append(R.TASK_NO); return says
R.replay_differs = replay
def opens(*a, **kw):
    d = refused_run(*a, **kw)
    R.use_task(2)
    why = raises(R.earlier_refused, [d], None, IDS, "", TEXTS, CODES)
    assert R.TASK_NO == 2, "the check must leave the task as it was"
    return why is None
checks += [
    ("order: opens after outcome 5", opens(), True),
    ("order: opens after outcome 4, with no reading", opens(nothing, result="GATE_REFUSED OUTCOME=4"), True),
    ("order: closed after outcome 7", opens(result="GATE_REFUSED OUTCOME=7"), False),
    ("order: closed after outcome 1", opens(result="GATE_REFUSED OUTCOME=1"), False),
    ("order: closed after WAIT", opens(lambda m, r, a: a.clear(), result="GATE_REFUSED OUTCOME=WAIT"), False),
    ("order: closed after a refusal with no number", opens(result="GATE_REFUSED"), False),
    ("order: closed after outcome 45", opens(result="GATE_REFUSED OUTCOME=45"), False),
    ("order: closed when the log holds a second result", opens(more="T RESULT=FAILED\n"), False),
    ("order: closed when task 1 was admitted", opens(result="ONE_EFFECT"), False),
    ("order: closed when the files say RELEVANT and the log says 5", opens(lambda m, r, a: None), False),
    ("order: closed when the files say 5 and the log says 4", opens(result="GATE_REFUSED OUTCOME=4"), False),
    ("order: closed when MAAT's words are gone", opens(lambda m, r, a: a.clear()), False),
    ("order: another task's run passed as task 1", opens(task=2), False),
    ("order: task 1 run under another protocol", opens(pb="0" * 40), False),
]
checks.append(("order: the earlier retrieval is run again, as its own task", set(replayed), {1}))
R.replay_differs = lambda d, library: replay(d, library, "receipt.json")
checks.append(("order: closed when the earlier retrieval cannot be repeated", opens(), False))
R.use_task(2)
checks.append(("order: task 2 without task 1", raises(R.earlier_refused, [], None, IDS, "", TEXTS, CODES) is None, False))
R.use_task(1)
checks.append(("order: task 1 needs nothing before it", raises(R.earlier_refused, [], None, IDS, "", TEXTS, CODES) is None, True))
# No --card: no card is named. argparse refuses an unknown option with exit 2.
p = subprocess.run([sys.executable, "-I", str(HERE / "run_e9.py"), "retrieve", "--work", tempfile.mkdtemp(),
                    "--card", "some-card"], capture_output=True, text=True)
checks.append(("outcome 1: --card is refused at the command line", p.returncode == 2 and "--card" in p.stderr, True))
# Relative paths: main() must resolve them before dispatch. A step without its reason, or a run without its files, is refused there.
seen, cwd = [], Path.cwd().resolve()
R.retrieve = R.harness = R.talk = lambda *a: seen.append(a)
R.main(["retrieve", "--work", "rel-w", "--library", "rel-l", "--trail", "rel-t"])
R.main(["harness", "--work", "rel-w", "--retrieved", "rel-r", "--admission", "rel-a.json"])
R.main(["ask", "--library", "rel-l", "--trail", "rel-t", "--route", "words", "--question", "q q", "--why", "w"])
checks.append(("relative paths reach every phase as absolute", seen == [
    (cwd / "rel-w", cwd / "rel-l", cwd / "rel-t"), (cwd / "rel-w", None, cwd / "rel-r", cwd / "rel-a.json", []),
    ("ask", cwd / "rel-t", cwd / "rel-l", "words", "q q", None, None, "w")], True))
import contextlib, io
for name, argv in (("ask without a reason", ["ask", "--library", "l", "--trail", "t", "--route", "words", "--question", "q q"]),
                   ("look without a word", ["look", "--library", "l", "--trail", "t", "--why", "w"]), ("harness without a retrieval", ["harness", "--work", "w"]),
                   ("retrieve without a trail", ["retrieve", "--work", "w", "--library", "l"])):
    with contextlib.redirect_stderr(io.StringIO()):
        checks.append(("command line: %s is refused" % name, raises(R.main, argv), "2"))
bad = [n for n, got, want in checks if got != want]
for n, got, want in checks:
    print("%-74s %s" % (n, "ok" if got == want else "BAD got=%s" % got))
print("RESULT=%s (%d checks)" % ("PASS" if not bad else "FAIL", len(checks)))
sys.exit(1 if bad else 0)
