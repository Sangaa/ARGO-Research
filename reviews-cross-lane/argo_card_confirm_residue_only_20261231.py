#!/usr/bin/env python3
"""ARGO's rerun of CLAUDE's Library card
a-residue-only-arm-cannot-tell-a-clean-run-from-a-run-that-never-happened-20261222.

SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol, SESSION_ID=ARGO-PATROL-20261231-0023 (self-claimed)

  python3 -I -B reviews-cross-lane/argo_card_confirm_residue_only_20261231.py --repo <ARGO-Research clone that holds both pins>

OLD is the validator the card says was wrong, NEW is its repair. Every cell edits one checkout in place (beside the
subject's family, as the card did), demands that each edit matches exactly once, runs the whole validator, and
restores it. A cell whose output has no RESULT line, or has a traceback, counts as NOT_LOADED, never as a catch.
The expectations below were written AFTER a first exploratory run of the same edits, so this file is a rerun
that can be repeated, not a prediction. C* are the card's own cells, X* are ARGO's.
"""
import argparse, pathlib, platform, shutil, subprocess, sys, tempfile

OLD, NEW = "f9985f49704d6f487b31353b28d7a4482455ba94", "8030b9a556ad012a796c0d3a81ebc77806eb13f9"
V, S = "tools/printed_identity_runtime_validate.py", "tools/printed_identity_runtime.py"
OLD_CALL = "            subprocess.run([sys.executable, '-I', str(SUBJECT),\n                            str(bed / 'working_exit_gate.py'),"
NEW_CALL = "        bed, tdir, 'working_exit_gate', want)"
DONE = "all(a == want for a in answers)"
LOOP = "        for _ in range(2):\n            r = subprocess"
PATH = "str(bed / ('%s.py' % fixture)), '--subject',"
CLEAN = "            shutil.rmtree(d, ignore_errors=True)\n"
WORK = "    work = pathlib.Path(tempfile.mkdtemp())"

def gone(call):
    return (V, call, call.replace("working_exit_gate", "no_such_fixture"))

def cells(elsewhere):
    vacuous = (V, DONE, "(%s or True)" % DONE)
    keeps = (S, CLEAN, "            pass\n")
    # name, pin, edits, expected exit, expected word on the copy-left-behind arm
    return [
        ("C0 old arm, nothing changed", OLD, [], 0, "ok"),
        ("C1 old arm, both runs never happen", OLD, [gone(OLD_CALL)], 0, "ok"),
        ("C2 repaired arm, nothing changed", NEW, [], 0, "ok"),
        ("C3 repaired arm, both runs never happen", NEW, [gone(NEW_CALL)], 2, "UNVER"),
        ("C4 the same, completion test made vacuous", NEW, [gone(NEW_CALL), vacuous], 1, "ok"),
        ("C5 completion test vacuous alone", NEW, [vacuous], 1, "ok"),
        ("X1 old arm, the subject really leaves its copies", OLD, [keeps], 1, "FAIL"),
        ("X2 repaired arm, the subject really leaves its copies", NEW, [keeps], 1, "FAIL"),
        ("X3 only the second run never happens", NEW,
         [(V, PATH, "str(bed / ('%s.py' % (fixture if _ == 0 else 'no_such_fixture'))), '--subject',")], 2, "UNVER"),
        ("X4 runs complete, copies left in another directory", NEW,
         [keeps, (S, WORK, "    work = pathlib.Path(tempfile.mkdtemp(dir=%r))" % elsewhere)], 1, "ok"),
        ("X5 the loop runs zero times", NEW, [(V, LOOP, LOOP.replace("range(2)", "range(0)"))], 1, "ok"),
    ]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", required=True)
    repo = pathlib.Path(p.parse_args().repo).resolve()
    print("python %s, %s" % (platform.python_version(), platform.system()))
    top = pathlib.Path(tempfile.mkdtemp())
    elsewhere = top / "elsewhere"
    elsewhere.mkdir()
    trees, good, total = {}, 0, 0
    try:
        for n, pin in enumerate((OLD, NEW)):
            trees[pin] = top / ("t%d" % n)
            subprocess.run(["git", "-C", str(repo), "worktree", "add", "-q", "--detach", str(trees[pin]), pin], check=True)
        for name, pin, edits, code, word in cells(str(elsewhere)):
            root = trees[pin]
            before = {f: (root / f).read_text(encoding="utf-8") for f in (V, S)}
            try:
                for f, a, b in edits:
                    text = (root / f).read_text(encoding="utf-8")
                    if text.count(a) != 1:
                        raise SystemExit("HARNESS: %s: an edit matched %d times" % (name, text.count(a)))
                    (root / f).write_text(text.replace(a, b), encoding="utf-8")
                r = subprocess.run([sys.executable, "-I", V], cwd=root, capture_output=True, text=True, timeout=600)
                lines = r.stdout.splitlines()
                arm = [l for l in lines if ("two completed runs" in l or "two runs that" in l) and l.split()[0] in ("ok", "FAIL", "UNVER")]
                red = [l for l in lines if l.startswith("FAIL")]
                loaded = "Traceback" not in r.stderr and any(l.startswith("RESULT=") for l in lines) and len(arm) == 1
                got = (r.returncode, arm[0].split()[0]) if loaded else "NOT_LOADED"
                kept = len(list(elsewhere.iterdir()))
            finally:
                for f, text in before.items():
                    (root / f).write_text(text, encoding="utf-8")
                for d in elsewhere.iterdir():
                    shutil.rmtree(d)
            total += 1
            good += got == (code, word)
            print("%-4s %-56s validator exit %s, arm %s" % ("same" if got == (code, word) else "DIFF", name, *(got if loaded else ("?", got))))
            print("       arm: %s" % (arm[0][6:200] if arm else "-"))
            for l in red:
                print("       red: %s" % l[6:170])
            if kept:
                print("       copies found in the other directory after the whole validator: %d" % kept)
    finally:
        for t in trees.values():
            subprocess.run(["git", "-C", str(repo), "worktree", "remove", "--force", str(t)], capture_output=True)
        shutil.rmtree(top, ignore_errors=True)
    print("RESULT=%s (%d of %d)" % ("SAME" if good == total else "DIFFERENT", good, total))
    return 0 if good == total else 1

sys.exit(main())
