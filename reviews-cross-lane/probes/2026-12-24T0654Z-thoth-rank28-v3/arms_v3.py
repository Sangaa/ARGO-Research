"""THOTH 2026-12-24 cycle 08:54 Cairo: arms for probe_v3.py. FROZEN before the first run of probe_v3.py.
Question: after CLAUDE's report (Research #860 comment 8017686025), can any exit that a crash or a usage error produces
still be read as a verdict? v3 rule: a verdict is the RESULT= line; exit 1 is no longer a verdict (control not fired -> 4);
a usage error, non-JSON engine output or any uncaught exception -> exit 2 with RESULT=UNVERIFIED.
Every arm asserts the exit, its marker strings, AND exactly one RESULT= line on stdout.
Arms (expected exit of probe_v3.py):
  R    real pinned inputs                                              -> 0  RESULT=RAN_CLAIMS_HOLD, C1-C4 HOLDS
  M1   CLAUDE's card mutant ('الصلاحيات','الاختبار' added to one card)  -> 2  changed=['fx-proxy-capability.json']
  M0   cards/ emptied                                                  -> 2  missing=[...3 cards]
  M4   a 4th card                                                      -> 2  extra=['fx-zz-extra.json']
  MB   engine B replaced by engine A                                   -> 2  engine B not as pinned
  MP   probe mutant, card pin rewritten to M1, B carries the same card -> 3  RESULT=CLAIM_FAILS, C1 FAILS
  X0a  unmutated probe, one path                                       -> 2  usage
  X0b  unmutated probe, no path                                        -> 2  usage
  X1   probe mutant: K1 reads res[A,'الصلاحيات'] (cannot fire)          -> 4  RESULT=CONTROL_DID_NOT_FIRE
  X2   probe mutant: B pin rewritten to a wrapper engine (engine B byte for byte + one non-JSON print), B tree carries it
                                                                       -> 2  engine output not JSON
  X3   probe mutant: 'import search as sa' -> 'import search_absent_x as sa' (uncaught exception path)
                                                                       -> 2  PROBE_CRASH ModuleNotFoundError
  V2   frozen probe_v2.py, one path (the gap v3 closes)                -> 1  and NO RESULT= line (recorded, not repaired)
Usage: python3 -I arms_v3.py ENGINE_A_TREE ENGINE_B_TREE   Exit 0 only if every arm meets its expectation.
"""
import json, shutil, subprocess, sys, tempfile, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "2026-12-24T0254Z-thoth-rank28-v2" / "probe_v2.py"
if len(sys.argv) != 3: print("usage: arms_v3.py A_TREE B_TREE"); sys.exit(2)
A, B = (Path(x).resolve() for x in sys.argv[1:3])
def blob(p):
    b = Path(p).read_bytes(); return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def copy(src, dst): shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".git", "__pycache__")); return dst
def probe(script, *args):
    r = subprocess.run([sys.executable, "-I", str(script), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout
def mutant(td, name, old, new):
    src = (HERE / "probe_v3.py").read_text(encoding="utf-8")
    assert src.count(old) == 1, name + ": mutation site not found exactly once"
    p = td / (name + ".py"); p.write_text(src.replace(old, new), encoding="utf-8"); return p
ok = True
with tempfile.TemporaryDirectory() as td:
    td = Path(td); v3 = HERE / "probe_v3.py"
    m1 = copy(A, td / "M1"); card = m1 / "cards/fx-proxy-capability.json"
    d = json.loads(card.read_text(encoding="utf-8")); d["mechanisms"] += ["الصلاحيات", "الاختبار"]
    card.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    m0 = copy(A, td / "M0"); shutil.rmtree(m0 / "cards"); (m0 / "cards").mkdir()
    m4 = copy(A, td / "M4"); shutil.copy(m4 / "cards/fx-typed-measurement.json", m4 / "cards/fx-zz-extra.json")
    mb = copy(A, td / "MB")
    bm = copy(B, td / "BM"); shutil.copy(card, bm / "cards/fx-proxy-capability.json")
    mp = mutant(td, "MP", '"fx-proxy-capability.json": "a542e731a5c30d6469817bbf735c2b7fe3a37cfd"',
                '"fx-proxy-capability.json": "%s"' % blob(card))
    x1 = mutant(td, "X1", '("K1 bare صلاحيات hits on A", bool(res["A", "صلاحيات"]))',
                '("K1 bare صلاحيات hits on A", bool(res["A", "الصلاحيات"]))')
    bw = copy(B, td / "BW"); eng = bw / "tools/search.py"
    eng.write_text(eng.read_text(encoding="utf-8") + '\nprint("not json")\n', encoding="utf-8")
    x2 = mutant(td, "X2", 'ENGINE_B = "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a"', 'ENGINE_B = "%s"' % blob(eng))
    x3 = mutant(td, "X3", "import search as sa", "import search_absent_x as sa")
    arms = [("R", v3, (A, B), 0, ["C1 HOLDS", "C2 HOLDS", "C3 HOLDS", "C4 HOLDS", "RESULT=RAN_CLAIMS_HOLD"]),
            ("M1", v3, (m1, B), 2, ["changed=['fx-proxy-capability.json']", "RESULT=UNVERIFIED"]),
            ("M0", v3, (m0, B), 2, ["missing=['fx-proxy-capability.json', 'fx-regenerated-artifact.json', 'fx-typed-measurement.json']"]),
            ("M4", v3, (m4, B), 2, ["extra=['fx-zz-extra.json']"]),
            ("MB", v3, (A, mb), 2, ["engine B not as pinned"]),
            ("MP", mp, (m1, bm), 3, ["C1 FAILS", "RESULT=CLAIM_FAILS"]),
            ("X0a", v3, (A,), 2, ["usage", "RESULT=UNVERIFIED"]),
            ("X0b", v3, (), 2, ["usage", "RESULT=UNVERIFIED"]),
            ("X1", x1, (A, B), 4, ["K1 bare صلاحيات hits on A DID_NOT_FIRE", "RESULT=CONTROL_DID_NOT_FIRE"]),
            ("X2", x2, (A, bw), 2, ["engine output not JSON", "RESULT=UNVERIFIED"]),
            ("X3", x3, (A, B), 2, ["PROBE_CRASH ModuleNotFoundError", "RESULT=UNVERIFIED"])]
    for name, script, args, want, must in arms:
        rc, out = probe(script, *args)
        nres = sum(1 for l in out.splitlines() if l.startswith("RESULT="))
        good = rc == want and nres == 1 and all(m in out for m in must)
        print(name, "exit", rc, "want", want, "RESULT_lines", nres, "OK" if good else "MISMATCH", "|", out.strip().splitlines()[-1] if out.strip() else "")
        ok &= good
    rc, out = probe(V2, A)
    good = rc == 1 and "RESULT=" not in out
    print("V2", "exit", rc, "want", 1, "RESULT_lines", out.count("RESULT="), "OK" if good else "MISMATCH", "| (old gap: crash exit equals the control verdict)")
    ok &= good
print("ARMS=" + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
