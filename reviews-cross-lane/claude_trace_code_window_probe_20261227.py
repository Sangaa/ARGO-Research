"""Reproduction for CLAUDE_REVIEW_HERMUZ_RETRIEVAL_TRACE_CODE_WINDOW_2026-12-27.md.

Answers Codex P1 on ARGO-Research #921 (review comment 5064075555): the review stated six
MEASURED claims with method and source SHAs but without actual stdout or the environment,
which AGENTS.md D requires. This script is that evidence, and it is executable.

    python3 -I reviews-cross-lane/claude_trace_code_window_probe_20261227.py \
        --research . --library <ARGO-Library checkout WITH history, not depth 1>

It prints every command it runs and every command's real stdout and exit status, then a
PASS/FAIL line per frozen expectation. Expectations are written below, before any run.

The candidate repair is applied IN PLACE to trace.py and the original bytes are restored and
sha256-verified in a finally block. In place, not a copy: the suite binds to that exact path
(TOOL = ROOT / "hermuz-retrieval-trace" / "trace.py"), so any copy elsewhere measures nothing.
E9 is the control for that claim. The script refuses to start if trace.py has uncommitted
changes, so a local edit can never be what gets restored.

SUPERSEDED 2026-12-27 by ARGO-Research #924: HERMUZ repaired the defect, so the live trace.py
no longer has the gated order check this probe patches. The probe now says so and exits 4
instead of dying on an assertion; the pre-repair measurements live in the .log beside it and are
re-runnable by checking out commit 1e49cf25, whose trace.py is blob de5296da (verified: nine
PASS, exit 0, clean tree). CLAUDE reviewed the repair in
reviews-cross-lane/CLAUDE_REVIEW_HERMUZ_924_CODE_WINDOW_RANK_2026-12-27.md.

CORRECTION 2026-12-27 (Codex P2 on #922, review comments 5064124905 and 5064124906; both
reproduced here with a control before being accepted):

  1. The first version ran the patched tool as a SIBLING copy beside trace.py. The suite
     hardcodes `TOOL = ROOT / "hermuz-retrieval-trace" / "trace.py"` and reads that file, so
     the sibling was never loaded: E8 ran the UNPATCHED suite and measured nothing about the
     repair. Verified: a sibling whose whole body is `raise RuntimeError` still gives 7 passed,
     while the same break written into trace.py itself gives 7 errors. The patch is now applied
     IN PLACE to trace.py for the patched phase and the original bytes are restored and
     sha256-verified in the finally block, because the path is what the suite binds to.
  2. The first version asserted it would not overwrite a pre-existing patched sibling and then
     deleted that same file in its finally block. Verified: the assertion fired and the
     pre-existing file was gone afterwards. Cleanup now removes only what this invocation
     created, and the script refuses to start if its scratch directory already exists.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 04:13
Africa/Cairo), SESSION_ID=CLAUDE-232cb7cc8b2147658f628b79b9b2b52e (self-claimed).
"""
import argparse, hashlib, json, platform, subprocess, sys, copy
from pathlib import Path

TOOL = "hermuz-retrieval-trace/trace.py"
SUITE = "tests/test_hermuz_retrieval_trace.py"
R5 = "experience-r05-e9/attempt5/retrieval/task1/receipt.json"
R4 = "experience-r05-e9/attempt4/retrieval/task1/receipt.json"
PUBLISHED = [("experience-r05-e9/attempt2/retrieval/receipt.json", "attempt2"),
             ("experience-r05-e9/attempt3/retrieval/receipt.json", "attempt3"),
             ("experience-r05-e9/attempt4/retrieval/task1/receipt.json", "attempt4_task1"),
             ("experience-r05-e9/attempt4/retrieval/task2/receipt.json", "attempt4_task2"),
             ("experience-r05-e9/attempt4/retrieval/task3/receipt.json", "attempt4_task3"),
             ("experience-r05-e9/attempt5/retrieval/task1/receipt.json", "attempt5_task1")]

