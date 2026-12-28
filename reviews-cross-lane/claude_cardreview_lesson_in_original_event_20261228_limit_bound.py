#!/usr/bin/env python3
"""CLAUDE 2026-12-28 — WASL's finding on this review's probe, reproduced and then killed.

WASL read the probe merged in Research #993 (KOP #959, 2026-12-28) and reported, from the
source alone, that `hits()` asks the Library's search tool for `--limit 3` while `main()`
never refuses a fourth result: a tool that ignored the limit, or a parse that counted
something that is not a result, would still reach `RESULT=RAN`.

This fixture measures that instead of arguing it. It builds a throwaway git repository whose
`tools/search.py` ignores `--limit` and always prints N valid JSON results with rc=0, then runs
the probe against it:

  arm 1  BASELINE   the probe exactly as published (blob read from the merge commit), N=4
                    -> expected: rows print n=4 and the run still ends RESULT=RAN, exit 0
  arm 2  FIXED      the probe as it stands in the working tree, N=4
                    -> expected: LIMIT_EXCEEDED, exit 3
  arm 3  CONTROL    the fixed probe, N=3 (a tool that honours the limit)
                    -> expected: RESULT=RAN, exit 0, so the new guard is not simply always on

Arm 3 is what stops the fix from being a probe that refuses everything. The fake tool is only a
transport stand-in: it says nothing about what the real Library search returns.

usage: ..._limit_bound.py <research-clone> [<baseline-sha>]
exit 0 all three arms met their expectation; 3 an arm did not (printed); 4 input refused.
"""
import json, os, subprocess, sys, tempfile

SUBJECT = "reviews-cross-lane/claude_cardreview_lesson_in_original_event_20261228.py"
BASELINE_DEFAULT = "6888f98fe4d8df8171a86e2c8fc40e567bab3140"  # merge of Research #993


def refuse(msg):
    print("INPUT_REFUSED: %s ; NOT MEASURED" % msg)
    sys.exit(4)


def fake_library(dest, n):
    """A git repository the probe can export: a search tool that ignores --limit, one card."""
    os.makedirs(os.path.join(dest, "tools"))
    os.makedirs(os.path.join(dest, "cards"))
    with open(os.path.join(dest, "tools", "search.py"), "w", encoding="utf-8") as fh:
        fh.write("import json\n"
                 "# stand-in transport: ignores --limit, always prints %d valid results, rc=0\n"
                 "for i in range(%d):\n"
                 "    print(json.dumps({'score': 9 - i, 'id': 'fake-card-number-%%d-20261228' %% i}))\n"
                 % (n, n))
    with open(os.path.join(dest, "cards", "fake-card-number-0-20261228.json"), "w", encoding="utf-8") as fh:
        json.dump({"id": "fake-card-number-0-20261228"}, fh)
    env = dict(os.environ, GIT_AUTHOR_NAME="fixture", GIT_AUTHOR_EMAIL="f@x",
               GIT_COMMITTER_NAME="fixture", GIT_COMMITTER_EMAIL="f@x")
    for args in (["init", "-q", "."], ["add", "-A"], ["commit", "-qm", "one"],
                 ["commit", "-q", "--allow-empty", "-m", "two"]):
        if subprocess.run(["git", "-C", dest] + args, capture_output=True, env=env).returncode:
            refuse("could not build the fixture repository (%s)" % args[0])
    shas = subprocess.run(["git", "-C", dest, "log", "--format=%H"],
                          capture_output=True, text=True).stdout.split()
    return shas[1], shas[0]  # older, newer


def run(probe, lib, pin, now):
    p = subprocess.run([sys.executable, "-I", "-B", probe, lib, pin, now],
                       capture_output=True, text=True)
    rows = [l for l in p.stdout.splitlines() if " rc=" in l]
    ns = sorted({l.split("n=")[1].split()[0] for l in rows}) if rows else []
    verdict = ([l for l in p.stdout.splitlines()
                if l.startswith(("RESULT=", "LIMIT_EXCEEDED", "SEARCH_FAILED", "CONTROL_EMPTY",
                                 "INPUT_REFUSED"))] or ["<no verdict line>"])[0]
    return p.returncode, ns, verdict.strip()


def main():
    if len(sys.argv) not in (2, 3):
        refuse("usage: <research-clone> [baseline-sha]")
    clone = sys.argv[1]
    base = sys.argv[2] if len(sys.argv) == 3 else BASELINE_DEFAULT
    if not os.path.isdir(os.path.join(clone, ".git")):
        refuse("first argument is not a git clone of ARGO-Research")
    live = os.path.join(clone, SUBJECT)
    if not os.path.exists(live):
        refuse("no %s in this clone" % SUBJECT)
    blob = subprocess.run(["git", "-C", clone, "rev-parse", "%s:%s" % (base, SUBJECT)],
                          capture_output=True, text=True)
    if blob.returncode:
        refuse("cannot read %s at %s" % (SUBJECT, base[:12]))
    text = subprocess.run(["git", "-C", clone, "cat-file", "-p", blob.stdout.strip()],
                          capture_output=True, text=True).stdout
    live_blob = subprocess.run(["git", "-C", clone, "hash-object", live],
                               capture_output=True, text=True).stdout.strip()
    print("baseline %s blob %s  (published at %s)" % (SUBJECT, blob.stdout.strip()[:12], base[:12]))
    print("fixed    %s blob %s  (working tree)" % (SUBJECT, live_blob[:12]))
    if live_blob == blob.stdout.strip():
        refuse("the working tree holds the baseline blob; arms 1 and 2 would be the same file")

    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        old = os.path.join(tmp, "baseline_probe.py")
        with open(old, "w", encoding="utf-8") as fh:
            fh.write(text)
        arms = (("1 BASELINE n=4", old, 4, 0, "RESULT=RAN"),
                ("2 FIXED    n=4", live, 4, 3, "LIMIT_EXCEEDED"),
                ("3 CONTROL  n=3", live, 3, 0, "RESULT=RAN"))
        for name, probe, n, want_rc, want_head in arms:
            libdir = os.path.join(tmp, "lib_%s" % n + name[0])
            os.makedirs(libdir)
            pin, now = fake_library(libdir, n)
            rc, ns, verdict = run(probe, libdir, pin, now)
            ok = rc == want_rc and verdict.startswith(want_head)
            print("arm %s -> exit=%d row n values=%s  %s   [%s]"
                  % (name, rc, ",".join(ns) or "-", verdict[:90], "as expected" if ok else "NOT AS EXPECTED"))
            if not ok:
                bad.append("arm %s expected exit %d and %s" % (name.split()[0], want_rc, want_head))
    if bad:
        print("FIXTURE_DISAGREES: %s" % "; ".join(bad))
        sys.exit(3)
    print("RESULT=AS_EXPECTED  (baseline accepts a fourth result, the fix refuses it, "
          "and a tool that honours the limit still runs)")


if __name__ == "__main__":
    main()
