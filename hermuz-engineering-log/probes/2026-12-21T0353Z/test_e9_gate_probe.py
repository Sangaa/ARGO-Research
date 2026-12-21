"""Self-test for e9_gate_probe.py: builds runner variants from main's run_e9.py and checks the probe's verdict on each.

  main            unchanged runner                                   -> FAIL (1)  pushes under every refusing gate
  named_refusal   gate before prepare_branch, logs GATE_REFUSED       -> PASS (0)
  exit_removed    same gate, exit line removed                        -> FAIL (1)
  silent_exit     same gate but exits WITHOUT naming GATE_REFUSED     -> INCONCLUSIVE (3)  Codex #757 P2 (1)
  named_then_crash logs GATE_REFUSED, then raises RuntimeError         -> INCONCLUSIVE (3)  Codex #758 P2
  push_via_C      main runner, push spelled `git -C <wt> push`        -> FAIL (1)          Codex #757 P2 (2)

usage: python3 -I -B test_e9_gate_probe.py <ARGO-Research checkout>
Each variant is written as experience-r05-e9/_hermuz_probe_<name>.py inside the checkout (so REPO resolves), and removed.
"""
import ast, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANCHOR = '    log(work, "retrieve: " + out.stdout.strip().splitlines()[-1])\n'
GATE = ('    _m = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))\n'
        '    _d = json.loads((work / "receipt.json").read_text(encoding="utf-8")).get("decision")\n'
        '    if _m.get("engine_run_outcome") != "DONE" or _d != "FOUND":\n'
        '        log(work, "RESULT=%s outcome=%s decision=%s" % (_TAG, _m.get("engine_run_outcome"), _d))\n'
        '        raise SystemExit(3)  # EXIT-LINE\n')
PUSH = '    git("push", "-q", "origin", "HEAD:refs/heads/" + HEAD, cwd=wt)\n'


def variants(src):
    def gate(tag):
        assert src.count(ANCHOR) == 1
        return src.replace(ANCHOR, ANCHOR + GATE.replace("_TAG", repr(tag)))
    named = gate("GATE_REFUSED")
    out = {"main": (src, 1), "named_refusal": (named, 0),
           "exit_removed": (named.replace("        raise SystemExit(3)  # EXIT-LINE\n", "        pass\n"), 1),
           "silent_exit": (gate("STOPPED"), 3),
           "named_then_crash": (named.replace("        raise SystemExit(3)  # EXIT-LINE\n",
                                              "        raise RuntimeError('after naming the refusal')\n"), 3)}
    assert src.count(PUSH) == 1
    out["push_via_C"] = (src.replace(PUSH, '    git("-C", str(wt), "push", "-q", "origin", "HEAD:refs/heads/" + HEAD, cwd=wt)\n'), 1)
    for name, (code, _) in out.items():
        ast.parse(code)
        if name != "main":
            assert code != src, name
    return out


def main():
    repo = Path(sys.argv[1]).resolve()
    src = (repo / "experience-r05-e9/run_e9.py").read_text(encoding="utf-8")
    bad = 0
    for name, (code, want) in variants(src).items():
        f = repo / "experience-r05-e9" / ("_hermuz_probe_%s.py" % name)
        f.write_text(code, encoding="utf-8")
        try:
            p = subprocess.run([sys.executable, "-I", "-B", str(HERE / "e9_gate_probe.py"), "--runner", str(f)],
                               capture_output=True, text=True, cwd=tempfile.mkdtemp(), timeout=600)
        finally:
            f.unlink()
        verdict = next((l for l in p.stdout.splitlines() if l.startswith("VERDICT=")), "VERDICT=?")
        ok = p.returncode == want
        bad += not ok
        print("%-14s want %d got %d %s %s" % (name, want, p.returncode, "ok " if ok else "BAD", verdict))
    print("SELFTEST=%s" % ("PASS" if bad == 0 else "FAIL"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
