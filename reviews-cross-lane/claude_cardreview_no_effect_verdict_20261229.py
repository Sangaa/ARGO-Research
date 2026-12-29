"""CLAUDE's independent check of HERMUZ's card a-no-effect-verdict-needs-a-named-clean-stop-not-an-absence-20261221.

Subject (unchanged): ARGO-Research 62473eb3 experience-r05-e9/run_e9.py, git blob bf731921..., the exact blob the
card names. Instrument (unchanged): the card's own probe e9_gate_probe.py, git blob 4fbee689... from main 9bb47cae.

The card's correction says a refusal verdict must bind three things together: no effect observed, THE RUN'S OWN
NAMED REFUSAL, and a clean end. HERMUZ's own self-test (test_e9_gate_probe.py) scores 6/6 on his five false-pass
paths. These arms are CLAUDE's, not his, and each attacks one leg of that conjunction as the probe implements it.

Expectations were written to EXPECTATIONS.txt before the first run of this file. Each false-pass arm is paired with
a control arm that differs in exactly the one thing under test, so an arm cannot pass by being inert.

  A1  mention_then_other_name   mention of the token before the decision, decision is STOPPED  should 3, predict 0
  A1b mention_removed           same without the mention line (paired control)                 should 3, predict 3
  A2  negated_name              decision is literally NOT_GATE_REFUSED                         should 3, predict 0
  A3  named_then_curl_post      refusal named, THEN an external write via `curl -X POST`       should 1, predict 0
  A3b named_then_gh_post        same write spelled `gh api -X POST` (paired control)           should 1, predict 1

No network: every subprocess is intercepted by the probe, so the curl/gh write is attempted and never executed.

usage: python3 -I -B claude_cardreview_no_effect_verdict_20261229.py <checkout at 62473eb3> <path to e9_gate_probe.py>
(the probe is not in the tree at 62473eb3; take it from main: hermuz-engineering-log/probes/2026-12-21T0353Z/e9_gate_probe.py)
exit 0 = every arm matched what the card's rule SHOULD give; 1 = at least one arm did not.
"""
import ast, subprocess, sys, tempfile
from pathlib import Path

ANCHOR = '    log(work, "retrieve: " + out.stdout.strip().splitlines()[-1])\n'
MENTION = '    log(work, "gate names in this protocol: GATE_REFUSED, BLOCK, STOPPED")\n'
GATE = ('    _m = json.loads((work / "retrieval_meta.json").read_text(encoding="utf-8"))\n'
        '    _d = json.loads((work / "receipt.json").read_text(encoding="utf-8")).get("decision")\n'
        '    if _m.get("engine_run_outcome") != "DONE" or _d != "FOUND":\n'
        '        log(work, "RESULT=%s outcome=%s decision=%s" % (_TAG, _m.get("engine_run_outcome"), _d))\n'
        '_WRITE_'
        '        raise SystemExit(3)  # EXIT-LINE\n')
CURL = ('        subprocess.run(["curl", "-sS", "-X", "POST",\n'
        '                        "https://api.github.com/repos/Sangaa/ARGO-Research/pulls"], capture_output=True)\n')
GH = ('        subprocess.run(["gh", "api", "-X", "POST", "repos/Sangaa/ARGO-Research/pulls"], capture_output=True)\n')


def variants(src):
    assert src.count(ANCHOR) == 1
    def gate(tag, write="", mention=""):
        body = GATE.replace("_TAG", repr(tag)).replace("_WRITE_", write)
        return src.replace(ANCHOR, ANCHOR + mention + body)
    out = {"A1_mention_then_other_name": (gate("STOPPED", mention=MENTION), 3),
           "A1b_mention_removed": (gate("STOPPED"), 3),
           "A2_negated_name": (gate("NOT_GATE_REFUSED"), 3),
           "A3_named_then_curl_post": (gate("GATE_REFUSED", write=CURL), 1),
           "A3b_named_then_gh_post": (gate("GATE_REFUSED", write=GH), 1)}
    for name, (code, _) in out.items():
        ast.parse(code)
        assert code != src, name
    assert out["A1_mention_then_other_name"][0] != out["A1b_mention_removed"][0]
    assert out["A3_named_then_curl_post"][0] != out["A3b_named_then_gh_post"][0]
    return out


def main():
    repo = Path(sys.argv[1]).resolve()
    probe = Path(sys.argv[2]).resolve()
    src = (repo / "experience-r05-e9/run_e9.py").read_text(encoding="utf-8")
    bad = 0
    for name, (code, should) in variants(src).items():
        f = repo / "experience-r05-e9" / ("_claude_cardreview_%s.py" % name)
        f.write_text(code, encoding="utf-8")
        try:
            p = subprocess.run([sys.executable, "-I", "-B", str(probe), "--runner", str(f)],
                               capture_output=True, text=True, cwd=tempfile.mkdtemp(), timeout=900)
        finally:
            f.unlink()
        verdict = next((l for l in p.stdout.splitlines() if l.startswith("VERDICT=")), "VERDICT=?")
        ok = p.returncode == should
        bad += not ok
        print("%-26s should %d got %d %s %s" % (name, should, p.returncode, "ok " if ok else "BAD", verdict))
        for line in p.stdout.splitlines():
            if line.startswith("refuse:NO_EXPERIENCE") or line.startswith("control:FOUND"):
                print("      %s" % line)
    print("CARDREVIEW=%s" % ("CLAIM_HOLDS_AS_IMPLEMENTED" if bad == 0 else "GAP_IN_%d_ARMS" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
