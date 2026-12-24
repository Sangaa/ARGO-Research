"""Offline unit check of run_e9.gate_admits for E9 attempt 4 (ARGO). python3 -I experience-r05-e9/test_gate.py -> exit 0.
One line (or more) per outcome of PROTOCOL_ATTEMPT4.md, plus the T2 wiring points of experience-r05-t2-select/T2_SELECT.md
(the old rule name, another set, a card outside the set, under 15), the task order, the rule-file pins and the row
insertion. HERMUZ's wiring_review_probe.py tests that the harness obeys the gate (card
a-gate-function-test-cannot-see-the-exit-that-obeys-it-20261221); this tests the functions. The harness's own earlier
exits on a protocol-blob or engine-blob mismatch are not exercised here. No Library clone is needed, so the live
recomputation of the locked set is not tested here either: `retrieve` and `harness` refuse when it differs.
Each gate arm names the OUTCOME NUMBER it must get, not only "refused": a refusal for another cause is a failed arm.
Attempt 3's version of this file is in git history (Research main 7576a600)."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_e9 as R
C, D = "card-a", "card-b"
U = "https://github.com/Sangaa/ARGO-Research/pull/742#issuecomment-1"
ADM = {"maat_verdict": "RELEVANT", "maat_ref": U}
VB = "VERIFIED_BOUNDED"
IDS = frozenset([C] + ["card-%02d" % i for i in range(14)])  # 15 ids: the bar, exactly
PB = R.git_blob((HERE / R.PROTOCOL).read_bytes())
EB = R.engine_blobs()

# The harness's own card texts. derived_meta and packet_text read these, so self-reference arms change a card, not a list.
TEXTS = {C: b'{"id": "card-a"}', D: b'{"id": "card-b"}'}

def control():
    """A passing attempt-4 retrieval built from the runner's own constants; each refuse arm changes one field."""
    meta = {"task": 1, "engine_run_outcome": "DONE", "query": R.QUERY, "library_sha": R.LIB_SHA, "protocol_blob": PB,
            "engine_blobs": EB, "payload_keys": ["experience_query", "n"]}
    receipt = {"decision": "FOUND", "reason": "AUTO_SELECTED", "query": R.QUERY, "requested_id": None,
               "selected": {"id": C, "score": 9, "status": "SOURCE_ONLY"},
               "results": [{"id": C, "score": 9, "status": "SOURCE_ONLY"}, {"id": D, "score": 7, "status": VB}],
               "selection": {"mode": "AUTO", "rule": "FIRST_IN_WINDOW_T2_MULTI_TOKEN", "selected_id": C,
                             "eligible_ids_sha256": R.ids_sha256(IDS), "eligible_count": len(IDS),
                             "tied_eligible": []},
               "selected_entered_on_tie": False, "selected_tied_with": []}
    return meta, receipt, dict(ADM)

def run(meta=None, receipt=None, adm=None, raw_adm=None, write=True, ids=IDS, texts=TEXTS, packet=None):
    d = Path(tempfile.mkdtemp())
    if write:
        (d / "retrieval_meta.json").write_text(json.dumps(meta))
        (d / "receipt.json").write_text(json.dumps(receipt))
        (d / "packet.md").write_text(packet if packet is not None else R.packet_text(TEXTS if texts is None else texts, receipt))
    if raw_adm is not None:
        (d / "admission.json").write_text(raw_adm)
    elif adm is not None:
        (d / "admission.json").write_text(json.dumps(adm))
    ok, _, n = R.gate_admits(d, ids, "test", texts)
    assert ok == (n == "2"), (ok, n)
    return n

def arm(fn, ids=IDS, texts=TEXTS, packet=None):
    """One change to a passing retrieval. The derived meta fields are written after the change, as `retrieve` would,
    so a receipt arm is refused for its own cause and not for a stale meta; `stale` below is the arm for that."""
    m, r, a = control()
    out = fn(m, r, a)
    return run(dict(R.derived_meta(TEXTS if texts is None else texts, r), **m), r, a if out != "NO_ADM" else None, ids=ids, texts=texts, packet=packet)

def stale(key, value, texts=TEXTS):
    """An otherwise valid reused retrieval with one derived meta field edited."""
    m, r, a = control()
    return run(dict(dict(m, **R.derived_meta(texts, r)), **{key: value}), r, a, texts=texts)

def drop(key):
    m, r, a = control()
    full = dict(m, **R.derived_meta(TEXTS, r))
    full.pop(key)
    return run(full, r, a)

def with_text(cid, extra):
    return dict(TEXTS, **{cid: json.dumps({"id": cid, "problem": extra}).encode()})

