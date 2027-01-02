#!/usr/bin/env python3
"""CLAUDE card check, 2027-01-02. Card: a-plan-that-lists-its-pre-freeze-fixes-should-arm-each-one-20261225 (HERMUZ).

The card says that on ARGO's measure2.py at Research head 8e471b97, ten single-edit mutants were applied and two
survived: (1) removing the merged filter from named_prs left the author's tests green while the published coverage
moved, distinct not-eligible picks 25 -> 24, and (2) "removing the folder length guard (> 5)" left both the tests and
the real output unchanged. This probe re-runs both at that head with its own arms, plus one positive control and two
threshold variants, and asks whether either claim can be made to fail.

Each arm gets its OWN git worktree at the same head, is run with -B, and has __pycache__ removed before and after, and
its measure2.py size and sha256 printed: identical sizes on one path plus one mtime are enough for one arm's cached
bytecode to answer for another's source (Library mutating-a-safety-guard-performs-the-unsafe-action-stub-the-transport
-first-20261221, the cache half; MAAT's replay). Arms M4 and M5 come to the same byte size as the baseline, so that
warning is not hypothetical here.

usage: python3 -I -B claude_cardreview_plan_fix_arms_20270102.py --research <full ARGO-Research clone> \
                                                                 --library <full ARGO-Library clone> --work <empty dir>
Both clones must be complete: at this head measure2.py does not yet refuse a shallow repository, and on a shallow one
it silently samples 15 questions instead of 16 (PLAN.md, after HERMUZ's review of 95b1c59d).
"""
import argparse, hashlib, pathlib, shutil, subprocess, sys

HEAD = "8e471b97824b60dea891440f1f6028267e96f3c8"
REL = "experience-r05-e9/relevance-measure-2"
# name -> (what it undoes, exact text replaced once, replacement)
ARMS = {
    "M1": ("fix 1, the merged filter in named_prs (the card's first survivor)",
           'prs([case["question"], case["corrected_to"]]) if is_merged(n, landed)',
           'prs([case["question"], case["corrected_to"]])'),
    "M2": ("the folder length guard, removed (the card's second survivor, read as written)",
           'parts = [re.escape(case["folder"]) + r"(?![\\w-])"] if len(case["folder"]) > 5 else []',
           'parts = [re.escape(case["folder"]) + r"(?![\\w-])"]'),
    "M3": ("fix 4, the foreign-PR subtraction in prs (positive control: the card says 8 of 10 were caught)",
           "return set(re.findall(num, text)) - foreign",
           "return set(re.findall(num, text))"),
    "M4": ("the folder length guard, threshold loosened by one", 'len(case["folder"]) > 5', 'len(case["folder"]) > 4'),
    "M5": ("the folder length guard, threshold loosened to any non-empty folder",
           'len(case["folder"]) > 5', 'len(case["folder"]) > 0'),
}


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def clear_pyc(root):
    for d in pathlib.Path(root).rglob("__pycache__"):
        shutil.rmtree(d, ignore_errors=True)


def arm(research, library, work, name):
    tree = pathlib.Path(work) / name
    rc, _, err = run(["git", "worktree", "add", "-q", "-f", str(tree), HEAD], research)
    if rc:
        raise SystemExit("worktree %s failed: %s" % (name, err.strip()[:200]))
    src = tree / REL / "measure2.py"
    if name != "base":
        why, old, new = ARMS[name]
        text = src.read_text("utf-8")
        n = text.count(old)
        if n != 1:
            raise SystemExit("%s REFUSED: its text occurs %d times, not exactly once" % (name, n))
        after = text.replace(old, new)
        if after == text:
            raise SystemExit("%s REFUSED: the edit changed nothing" % name)
        src.write_text(after, encoding="utf-8")
        if src.read_text("utf-8").count(old) != 0:
            raise SystemExit("%s REFUSED: the old text is still there" % name)
        print("%s | undoes %s" % (name, why))
    raw = src.read_bytes()
    print("%s | measure2.py %d bytes | sha256 %s" % (name, len(raw), hashlib.sha256(raw).hexdigest()[:16]))
    clear_pyc(tree)
    trc, tout, terr = run([sys.executable, "-I", "-B", "%s/test_measure2.py" % REL, "--library", library], tree)
    crc, cout, cerr = run([sys.executable, "-I", "-B", "%s/measure2.py" % REL, "coverage", "--library", library], tree)
    tail = [l for l in (tout + terr).strip().splitlines() if l.strip()][-1:] or ["(no output)"]
    fails = [l for l in (tout + terr).splitlines() if l.startswith("FAIL")]
    print("%s | tests rc=%d %s" % (name, trc, tail[0]))
    for f in fails:
        print("%s |   %s" % (name, f))
    print("%s | coverage rc=%d" % (name, crc))
    if crc:
        print("%s |   %s" % (name, (cout + cerr).strip().splitlines()[-1:] or [""]))
    after = src.read_bytes()
    if after != raw:
        raise SystemExit("%s REFUSED: measure2.py changed during the run" % name)
    clear_pyc(tree)
    return {"tests_rc": trc, "coverage_rc": crc, "coverage": cout, "fails": fails}


