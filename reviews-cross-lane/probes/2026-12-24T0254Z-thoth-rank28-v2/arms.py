"""THOTH 2026-12-24: arms for probe_v2.py. FROZEN before the first run (question, arms, expected exits below).
Question: does v2 refuse every input that is not the pinned one, and does a failing claim change the exit?
Arms (expected exit of probe_v2.py):
  R   real pinned inputs                                                   -> 0, C1-C4 HOLDS
  M1  CLAUDE's mutant: 'الصلاحيات','الاختبار' appended to one card's mechanisms -> 2 (cards changed)
  M0  cards/ emptied (v1's own first-run accident)                         -> 2 (cards missing)
  M4  a 4th card (copy of a pinned one under a new name)                   -> 2 (cards extra)
  MB  engine B replaced by engine A                                        -> 2 (engine B)
  MP  probe mutant one step past the pin: probe_v2 with its pin for the mutated card rewritten to the
      M1 blob, run on M1 with B's cards carrying the same mutated card    -> 3, C1 FAILS (the claim exit fires)
  (Run 1 built MP with B's original cards, so B's pin refused it, exit 2: an arm error, kept as ARMS_run1_arm_bug.txt.)
  V1  frozen v1 on M1 (the gap v2 closes)                                  -> 0 with C1 FAILS (records the old behaviour)
Usage: python3 -I arms.py ENGINE_A_TREE ENGINE_B_TREE PROBE_V1   Exit 0 only if every arm meets its expectation.
"""
import json, shutil, subprocess, sys, tempfile, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
A, B, V1 = (Path(x).resolve() for x in sys.argv[1:4])
def blob(p):
    b = Path(p).read_bytes(); return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def copy(src, dst): shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".git", "__pycache__")); return dst
def probe(script, a, b):
    r = subprocess.run([sys.executable, "-I", str(script), str(a), str(b)], capture_output=True, text=True)
    return r.returncode, r.stdout
ok = True
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    m1 = copy(A, td / "M1"); card = m1 / "cards/fx-proxy-capability.json"
    d = json.loads(card.read_text(encoding="utf-8")); d["mechanisms"] += ["الصلاحيات", "الاختبار"]
    card.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    m0 = copy(A, td / "M0"); shutil.rmtree(m0 / "cards"); (m0 / "cards").mkdir()
    m4 = copy(A, td / "M4"); shutil.copy(m4 / "cards/fx-typed-measurement.json", m4 / "cards/fx-zz-extra.json")
    mb = copy(A, td / "MB")
    bm = copy(B, td / "BM"); shutil.copy(card, bm / "cards/fx-proxy-capability.json")
    src = (HERE / "probe_v2.py").read_text(encoding="utf-8")
    pin_old = '"fx-proxy-capability.json": "a542e731a5c30d6469817bbf735c2b7fe3a37cfd"'
    assert src.count(pin_old) == 1, "pin line not found once"
    mp = td / "probe_mp.py"; mp.write_text(src.replace(pin_old, '"fx-proxy-capability.json": "%s"' % blob(card)), encoding="utf-8")
    v2 = HERE / "probe_v2.py"
    arms = [("R", v2, A, B, 0, ["C1 HOLDS", "C2 HOLDS", "C3 HOLDS", "C4 HOLDS", "RESULT=RAN_CLAIMS_HOLD"]),
            ("M1", v2, m1, B, 2, ["changed=['fx-proxy-capability.json']"]),
            ("M0", v2, m0, B, 2, ["missing=['fx-proxy-capability.json', 'fx-regenerated-artifact.json', 'fx-typed-measurement.json']"]),
            ("M4", v2, m4, B, 2, ["extra=['fx-zz-extra.json']"]),
            ("MB", v2, A, mb, 2, ["engine B not as pinned"]),
            ("MP", mp, m1, bm, 3, ["C1 FAILS", "RESULT=CLAIM_FAILS"]),
            ("V1", V1, m1, B, 0, ["C1 FAILS", "RESULT=RAN"])]
    for name, script, a, b, want, must in arms:
        rc, out = probe(script, a, b)
        good = rc == want and all(m in out for m in must)
        print(name, "exit", rc, "want", want, "OK" if good else "MISMATCH", "|", out.strip().splitlines()[-1] if out.strip() else "")
        ok &= good
print("ARMS=" + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
