"""HERMUZ: M3 and M4 (drop a harness exit on reuse) survived alone because the gate re-checks the same field.
Test each with its gate twin removed too (Library surviving-mutant-may-mark-a-redundant-guard-not-a-weak-test-20261218).
Each edit is located by enclosing function (ast) and confirmed applied. usage: python3 -I -B pair_mutants.py --repo <checkout>"""
import argparse, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mutants_on_runner import func_src
PAIRS = [
    ("P1 M3 + gate ignores protocol blob", [
        ("harness", 'retrieval ran under another protocol blob")\n            raise SystemExit(GATE_REFUSED_EXIT)\n',
         'retrieval ran under another protocol blob")\n'),
        ("gate_admits", 'and meta.get("protocol_blob") == git_blob((HERE / PROTOCOL).read_bytes())', 'and True')]),
    ("P2 M4 + gate ignores engine blobs", [
        ("harness", 'retrieval ran on other engine files")\n            raise SystemExit(GATE_REFUSED_EXIT)\n',
         'retrieval ran on other engine files")\n'),
        ("gate_admits", 'and meta.get("engine_blobs") == engine_blobs())', 'and True)')]),
    ("P0 gate ignores protocol blob alone", [
        ("gate_admits", 'and meta.get("protocol_blob") == git_blob((HERE / PROTOCOL).read_bytes())', 'and True')]),
]
ap = argparse.ArgumentParser(); ap.add_argument("--repo", type=Path, required=True); a = ap.parse_args()
runner = a.repo.resolve() / "experience-r05-e9" / "run_e9.py"
backup = runner.read_bytes(); rc = 0
try:
    for name, edits in PAIRS:
        src = backup.decode()
        for fn, old, new in edits:
            body = func_src(src, fn)
            assert body.count(old) == 1, (name, fn)
            src2 = src.replace(body, body.replace(old, new))
            assert func_src(src2, fn) != body
            src = src2
        runner.write_text(src, encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", "-B", str(HERE / "e9_gate_probe_attempt3.py"), "--runner", str(runner)],
                           capture_output=True, text=True, cwd=tempfile.gettempdir())
        v = next((l for l in p.stdout.splitlines() if l.startswith("VERDICT=")), "NO_VERDICT rc=%d" % p.returncode)
        bad = [l.split("  ")[0] for l in p.stdout.splitlines() if " BAD " in l]
        print("%-40s %s bad_arms=%s" % (name, v.split(" ")[0], bad))
        rc |= "VERDICT=" not in v
finally:
    runner.write_bytes(backup)
sys.exit(rc)
