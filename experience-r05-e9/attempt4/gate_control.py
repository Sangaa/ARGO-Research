"""E9 attempt 4, control for the three refusals: the same gate, the same committed files, only MAAT's word changed.
Offline; no GitHub call, no branch, no PR. usage: python3 -I -B gate_control.py <ARGO-Library clone holding f197f809>"""
import importlib.util, json, shutil, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("run_e9", HERE.parent / "run_e9.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
texts = m.card_texts(Path(sys.argv[1]).resolve())
ids = m.eligible_ids(texts)
REF = "https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-8039679863"
want = {"NOT_RELEVANT": "5", "RELEVANT": "2", "NO_SELECTION": "7", None: "WAIT"}
print("runner blob", m.git_blob((HERE.parent / "run_e9.py").read_bytes()), "| cards", len(texts), "| eligible", len(ids))
bad = 0
for n in (1, 2, 3):
    m.use_task(n)
    for word, expected in want.items():
        with tempfile.TemporaryDirectory() as t:
            w = Path(t)
            for f in ("receipt.json", "retrieval_meta.json", "packet.md"):
                shutil.copyfile(HERE / "retrieval" / ("task%d" % n) / f, w / f)
            if word is not None:
                (w / "admission.json").write_text(json.dumps({"maat_verdict": word, "maat_ref": REF}), encoding="utf-8")
            admitted, _, got = m.gate_admits(w, ids, "", texts)
        ok = got == expected and admitted == (expected == "2")
        bad += not ok
        print("task %d  word=%-12s expected=%-4s got=%-4s admitted=%-5s %s" % (n, word, expected, got, admitted, "ok" if ok else "MISMATCH"))
print("RESULT=%s" % ("PASS" if not bad else "FAIL (%d)" % bad))
raise SystemExit(bool(bad))
