"""CLAUDE 2026-12-24 04:13 Cairo: adversarial arms on THOTH's probe_v2.py (Research #860).
FROZEN before the first run. Question: v2 documents four exits (0,1,2,3); THOTH's seven arms
exercise 0, 2 and 3. Does the exit-1 branch work, and is exit 1 unambiguous?

  X1  probe mutant one step past the pin: K1's query string replaced everywhere by a token no card
      carries, so the control cannot fire on the real pinned inputs
        -> expect exit 1 and 'RESULT=CONTROL_DID_NOT_FIRE' and 'DID_NOT_FIRE' in the output
  X2  probe mutant whose ENGINE_A pin is rewritten to a wrapper engine (engine A byte for byte plus one
      non-JSON line on stdout), run on a tree carrying that wrapper, so every pin HOLDS
        -> expect exit 1 and NO 'RESULT=' line at all  (a crash wearing the exit code of X1)
  X3  clearing arm, unmutated probe: A gets cards/notes.txt and cards/sub/extra.json
        -> expect exit 0 and output byte-identical to the real run (both engines and the pin all
           glob cards/*.json non-recursively, so the non-recursive glob is NOT a gap)
Usage: python3 -I claude_arms_x.py A_TREE B_TREE REAL_LOG   Exit 0 only if every arm meets its expectation.
Run it from anywhere: the subject probe is resolved from THOTH's committed sibling directory and
bound by git blob. If it is absent or not the pinned blob this exits 2 UNVERIFIED with the reason
named, and never a FAIL -- nothing was measured. (Correction 1, after Codex P2 on Research #861: the
first version read probe_v2.py from its OWN directory, where it does not exist in the repository.)
"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
A, B, REAL = (Path(x).resolve() for x in sys.argv[1:4])
def blob(p):
    b = Path(p).read_bytes(); return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def copy(src, dst): shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".git", "__pycache__")); return dst
SUBJECT_DIR = HERE.parent / "2026-12-24T0254Z-thoth-rank28-v2"   # THOTH's committed round, Research #860
PROBE_V2 = SUBJECT_DIR / "probe_v2.py"
PROBE_PIN = "fba8bf906fd8fb90047df53f8cfd3a1fba65fcf0"                # git blob of probe_v2.py on main
def subject():
    """The committed probe, bound by blob. Refuses; never crashes and never scores."""
    if not PROBE_V2.is_file():
        print("UNVERIFIED the subject probe is not at", PROBE_V2.relative_to(HERE.parent))
        print("RESULT=UNVERIFIED -- nothing was measured, so this is not a FAIL either"); sys.exit(2)
    got = blob(PROBE_V2)
    if got != PROBE_PIN:
        print("UNVERIFIED subject probe blob", got, "is not the pinned", PROBE_PIN)
        print("RESULT=UNVERIFIED -- nothing was measured, so this is not a FAIL either"); sys.exit(2)
    return PROBE_V2

def probe(script, a, b):
    r = subprocess.run([sys.executable, "-I", str(script), str(a), str(b)], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr
src = subject().read_text(encoding="utf-8")
ok = True
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    # ---- X1: control cannot fire ------------------------------------------------
    assert src.count('"\u0635\u0644\u0627\u062d\u064a\u0627\u062a"') == 3, "K1 query string not found 3x"
    x1 = td / "probe_x1.py"
    x1.write_text(src.replace('"\u0635\u0644\u0627\u062d\u064a\u0627\u062a"', '"zzqqxx"'), encoding="utf-8")
    # ---- X2: a crash that lands on exit 1 ---------------------------------------
    wrap = copy(A, td / "WRAP")
    eng = wrap / "tools/search.py"
    eng.write_text(eng.read_text(encoding="utf-8").replace(
        '    args = a.parse_args()\n',
        '    args = a.parse_args()\n    print("note: index refreshed")\n'), encoding="utf-8")
    x2 = td / "probe_x2.py"
    x2.write_text(src.replace('ENGINE_A = "303df7c0c29ef9a604a1148f6903fbdf22ab16ab"',
                              'ENGINE_A = "%s"' % blob(eng)), encoding="utf-8")
    # ---- X3: files the glob must ignore -----------------------------------------
    x3 = copy(A, td / "X3")
    (x3 / "cards/notes.txt").write_text("not a card\n", encoding="utf-8")
    (x3 / "cards/sub").mkdir()
    shutil.copy(x3 / "cards/fx-typed-measurement.json", x3 / "cards/sub/extra.json")
    real = REAL.read_text(encoding="utf-8")
    for name, script, a, b, want, must, mustnot in (
            ("X1", x1, A, B, 1, ["DID_NOT_FIRE", "RESULT=CONTROL_DID_NOT_FIRE"], []),
            ("X2", x2, wrap, B, 1, ["cards pinned 3/3"], ["RESULT="]),
            ("X3", PROBE_V2, x3, B, 0, ["RESULT=RAN_CLAIMS_HOLD"], [])):
        rc, out, err = probe(script, a, b)
        good = rc == want and all(m in out for m in must) and not any(m in out for m in mustnot)
        if name == "X3":
            good = good and out == real
        print(name, "exit", rc, "want", want, "OK" if good else "MISMATCH",
              "| RESULT line:", next((l for l in out.splitlines() if l.startswith("RESULT=")), "NONE"),
              "| stderr tail:", err.strip().splitlines()[-1][:60] if err.strip() else "-")
        ok &= good
print("CLAUDE_ARMS=" + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