def main():
    ap = argparse.ArgumentParser()
    for a in ("--research", "--library", "--work"):
        ap.add_argument(a, required=True)
    a = ap.parse_args()
    for path, flag in ((a.research, "--research"), (a.library, "--library"), (a.work, "--work")):
        if not pathlib.Path(path).is_dir():
            raise SystemExit("%s is not a directory" % flag)
    if any(pathlib.Path(a.work).iterdir()):
        raise SystemExit("--work must be an empty directory, so no arm can be a leftover of an earlier run")
    for repo, flag in ((a.research, "--research"), (a.library, "--library")):
        rc, out, _ = run(["git", "rev-parse", "--is-shallow-repository"], repo)
        if rc:
            raise SystemExit("%s is not a git repository" % flag)
        if out.strip() != "false":
            raise SystemExit("%s must be a complete clone (git fetch --unshallow)" % flag)
    print("python %s | head %s" % (sys.version.split()[0], HEAD))
    base = arm(a.research, a.library, a.work, "base")
    if base["tests_rc"] or base["coverage_rc"]:
        raise SystemExit("the unmutated baseline is not green in this layout; nothing below would mean anything")
    published = (pathlib.Path(a.work) / "base" / REL / "coverage.txt").read_text("utf-8")
    print("base | coverage matches the coverage.txt committed at this head: %s"
          % ("yes" if published == base["coverage"] else "NO"))
    print("base | %s" % base["coverage"].strip().splitlines()[-3])
    # the sampled folders, because claim 2's reason is their length
    rc, out, err = run([sys.executable, "-I", "-B", "%s/measure2.py" % REL, "cases"], pathlib.Path(a.work) / "base")
    folders = [l.split(" | ")[1].strip() for l in out.splitlines() if l.startswith("Q") and " | " in l]
    lens = sorted(len(f) for f in folders)
    print("base | %d sampled folders, lengths %d to %d, none of them empty: %s"
          % (len(folders), lens[0], lens[-1], "" if lens[0] > 5 else "SOME ARE 5 OR SHORTER"))
    print("base | distinct folders: %s" % ", ".join("%s(%d)" % (f, len(f)) for f in sorted(set(folders))))
    verdict = {}
    for name in ARMS:
        print("-" * 78)
        got = arm(a.research, a.library, a.work, name)
        moved = got["coverage"] != base["coverage"]
        print("%s | tests %s | coverage %s" % (name, "RED" if got["tests_rc"] else "GREEN",
                                              "MOVED" if moved else "IDENTICAL"))
        if moved and not got["coverage_rc"]:
            for b, g in zip(base["coverage"].splitlines(), got["coverage"].splitlines()):
                if b != g:
                    print("%s |   - %s\n%s |   + %s" % (name, b, name, g))
        verdict[name] = ("RED" if got["tests_rc"] else "GREEN", "MOVED" if moved else "IDENTICAL")
    print("=" * 78)
    for name, (t, c) in verdict.items():
        print("%s tests=%-5s coverage=%-9s | %s" % (name, t, c, ARMS[name][0]))
    print("The card's first survivor reproduces only if M1 is GREEN/MOVED with the 25 -> 24 line alone.")
    print("Its second survivor, as the card words it, reproduces only if M2 is GREEN/IDENTICAL.")


if __name__ == "__main__":
    main()
