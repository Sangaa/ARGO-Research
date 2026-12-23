"""Offline unit check of run_e9.gate_admits for E9 attempt 3 (ARGO). python3 -I experience-r05-e9/test_gate.py -> exit 0.
One line (or more) per outcome of PROTOCOL_ATTEMPT3.md. HERMUZ's probe tests the whole harness (the exits that obey
the gate, card a-gate-function-test-cannot-see-the-exit-that-obeys-it-20261221); this tests the gate function, the
absent --card option, and that main() hands every phase absolute paths. A protocol-blob or engine-blob mismatch is
tested here only through gate_admits: the harness's own earlier exits on the same fields are not exercised by this file
(HERMUZ, #799: removing them leaves it green); his probe covers those.
Attempt 2's version of this file is in git history (Research main e8bf0ec8)."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_e9 as R
C, D = "card-a", "card-b"
U = "https://github.com/Sangaa/ARGO-Research/pull/742#issuecomment-1"
ADM = {"maat_verdict": "RELEVANT", "maat_ref": U, "trigger_ref": U, "semer_verdict": "WORKS / IMPROVE", "semer_ref": U}
VB = "VERIFIED_BOUNDED"
PB = R.git_blob((HERE / R.PROTOCOL).read_bytes())
EB = R.engine_blobs()

def control():
    """A passing attempt-3 retrieval built from the runner's own constants; each refuse arm changes one field."""
    meta = {"engine_run_outcome": "DONE", "query": R.QUERY, "library_sha": R.LIB_SHA, "protocol_blob": PB,
            "engine_blobs": EB, "payload_keys": ["experience_query", "n"], "self_reference_cards": [],
            "self_reference_e9_cards": []}
    receipt = {"decision": "FOUND", "reason": "AUTO_SELECTED", "query": R.QUERY, "requested_id": None,
               "selected": {"id": C, "score": 9, "status": VB},
               "results": [{"id": C, "score": 9, "status": VB}, {"id": D, "score": 7, "status": "SOURCE_ONLY"}],
               "selection": {"mode": "AUTO", "rule": "FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN", "selected_id": C,
                             "tied_eligible": []},
               "selected_entered_on_tie": False, "selected_tied_with": []}
    return meta, receipt, dict(ADM)

def run(meta=None, receipt=None, adm=None, raw_adm=None, write=True):
    d = Path(tempfile.mkdtemp())
    if write:
        (d / "retrieval_meta.json").write_text(json.dumps(meta))
        (d / "receipt.json").write_text(json.dumps(receipt))
    if raw_adm is not None:
        (d / "admission.json").write_text(raw_adm)
    elif adm is not None:
        (d / "admission.json").write_text(json.dumps(adm))
    return R.gate_admits(d)[0]

def arm(fn):
    m, r, a = control()
    out = fn(m, r, a)
    return run(m, r, a if out != "NO_ADM" else None)

def no_card_rows(m, r, a):
    r.update(decision="NO_EXPERIENCE", selected=None)
    r["selection"]["selected_id"] = None

