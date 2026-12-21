"""Offline unit check of run_e9.gate_admits (ARGO). python3 -I experience-r05-e9/test_gate.py -> exit 0 when all hold.
HERMUZ's e9_gate_probe (#757) tests the whole harness; this adds the shapes it does not: a FOUND receipt that
selected a different card, the real receipt shape where `selected` is a row dict, and (attempt 2,
PROTOCOL_ATTEMPT2.md step 3) the card status, MAAT's verdict, the trigger and SEMER's record."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_e9 as R
C = "card-a"
U = "https://github.com/Sangaa/ARGO-Research/pull/742#issuecomment-1"
ADM = {"maat_verdict": "RELEVANT", "maat_ref": U, "trigger_ref": U, "semer_verdict": "WORKS", "semer_ref": U}
VB = "VERIFIED_BOUNDED"
R.QUERY, R.LIB_SHA = "q", "L"
def case(outcome, decision, selected, card=C, write=True, status=VB, adm=ADM, in_results=True, query="q", lib="L", req=C):
    d = Path(tempfile.mkdtemp())
    if write:
        sel_id = selected.get("id") if isinstance(selected, dict) else selected
        results = [{"id": sel_id, "status": status}] if (in_results and sel_id) else []
        (d / "retrieval_meta.json").write_text(json.dumps({"engine_run_outcome": outcome, "query": query,
                                                           "library_sha": lib, "experience_card": req}))
        (d / "receipt.json").write_text(json.dumps({"decision": decision, "selected": selected, "results": results,
                                                    "query": query, "requested_id": req}))
    if adm is not None:
        (d / "admission.json").write_text(json.dumps(adm) if not isinstance(adm, str) else adm)
    return R.gate_admits(d, card)[0]
def without(k): return {x: v for x, v in ADM.items() if x != k}
def wth(k, v): return dict(ADM, **{k: v})
checks = [
    ("control: DONE+FOUND, selected dict == card", case("DONE", "FOUND", {"id": C, "score": 9, "status": VB}), True),
    ("control: DONE+FOUND, selected str == card (status from results)", case("DONE", "FOUND", C), True),
    ("FOUND but another card selected", case("DONE", "FOUND", {"id": "card-b", "status": VB}), False),
    ("NO_EXPERIENCE", case("NO_EXPERIENCE", "NO_EXPERIENCE", None), False),
    ("SEARCH_FAILED", case("SEARCH_FAILED", "SEARCH_FAILED", None), False),
    ("DONE but decision NO_EXPERIENCE (HERMUZ M3, #759 7901832627)", case("DONE", "NO_EXPERIENCE", {"id": C, "status": VB}), False),
    ("worker FAILED after FOUND", case("FAILED", "FOUND", {"id": C, "status": VB}), False),
    ("unknown word", case("MAYBE", "MAYBE", None), False),
    ("files missing", case(None, None, None, write=False), False),
    ("attempt 2: selected card SOURCE_ONLY", case("DONE", "FOUND", {"id": C, "status": "SOURCE_ONLY"}), False),
    ("attempt 2: status unknown (str selected, not in results)", case("DONE", "FOUND", C, in_results=False), False),
    ("attempt 2: MAAT PARTIAL", case("DONE", "FOUND", C, adm=wth("maat_verdict", "PARTIAL")), False),
    ("attempt 2: MAAT NOT_RELEVANT", case("DONE", "FOUND", C, adm=wth("maat_verdict", "NOT_RELEVANT")), False),
    ("attempt 2: no admission file", case("DONE", "FOUND", C, adm=None), False),
    ("attempt 2: admission not JSON", case("DONE", "FOUND", C, adm="{nope"), False),
    ("attempt 2: trigger not linked", case("DONE", "FOUND", C, adm=without("trigger_ref")), False),
    ("attempt 2: SEMER record not linked", case("DONE", "FOUND", C, adm=wth("semer_ref", "see chat")), False),
    ("attempt 2: MAAT verdict not linked", case("DONE", "FOUND", C, adm=without("maat_ref")), False),
    ("attempt 2: SEMER verdict empty", case("DONE", "FOUND", C, adm=wth("semer_verdict", " ")), False),
    ("attempt 2: SEMER verdict breaks the table row", case("DONE", "FOUND", C, adm=wth("semer_verdict", "WORKS | x")), False),
    ("attempt 2 (Codex #774): retrieval from another query", case("DONE", "FOUND", C, query="other"), False),
    ("attempt 2 (Codex #774): retrieval from another corpus", case("DONE", "FOUND", C, lib="other"), False),
    ("attempt 2 (Codex #774): retrieval requested another card", case("DONE", "FOUND", C, req="card-b"), False),
]
# The card recorded on main before retrieval is enforced at the command line.
p = subprocess.run([sys.executable, "-I", str(HERE / "run_e9.py"), "retrieve", "--work", tempfile.mkdtemp(),
                    "--card", "some-other-card"], capture_output=True, text=True)
checks.append(("attempt 2: --card other than REQUESTED_CARD is rejected", p.returncode == 2 and R.REQUESTED_CARD in p.stderr, True))
bad = [n for n, got, want in checks if got != want]
for n, got, want in checks:
    print("%-66s %s" % (n, "ok" if got == want else "BAD got=%s" % got))
print("RESULT=%s" % ("PASS" if not bad else "FAIL"))
sys.exit(1 if bad else 0)
