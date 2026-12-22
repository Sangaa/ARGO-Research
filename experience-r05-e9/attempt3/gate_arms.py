"""ARGO: evaluate run_e9.gate_admits on the committed attempt-3 retrieval, offline (no gh call, no branch, no PR).
Arm A: MAAT's actual verdict (PARTIAL). Arm B (control, must admit): same files, verdict RELEVANT. Arm C: no admission."""
import importlib.util, json, shutil, sys, tempfile
from pathlib import Path
R = Path(sys.argv[1]).resolve()  # Research clone
spec = importlib.util.spec_from_file_location("run_e9", R / "experience-r05-e9/run_e9.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
src = R / "experience-r05-e9/attempt3/retrieval"
M = "https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7937202020"
S = "https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7939085775"
arms = {"A_actual_PARTIAL": {"maat_verdict": "PARTIAL", "maat_ref": M, "trigger_ref": S, "semer_verdict": "X", "semer_ref": S},
        "B_control_RELEVANT": {"maat_verdict": "RELEVANT", "maat_ref": M, "trigger_ref": S, "semer_verdict": "X", "semer_ref": S},
        "C_no_admission": None}
print("runner_blob", m.git_blob((R / "experience-r05-e9/run_e9.py").read_bytes()))
for name, adm in arms.items():
    w = Path(tempfile.mkdtemp())
    for n in ("receipt.json", "retrieval_meta.json", "packet.md"): shutil.copyfile(src / n, w / n)
    if adm is not None: (w / "admission.json").write_text(json.dumps(adm), encoding="utf-8")
    ok, why = m.gate_admits(w)
    print("ARM", name, "ADMITS" if ok else "GATE_REFUSED", "|", why)