checks = [
    ("control: AUTO_SELECTED, VERIFIED_BOUNDED, MAAT RELEVANT, trigger linked", arm(lambda m, r, a: None), True),
    ("control (outcome 3): tie reported, selected card admissible",
     arm(lambda m, r, a: (r["selection"].update(tied_eligible=[D]), r.update(selected_entered_on_tie=True, selected_tied_with=[D]))), True),
    ("outcome 1: card key in payload", arm(lambda m, r, a: m.update(payload_keys=["experience_card", "experience_query", "n"])), False),
    ("outcome 1: requested_id filled", arm(lambda m, r, a: r.update(requested_id=C)), False),
    ("outcome 1: payload keys missing", arm(lambda m, r, a: m.pop("payload_keys")), False),
    ("outcome 1: named-mode reason SELECTED", arm(lambda m, r, a: r.update(reason="SELECTED")), False),
    ("outcome 1: no selection object (named mode)", arm(lambda m, r, a: r.pop("selection")), False),
    ("outcome 1: selection mode not AUTO", arm(lambda m, r, a: r["selection"].update(mode="NAMED")), False),
    ("selection.selected_id differs from selected", arm(lambda m, r, a: r["selection"].update(selected_id=D)), False),
    ("outcome 2: selected card SOURCE_ONLY", arm(lambda m, r, a: (r["selected"].update(status="SOURCE_ONLY"), r["results"][0].update(status="SOURCE_ONLY"))), False),
    ("outcome 2: selected card not in results", arm(lambda m, r, a: r.update(results=r["results"][1:])), False),
    ("outcome 2: engine outcome not DONE", arm(lambda m, r, a: m.update(engine_run_outcome="FAILED")), False),
    ("outcome 2: trigger not linked", arm(lambda m, r, a: a.pop("trigger_ref")), False),
    ("outcome 2: SEMER record not linked", arm(lambda m, r, a: a.update(semer_ref="see chat")), False),
    ("outcome 2: SEMER verdict empty", arm(lambda m, r, a: a.update(semer_verdict=" ")), False),
    ("outcome 2: SEMER verdict breaks the table row", arm(lambda m, r, a: a.update(semer_verdict="WORKS | x")), False),
    ("outcome 4: NO_ELIGIBLE_CANDIDATE", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="NO_ELIGIBLE_CANDIDATE"), m.update(engine_run_outcome="NO_EXPERIENCE"))), False),
    ("outcome 4: NO_CANDIDATES", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="NO_CANDIDATES", results=[]), m.update(engine_run_outcome="NO_EXPERIENCE"))), False),
    ("outcome 4: DONE but decision NO_EXPERIENCE", arm(lambda m, r, a: r.update(decision="NO_EXPERIENCE")), False),
    ("outcome 5: MAAT PARTIAL", arm(lambda m, r, a: a.update(maat_verdict="PARTIAL")), False),
    ("outcome 5: MAAT NOT_RELEVANT", arm(lambda m, r, a: a.update(maat_verdict="NOT_RELEVANT")), False),
    ("outcome 5: MAAT did not answer (no verdict)", arm(lambda m, r, a: a.pop("maat_verdict")), False),
    ("outcome 5: MAAT verdict not linked", arm(lambda m, r, a: a.pop("maat_ref")), False),
    ("outcome 5: no admission file", arm(lambda m, r, a: "NO_ADM"), False),
    ("outcome 6: selected card quotes the query", arm(lambda m, r, a: m.update(self_reference_cards=[C])), False),
    ("outcome 6: selected card names E9", arm(lambda m, r, a: m.update(self_reference_e9_cards=[C])), False),
    ("outcome 6 control: another card self-referencing", arm(lambda m, r, a: m.update(self_reference_e9_cards=[D])), True),
    ("outcome 7: SEARCH_FAILED", arm(lambda m, r, a: (no_card_rows(m, r, a), r.update(reason="SEARCH_FAILED", decision="SEARCH_FAILED"), m.update(engine_run_outcome="SEARCH_FAILED"))), False),
    ("outcome 7: unknown word", arm(lambda m, r, a: r.update(decision="MAYBE")), False),
    ("outcome 7: retrieval files missing", run(write=False, adm=ADM), False),
    ("outcome 7: admission not JSON", (lambda m, r, a: run(m, r, raw_adm="{nope"))(*control()), False),
    ("outcome 7: another query (meta)", arm(lambda m, r, a: m.update(query="other")), False),
    ("outcome 7: another query (receipt)", arm(lambda m, r, a: r.update(query="other")), False),
    ("outcome 7: another Library SHA", arm(lambda m, r, a: m.update(library_sha="other")), False),
    ("outcome 7: another protocol blob", arm(lambda m, r, a: m.update(protocol_blob="0" * 40)), False),
    ("outcome 7: another engine file blob", arm(lambda m, r, a: m.update(engine_blobs=dict(EB, **{"runtime.py": "x:0"}))), False),
]
# Self-reference pattern: names E9 / the runner / the engine folder / a protocol file; not a hex run containing "e9".
pat = R.SELFREF_RE
checks += [
    ("self-ref pattern: 'E9 attempt 3' matches", bool(pat.search("e9 attempt 3")), True),
    ("self-ref pattern: 'experience-r05-auto-select' matches", bool(pat.search("see experience-r05-auto-select/")), True),
    ("self-ref pattern: hex 'ae9f01' does not match", bool(pat.search("blob ae9f01 and 1e9")), False),
]
# The engine is laid from the three folders, auto-select last.
ef = R.engine_files()
checks += [
    ("engine layout: runtime.py from experience-r05-auto-select", ef["runtime.py"][0].parent.name == "experience-r05-auto-select", True),
    ("engine layout: library_search_receipt.py from experience-r05-auto-select", ef["library_search_receipt.py"][0].parent.name == "experience-r05-auto-select", True),
]
# No --card: attempt 3 names no card. argparse refuses an unknown option with exit 2.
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
              (Path.cwd().resolve() / "rel-w", None, Path.cwd().resolve() / "rel-r", Path.cwd().resolve() / "rel-a.json")]
checks.append(("relative paths reach retrieve and harness as absolute", seen == want_paths, True))
bad = [n for n, got, want in checks if got != want]
for n, got, want in checks:
    print("%-74s %s" % (n, "ok" if got == want else "BAD got=%s" % got))
print("RESULT=%s (%d checks)" % ("PASS" if not bad else "FAIL", len(checks)))
sys.exit(1 if bad else 0)