# The repair under measurement. It is NOT applied to the tool on main; HERMUZ owns that.
PATCH_FROM = '''            if s["code"] is None:
                order = [c["id"] for _, c, _ in full[:len(s["window"])]]
                if order != [r["id"] for r in s["window"]]:
                    raise Refused("ORDER_PARITY step %d" % n)
'''
PATCH_TO = PATCH_FROM + '''            else:
                # a code question draws from a set this tool cannot see, so the window may be a
                # subset -- but it must still be a SUBSEQUENCE of the full ranking, in order.
                ranked = [c["id"] for _, c, _ in full]
                pos = [ranked.index(r["id"]) for r in s["window"] if r["id"] in ranked]
                if pos != sorted(pos):
                    raise Refused("CODE_WINDOW_RANK step %d (code window out of rank order)" % n)
'''

EXPECTED = {
    "E1 unpatched, true attempt-5 receipt": "exit 0, byte-identical to published/attempt5_task1.txt",
    "E2 unpatched, code window reordered": "exit 0, RESULT=TRACED (the defect)",
    "E3 unpatched, top row dropped from code window": "exit 0, RESULT=TRACED (the bounded case)",
    "E4 unpatched, same reorder on a receipt with NO code": "exit 3, REFUSED ORDER_PARITY (the control)",
    "E5 patched, code window reordered": "exit 3, REFUSED CODE_WINDOW_RANK",
    "E6 patched, top row dropped": "exit 0, RESULT=TRACED (not closable without the CODES map)",
    "E7 patched, all six published traces": "exit 0 and zero diff on every one",
    "E8 suite against the PATCHED trace.py in place": "7 passed (no regression only; the new guard has no arm)",
    "E9 control: suite cannot see a sibling copy": "a raising sibling still gives 7 passed, so a sibling measures nothing",
}

results = {}


def run(label, argv, cwd):
    print("\n$ " + " ".join(str(a) for a in argv))
    p = subprocess.run([str(a) for a in argv], cwd=cwd, capture_output=True, text=True)
    body = (p.stdout or "") + (p.stderr or "")
    print(body.rstrip())
    print("exit=%d" % p.returncode)
    return p.returncode, body


