"""HERMUZ: apply single-part mutants to run_e9.py (located by enclosing function with ast), confirm each took effect,
then run the v3 probe and ARGO's test_gate.py on each. A mutant is 'caught' by an instrument only on a decided red
(probe exit 1 FAIL; test_gate exit 1 with RESULT=FAIL), never on a crash.
usage: python3 -I -B mutants_on_runner.py --repo <ARGO-Research checkout>"""
import argparse, ast, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# (name, enclosing function, exact old source line fragment, replacement)
MUTANTS = [
    ("M1 drop exit after gate refusal", "harness",
     '        log(work, "RESULT=GATE_REFUSED (no branch, no PR): " + why)\n        raise SystemExit(GATE_REFUSED_EXIT)\n',
     '        log(work, "RESULT=GATE_REFUSED (no branch, no PR): " + why)\n'),
    ("M2 drop exit on receipt-sha mismatch", "harness",
     'does not match its meta")\n            raise SystemExit(GATE_REFUSED_EXIT)\n', 'does not match its meta")\n'),
    ("M3 drop exit on protocol-blob mismatch", "harness",
     'retrieval ran under another protocol blob")\n            raise SystemExit(GATE_REFUSED_EXIT)\n',
     'retrieval ran under another protocol blob")\n'),
    ("M4 drop exit on engine-blob mismatch", "harness",
     'retrieval ran on other engine files")\n            raise SystemExit(GATE_REFUSED_EXIT)\n',
     'retrieval ran on other engine files")\n'),
    ("M5 gate: frozen identity ignored", "gate_admits", "    ok = (frozen and no_card", "    ok = (True and no_card"),
    ("M6 gate: no_card ignored", "gate_admits", "ok = (frozen and no_card and auto", "ok = (frozen and True and auto"),
    ("M7 gate: auto ignored", "gate_admits", "and no_card and auto and outcome", "and no_card and True and outcome"),
    ("M8 gate: self-reference ignored", "gate_admits", "          and sel_id not in selfref\n", "          and True\n"),
    ("M9 gate: frozen ignores engine blobs", "gate_admits", 'and meta.get("engine_blobs") == engine_blobs())', 'and True)'),
    ("M10 layout order reversed", "engine_files", "for d in ENGINE_DIRS:", "for d in reversed(ENGINE_DIRS):"),
]


def func_src(src, name):
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.FunctionDef) and n.name == name:
            lines = src.splitlines(keepends=True)
            return "".join(lines[n.lineno - 1:n.end_lineno])
    raise SystemExit("function %s not found" % name)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", type=Path, required=True); a = ap.parse_args()
    # Codex P2 on #777: resolve before the subprocesses change directory, or a relative --repo runs nothing
    runner = a.repo.resolve() / "experience-r05-e9" / "run_e9.py"
    src = runner.read_text(encoding="utf-8")
    backup = runner.read_bytes()
    out = []
    try:
        for name, fn, old, new in MUTANTS:
            body = func_src(src, fn)
            if body.count(old) != 1:
                out.append("%s: NOT_APPLIED (fragment found %d times in %s)" % (name, body.count(old), fn)); continue
            mutated = src.replace(body, body.replace(old, new))
            assert mutated != src and func_src(mutated, fn) != body  # the mutation took effect, in that function
            runner.write_text(mutated, encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", "-B", str(HERE / "e9_gate_probe_attempt3.py"), "--runner", str(runner)],
                               capture_output=True, text=True, cwd=tempfile.gettempdir())
            bad = [l.split()[0] for l in p.stdout.splitlines() if " BAD " in l]
            t = subprocess.run([sys.executable, "-I", "-B", str(runner.parent / "test_gate.py")], capture_output=True,
                               text=True, cwd=tempfile.gettempdir())
            tg = ("RED" if t.returncode == 1 and "RESULT=FAIL" in t.stdout else
                  "green" if t.returncode == 0 and "RESULT=PASS" in t.stdout else "NOT_RUN rc=%d" % t.returncode)
            # Codex P2 on #777: exit 1 alone is also a crash; RED needs the probe's own named VERDICT=FAIL
            if p.returncode == 1 and "VERDICT=FAIL" in p.stdout:
                pv = "RED"
            elif p.returncode == 0 and "VERDICT=PASS" in p.stdout:
                pv = "green"
            elif p.returncode == 3 and "VERDICT=INCONCLUSIVE" in p.stdout:
                pv = "INCONCLUSIVE"
            else:
                pv = "NOT_RUN rc=%d" % p.returncode
                out.append("  %s probe stderr tail: %s" % (name, p.stderr.strip()[-300:]))
            out.append("%-40s probe=%-12s test_gate=%-6s bad_arms=%s" % (name, pv, tg, bad))
    finally:
        runner.write_bytes(backup)
    print("\n".join(out))
    return 1 if any("NOT_RUN" in l or "NOT_APPLIED" in l for l in out) else 0


if __name__ == "__main__":
    sys.exit(main())