def no_card_rows(m, r, a):
    r.update(decision="NO_EXPERIENCE", selected=None)
    r["selection"]["selected_id"] = None
    a.update(maat_verdict="NO_SELECTION")

OUT = frozenset("card-%02d" % i for i in range(15))  # 15 ids, C not among them
FEW = IDS - {"card-00"}                               # C and 13 others

checks = [
    ("control: AUTO_SELECTED under T2, status SOURCE_ONLY, MAAT RELEVANT", arm(lambda m, r, a: None), "2"),
    ("control (outcome 3): tie reported, selected card admissible",
     arm(lambda m, r, a: (r["selection"].update(tied_eligible=[D]), r.update(selected_entered_on_tie=True, selected_tied_with=[D]))), "2"),
    ("outcome 1: card key in payload", arm(lambda m, r, a: m.update(payload_keys=["experience_card", "experience_query", "n"])), "1"),
    ("outcome 1: requested_id filled", arm(lambda m, r, a: r.update(requested_id=C)), "1"),
    ("outcome 1: payload keys missing", arm(lambda m, r, a: m.pop("payload_keys")), "1"),
    ("outcome 1: named-mode reason SELECTED", arm(lambda m, r, a: r.update(reason="SELECTED")), "7"),
    ("outcome 1: no selection object (named mode)", arm(lambda m, r, a: r.pop("selection")), "7"),
    ("outcome 1: selection mode not AUTO", arm(lambda m, r, a: r["selection"].update(mode="NAMED")), "7"),
    ("selection.selected_id differs from selected", arm(lambda m, r, a: r["selection"].update(selected_id=D)), "7"),
    ("T2: receipt under the OLD status rule name, all else passing",
     arm(lambda m, r, a: r["selection"].update(rule="FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN")), "7"),
    ("T2: a real attempt-3 receipt (old rule, VERIFIED_BOUNDED, no set fields)",
     arm(lambda m, r, a: (r["selection"].update(rule="FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN"),
                          r["selection"].pop("eligible_ids_sha256"), r["selection"].pop("eligible_count"),
                          r["selected"].update(status=VB), r["results"][0].update(status=VB))), "7"),
    ("T2: no rule name", arm(lambda m, r, a: r["selection"].pop("rule")), "7"),
    ("T2: receipt made with another set", arm(lambda m, r, a: r["selection"].update(eligible_ids_sha256="0" * 64)), "7"),
    ("T2: receipt carries no set fingerprint", arm(lambda m, r, a: r["selection"].pop("eligible_ids_sha256")), "7"),
    ("T2: selected card outside the set", arm(lambda m, r, a: r["selection"].update(eligible_ids_sha256=R.ids_sha256(OUT)), ids=OUT), "7"),
    ("T2: 14 eligible cards, under the bar", arm(lambda m, r, a: r["selection"].update(eligible_ids_sha256=R.ids_sha256(FEW)), ids=FEW), "7"),
    ("T2: the harness could not recompute the set", arm(lambda m, r, a: None, ids=None), "7"),
    ("T2: status VERIFIED_BOUNDED does not matter", arm(lambda m, r, a: (r["selected"].update(status=VB), r["results"][0].update(status=VB))), "2"),
    ("outcome 2: selected card not in results", arm(lambda m, r, a: r.update(results=r["results"][1:])), "7"),
    ("outcome 2: engine outcome not DONE", arm(lambda m, r, a: m.update(engine_run_outcome="FAILED")), "7"),
    ("outcome 4: NO_ELIGIBLE_CANDIDATE", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="NO_ELIGIBLE_CANDIDATE"), m.update(engine_run_outcome="NO_EXPERIENCE"))), "4"),
    ("outcome 4: NO_CANDIDATES", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="NO_CANDIDATES", results=[]), m.update(engine_run_outcome="NO_EXPERIENCE"))), "4"),
    ("outcome 4: DONE but decision NO_EXPERIENCE", arm(lambda m, r, a: r.update(decision="NO_EXPERIENCE")), "7"),
    ("outcome 5: MAAT PARTIAL", arm(lambda m, r, a: a.update(maat_verdict="PARTIAL")), "5"),
    ("outcome 5: MAAT NOT_RELEVANT", arm(lambda m, r, a: a.update(maat_verdict="NOT_RELEVANT")), "5"),
    ("outcome 5: MAAT did not answer (no verdict)", arm(lambda m, r, a: a.pop("maat_verdict")), "WAIT"),
    ("outcome 5: MAAT verdict not linked", arm(lambda m, r, a: a.pop("maat_ref")), "WAIT"),
    ("outcome 5: no admission file", arm(lambda m, r, a: "NO_ADM"), "WAIT"),
    ("outcome 6: selected card quotes the query", arm(lambda m, r, a: None, texts=with_text(C, "we asked: " + R.QUERY)), "6"),
    ("outcome 6: selected card names E9", arm(lambda m, r, a: None, texts=with_text(C, "seen in E9")), "6"),
    ("outcome 6: selected card is about the task's own records", arm(lambda m, r, a: None, texts=with_text(C, "session_experience_applicability")), "6"),
    ("outcome 6 control: another card self-referencing", arm(lambda m, r, a: None, texts=with_text(D, "seen in E9")), "2"),
    ("outcome 7: SEARCH_FAILED", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="SEARCH_FAILED", decision="SEARCH_FAILED"), m.update(engine_run_outcome="SEARCH_FAILED"))), "7"),
    ("outcome 7: unknown word", arm(lambda m, r, a: r.update(decision="MAYBE")), "7"),
    ("outcome 7: retrieval files missing", run(write=False, adm=ADM), "7"),
    ("outcome 7: admission not JSON", (lambda m, r, a: run(dict(m, **R.derived_meta(TEXTS, r)), r, raw_adm="{nope"))(*control()), "7"),
    ("outcome 7: another query (meta)", arm(lambda m, r, a: m.update(query="other")), "7"),
    ("outcome 7: another query (receipt)", arm(lambda m, r, a: r.update(query="other")), "7"),
    ("outcome 7: another task's retrieval", arm(lambda m, r, a: m.update(task=2)), "7"),
    ("outcome 7: another Library SHA", arm(lambda m, r, a: m.update(library_sha="other")), "7"),
    ("outcome 7: another protocol blob", arm(lambda m, r, a: m.update(protocol_blob="0" * 40)), "7"),
    ("outcome 7: another engine file blob", arm(lambda m, r, a: m.update(engine_blobs=dict(EB, **{"runtime.py": "x:0"}))), "7"),
    # Which refusal it was (MAAT and Codex on #867). A stop cause wins over a cause that moves on.
    ("outcome 5: MAAT's word is a placeholder", arm(lambda m, r, a: a.update(maat_verdict="PENDING")), "7"),
    ("outcome 5: MAAT's word is not hers ('yes')", arm(lambda m, r, a: a.update(maat_verdict="yes")), "7"),
    ("outcome 5: NO_SELECTION while a card is selected", arm(lambda m, r, a: a.update(maat_verdict="NO_SELECTION")), "7"),
    ("outcome 4: RELEVANT while no card is selected", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="NO_ELIGIBLE_CANDIDATE"), m.update(engine_run_outcome="NO_EXPERIENCE"), a.update(maat_verdict="RELEVANT"))), "7"),
    ("outcome 4: MAAT has not answered", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="NO_ELIGIBLE_CANDIDATE"), m.update(engine_run_outcome="NO_EXPERIENCE"), a.pop("maat_verdict"))), "WAIT"),
    ("stop wins: PARTIAL and another protocol blob", arm(lambda m, r, a: (a.update(maat_verdict="PARTIAL"), m.update(protocol_blob="0" * 40))), "7"),
    ("stop wins: no card selected, from another set", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="NO_ELIGIBLE_CANDIDATE"), m.update(engine_run_outcome="NO_EXPERIENCE"), r["selection"].update(eligible_ids_sha256="0" * 64))), "7"),
    ("stop wins: PARTIAL and a card key in the payload", arm(lambda m, r, a: (a.update(maat_verdict="PARTIAL"), m.update(payload_keys=["experience_card", "n"]))), "1"),
    # The reused file's derived fields are recomputed (HERMUZ on #867).
    ("reuse: list emptied, the card quotes the query", stale("self_reference_cards", [], with_text(C, R.QUERY)), "7"),
    ("reuse: list emptied, the card names E9", stale("self_reference_e9_cards", [], with_text(C, "seen in E9")), "7"),
    ("reuse: list emptied, the card is the task's own record", stale("same_source_cards", [], with_text(C, "session_experience_applicability")), "7"),
    ("reuse: a list the file does not carry", drop("same_source_cards"), "7"),
    ("reuse: another selected_id in the meta", stale("selected_id", D), "7"),
    ("reuse: another receipt digest in the meta", stale("receipt_sha256", "0" * 64), "7"),
    ("reuse: ties edited in the meta", stale("ties", {}), "7"),
    ("reuse: the packet is not this retrieval's", arm(lambda m, r, a: None, packet="another packet"), "7"),
    ("reuse: the harness holds no card texts", arm(lambda m, r, a: None, texts=None), "7"),
]
# Self-reference pattern: names E9 / the runner / the engine folder / a protocol file; not a hex run containing "e9".
pat = R.SELFREF_RE
checks += [
    ("self-ref pattern: 'E9 attempt 3' matches", bool(pat.search("e9 attempt 3")), True),
    ("self-ref pattern: 'experience-r05-auto-select' matches", bool(pat.search("see experience-r05-auto-select/")), True),
    ("self-ref pattern: hex 'ae9f01' does not match", bool(pat.search("blob ae9f01 and 1e9")), False),
]
# The engine is laid from the four folders, t2-select last; runtime.py stays auto-select's.
ef = R.engine_files()
checks += [
    ("engine layout: runtime.py from experience-r05-auto-select", ef["runtime.py"][0].parent.name == "experience-r05-auto-select", True),
    ("engine layout: library_search_receipt.py from experience-r05-t2-select", ef["library_search_receipt.py"][0].parent.name == "experience-r05-t2-select", True),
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

# Order: task 2 needs task 1's refused run, with MAAT's verdict in it.
def refused_run(task=1, pb=PB, result="GATE_REFUSED OUTCOME=5", verdict="PARTIAL", ref=U, more=""):
    d = Path(tempfile.mkdtemp())
    (d / "run.log").write_text("T harness: start; task %d; protocol blob %s; runner blob x\nT RESULT=%s (no branch, no PR): x\n%s" % (task, pb, result, more))
    (d / "admission.json").write_text(json.dumps({k: v for k, v in (("maat_verdict", verdict), ("maat_ref", ref)) if v is not None}))
    return d
R.use_task(2)
def opens(**kw):
    return raises(R.earlier_refused, [refused_run(**kw)]) is None
checks += [
    ("order: opens after outcome 5, PARTIAL", opens(), True),
    ("order: opens after outcome 5, NOT_RELEVANT", opens(verdict="NOT_RELEVANT"), True),
    ("order: opens after outcome 4, NO_SELECTION", opens(result="GATE_REFUSED OUTCOME=4", verdict="NO_SELECTION"), True),
    ("order: opens after outcome 6, RELEVANT", opens(result="GATE_REFUSED OUTCOME=6", verdict="RELEVANT"), True),
    ("order: closed after outcome 7", opens(result="GATE_REFUSED OUTCOME=7"), False),
    ("order: closed after outcome 1", opens(result="GATE_REFUSED OUTCOME=1"), False),
    ("order: closed after WAIT", opens(result="GATE_REFUSED OUTCOME=WAIT"), False),
    ("order: closed after a refusal with no number", opens(result="GATE_REFUSED"), False),
    ("order: closed after outcome 45", opens(result="GATE_REFUSED OUTCOME=45"), False),
    ("order: closed when the log holds a second result", opens(more="T RESULT=FAILED\n"), False),
    ("order: closed on a placeholder word", opens(verdict="PENDING"), False),
    ("order: closed when the word does not fit the outcome", opens(verdict="RELEVANT"), False),
    ("order: task 2 without task 1", raises(R.earlier_refused, []) is None, False),
    ("order: task 1 not refused", opens(result="ONE_EFFECT"), False),
    ("order: task 1 refused before MAAT answered", opens(verdict=None), False),
    ("order: MAAT's word not linked", opens(ref=None), False),
    ("order: another task's run passed as task 1", opens(task=2), False),
    ("order: task 1 run under another protocol", opens(pb="0" * 40), False),
]
R.use_task(1)
checks.append(("order: task 1 needs nothing before it", raises(R.earlier_refused, []) is None, True))
# No --card: no card is named. argparse refuses an unknown option with exit 2.
p = subprocess.run([sys.executable, "-I", str(HERE / "run_e9.py"), "retrieve", "--work", tempfile.mkdtemp(),
                    "--card", "some-card"], capture_output=True, text=True)
checks.append(("outcome 1: --card is refused at the command line", p.returncode == 2 and "--card" in p.stderr, True))
# Relative paths: main() must resolve them before dispatch, for retrieve and for harness.
seen = []
R.retrieve = lambda *a: seen.append(a)
R.harness = lambda *a: seen.append(a)
R.main(["retrieve", "--work", "rel-w", "--library", "rel-l"])
R.main(["harness", "--work", "rel-w", "--retrieved", "rel-r", "--admission", "rel-a.json"])
want_paths = [(Path.cwd().resolve() / "rel-w", Path.cwd().resolve() / "rel-l"),
              (Path.cwd().resolve() / "rel-w", None, Path.cwd().resolve() / "rel-r", Path.cwd().resolve() / "rel-a.json", [])]
checks.append(("relative paths reach retrieve and harness as absolute", seen == want_paths, True))
bad = [n for n, got, want in checks if got != want]
for n, got, want in checks:
    print("%-74s %s" % (n, "ok" if got == want else "BAD got=%s" % got))
print("RESULT=%s (%d checks)" % ("PASS" if not bad else "FAIL", len(checks)))
sys.exit(1 if bad else 0)