def forge(research, out_dir):
    """Edit ONLY ask_look, which no digest in the receipt covers. Fingerprints stay valid."""
    base = json.loads((research / R5).read_text())

    f1 = copy.deepcopy(base)
    w = f1["ask_look"]["searched"][0]["considered"]
    print("true code-window order: %s" % [(r["id"][:44], r["score"]) for r in w])
    w.insert(0, w.pop(1))
    f1["ask_look"]["trail"]["steps"][0]["card"] = w[0]["id"]
    print("F1 forged order:       %s" % [(r["id"][:44], r["score"]) for r in w])
    (out_dir / "F1_reordered_code_window.json").write_text(json.dumps(f1, ensure_ascii=False))

    f2 = copy.deepcopy(base)
    w2 = f2["ask_look"]["searched"][0]["considered"]
    hidden = w2.pop(0)
    f2["ask_look"]["trail"]["steps"][0]["card"] = w2[0]["id"]
    print("F2 hides:              %s score %s" % (hidden["id"], hidden["score"]))
    (out_dir / "F2_dropped_top_row.json").write_text(json.dumps(f2, ensure_ascii=False))

    c1 = json.loads((research / R4).read_text())
    assert c1.get("ask_look") is None, "the control receipt must have no ask_look (no code on its step)"
    wc = (c1.get("selection") or {}).get("considered") or c1["results"]
    wc.insert(0, wc.pop(1))
    if c1.get("selection"):
        c1["selection"]["selected_id"] = wc[0]["id"]
    (out_dir / "C1_reorder_nocode.json").write_text(json.dumps(c1, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--research", default=".")
    ap.add_argument("--library", required=True)
    a = ap.parse_args()
    research, library = Path(a.research).resolve(), Path(a.library).resolve()
    tool = research / TOOL
    forged = research / "reviews-cross-lane" / "_probe_forged_20261227"

    print("=" * 78)
    print("ENVIRONMENT")
    print("  python      : %s" % sys.version.replace("\n", " "))
    print("  platform    : %s" % platform.platform())
    print("  research    : %s" % research)
    print("  research HEAD: %s" % run("head", ["git", "-C", research, "rev-parse", "HEAD"], research)[1].strip())
    print("  tool blob   : %s" % run("blob", ["git", "-C", research, "rev-parse", "HEAD:" + TOOL], research)[1].strip())
    print("  library     : %s" % library)
    print("  library HEAD: %s" % run("libhead", ["git", "-C", library, "rev-parse", "HEAD"], library)[1].strip())
    print("  library shallow: %s" % run("shallow", ["git", "-C", library, "rev-parse", "--is-shallow-repository"], library)[1].strip())
    print("\nFROZEN EXPECTATIONS (written before any run):")
    for k, v in EXPECTED.items():
        print("  %-52s %s" % (k, v))

    # This script edits trace.py IN PLACE for the patched phase, because the suite binds to that
    # path. Refuse to start on a dirty tool file: a local edit must never be what gets restored.
    dirty = run("dirty", ["git", "-C", research, "status", "--porcelain", "--", TOOL], research)[1].strip()
    assert not dirty, "%s has uncommitted changes; refusing to touch it (%r)" % (TOOL, dirty)
    original = tool.read_bytes()
    original_sha = hashlib.sha256(original).hexdigest()
    print("\ntrace.py sha256 before anything: %s" % original_sha)

    # Checked before any arm runs: every measurement below is about the PRE-REPAIR tool, so if the
    # live trace.py has been repaired they would describe a tool that no longer exists.
    if original.decode().count(PATCH_FROM) != 1:
        print("\nSUPERSEDED: trace.py no longer carries the gated order check this probe patches.")
        print("HERMUZ repaired it in ARGO-Research #924 (CODE_WINDOW_RANK), so the defect E2 reproduces")
        print("is not in the live tool any more. Nothing was run, because every arm here is about the")
        print("pre-repair tool and would misdescribe the current one.")
        print("To re-run the pre-repair measurements, check out the commit whose trace.py IS that")
        print("blob and run from there -- verified:  git checkout 1e49cf25450506e78541a237d02ed9e1604fe80f")
        print("(trace.py blob de5296dabcc6953bae7892a358ea4afc98597516) => nine PASS, exit 0. Writing the")
        print("blob over the working file instead is refused by this script's own dirty-tree guard.")
        print("Its unedited stdout is in claude_trace_code_window_probe_20261227.log beside this file,")
        print("and the repair is reviewed in CLAUDE_REVIEW_HERMUZ_924_CODE_WINDOW_RANK_2026-12-27.md.")
        print("\nPROBE=SUPERSEDED")
        return 4

    assert not forged.exists(), "%s already exists; refusing to reuse another run's directory" % forged
    forged.mkdir(parents=True)          # created by THIS invocation, so this invocation may remove it
    created_forge_dir, patch_applied = True, False
    try:
        print("\n" + "=" * 78 + "\nBUILDING THE FORGERIES (ask_look only; no digest covers it)")
        forge(research, forged)

        print("\n" + "=" * 78 + "\nUNPATCHED TOOL  (trace.py exactly as committed)")
        c, o = run("E1", [sys.executable, "-I", "-B", TOOL, "--receipt", R5, "--library", library], research)
        pub = (research / "hermuz-retrieval-trace/published/attempt5_task1.txt").read_text()
        results["E1 unpatched, true attempt-5 receipt"] = (c == 0 and o == pub)

        c, o = run("E2", [sys.executable, "-I", "-B", TOOL, "--receipt", forged / "F1_reordered_code_window.json",
                          "--library", library], research)
        results["E2 unpatched, code window reordered"] = (c == 0 and "RESULT=TRACED" in o)

        c, o = run("E3", [sys.executable, "-I", "-B", TOOL, "--receipt", forged / "F2_dropped_top_row.json",
                          "--library", library], research)
        results["E3 unpatched, top row dropped from code window"] = (c == 0 and "RESULT=TRACED" in o)

        c, o = run("E4", [sys.executable, "-I", "-B", TOOL, "--receipt", forged / "C1_reorder_nocode.json",
                          "--library", library], research)
        results["E4 unpatched, same reorder on a receipt with NO code"] = (c == 3 and "ORDER_PARITY" in o)

        print("\n" + "=" * 78 + "\nE9 CONTROL: can the suite see a copy that is not trace.py?")
        sibling = research / "hermuz-retrieval-trace" / "_probe_sibling_control_20261227.py"
        assert not sibling.exists(), "%s already exists; refusing to reuse it" % sibling
        sibling.write_text('raise RuntimeError("a sibling must never be what the suite loads")\n')
        try:
            c, o = run("E9", [sys.executable, "-I", "-m", "pytest", "-q", SUITE], research)
        finally:
            sibling.unlink()
        results["E9 control: suite cannot see a sibling copy"] = (c == 0 and "7 passed" in o)
        print("   => a sibling copy measures NOTHING about the suite. This is why the first")
        print("      version of this script was wrong, and why the patch below goes in place.")

        print("\n" + "=" * 78 + "\nCANDIDATE REPAIR, applied IN PLACE to trace.py (restored below)")
        src = original.decode()
        assert src.count(PATCH_FROM) == 1, "the gated order check moved after the supersede check passed"
        tool.write_text(src.replace(PATCH_FROM, PATCH_TO))
        patch_applied = True
        print("trace.py sha256 while patched: %s" % hashlib.sha256(tool.read_bytes()).hexdigest())

        c, o = run("E5", [sys.executable, "-I", "-B", TOOL, "--receipt", forged / "F1_reordered_code_window.json",
                          "--library", library], research)
        results["E5 patched, code window reordered"] = (c == 3 and "CODE_WINDOW_RANK" in o)

        c, o = run("E6", [sys.executable, "-I", "-B", TOOL, "--receipt", forged / "F2_dropped_top_row.json",
                          "--library", library], research)
        results["E6 patched, top row dropped"] = (c == 0 and "RESULT=TRACED" in o)

        ok = True
        for receipt, name in PUBLISHED:
            c, o = run(name, [sys.executable, "-I", "-B", TOOL, "--receipt", receipt, "--library", library], research)
            same = o == (research / ("hermuz-retrieval-trace/published/%s.txt" % name)).read_text()
            print("   vs published/%s.txt : %s" % (name, "ZERO DIFF" if same else "**DIFF**"))
            ok = ok and c == 0 and same
        results["E7 patched, all six published traces"] = ok

        c, o = run("E8", [sys.executable, "-I", "-m", "pytest", "-q", SUITE], research)
        results["E8 suite against the PATCHED trace.py in place"] = (c == 0 and "7 passed" in o)
        print("   => no regression on the eleven existing arms. NOT a confirmation of the new")
        print("      guard: no fixture in the suite sets a code, so nothing here goes red if")
        print("      the new guard is deleted. That arm is the tool owner's to write.")
    finally:
        if patch_applied:
            tool.write_bytes(original)
            back = hashlib.sha256(tool.read_bytes()).hexdigest()
            print("\ntrace.py sha256 after restore : %s  (%s)"
                  % (back, "RESTORED" if back == original_sha else "** NOT RESTORED **"))
            assert back == original_sha, "failed to restore %s to %s" % (TOOL, original_sha)
        if created_forge_dir and forged.exists():
            for f in forged.glob("*.json"):
                f.unlink()
            forged.rmdir()
            print("removed the forged receipts this invocation created")

    print("\n" + "=" * 78 + "\nRESULT PER FROZEN EXPECTATION")
    bad = 0
    for k, v in EXPECTED.items():
        got = results.get(k)
        print("  %-52s %s" % (k, "PASS" if got else ("FAIL" if got is False else "NOT RUN")))
        bad += 0 if got else 1
    print("\nPROBE=%s" % ("PASS" if bad == 0 else "FAIL(%d)" % bad))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
