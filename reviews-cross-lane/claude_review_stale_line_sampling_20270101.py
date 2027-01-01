"""Independent check of ARGO's card a-correction-that-cites-an-older-merge-shows-the-line-was-stale-20261225 (CLAUDE, 2027-01-01).

The card says its sampling rule "left 16 cases ... they come from 7 rows and 14 commits". The sampler that produced them,
experience-r05-e9/relevance-measure-2/measure2.py, ALSO caps its own output at QUESTIONS = 16, so the published count and the
cap are the same number and the count cannot be read until the cap is lifted. Prediction written before the run: the pre-slice
yield is MORE than 16, i.e. 16 is the cap. Arms:

  A0  pristine                                  the published count
  A1  QUESTIONS = 100000                        the yield with the cap lifted  -> settles cap vs yield
  A1b QUESTIONS = 5 (known positive)            must print 5, else the QUESTIONS edit is inert
  A2  A1 + behind() without merged(n)           does "main already held the cited merge" bind?
  A3  A1 + cases() without dedupe()             does the same-commit dedupe bind?
  C   over A0's output                          distinct commits and distinct (file, folder) rows

Every arm is a single exact string replacement asserted to match once, applied to the file in its own tree beside the family it
imports, never in a temp dir; the file is restored from a pristine copy and re-hashed between arms.

usage: python3 -I -B reviews-cross-lane/claude_review_stale_line_sampling_20270101.py --worktree <clean checkout of
       ARGO-Research at a0eb72a2d31f0f18bd34a41c76e4b553cc7a69e4>
"""
import argparse, hashlib, re, shutil, subprocess, sys
from pathlib import Path

CARD_HEAD = "a0eb72a2d31f0f18bd34a41c76e4b553cc7a69e4"
REL = "experience-r05-e9/relevance-measure-2/measure2.py"
PRISTINE_SHA256 = "d171c15cc90dc7cbcd8330a33313b64ac129ac375a24476eda6b4084a67169b5"

CAP = ("QUESTIONS = 16", "QUESTIONS = 100000")
CAP5 = ("QUESTIONS = 16", "QUESTIONS = 5")
NOMERGED = ("    had = {n for n in prs(new) - prs(old) if merged(n)}", "    had = {n for n in prs(new) - prs(old)}")
NODEDUPE = ("    return dedupe(out)[:QUESTIONS]", "    return out[:QUESTIONS]")


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def patch(path, *pairs):
    text = Path(path).read_text("utf-8")
    for old, new in pairs:
        if text.count(old) != 1:
            raise SystemExit("arm is inert: %r occurs %d times, not once" % (old, text.count(old)))
        text = text.replace(old, new)
    Path(path).write_text(text, "utf-8")


def run_cases(wt):
    p = subprocess.run([sys.executable, "-I", "-B", REL, "cases"], cwd=wt, capture_output=True, text=True)
    if p.returncode:
        raise SystemExit("cases failed: %s" % p.stderr.strip()[:300])
    return [l for l in p.stdout.splitlines() if re.match(r"^Q\d", l)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worktree", required=True)
    a = ap.parse_args()
    wt = Path(a.worktree).resolve()
    head = subprocess.run(["git", "-C", str(wt), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != CARD_HEAD:
        raise SystemExit("worktree is at %s, the card names %s" % (head[:8], CARD_HEAD[:8]))
    target, keep = wt / REL, wt / (REL + ".pristine")
    if sha256(target) != PRISTINE_SHA256:
        raise SystemExit("measure2.py is not the blob this review measured")
    shutil.copyfile(target, keep)
    out = {}
    try:
        for name, pairs in (("A0 pristine", ()), ("A1 cap lifted", (CAP,)), ("A1b cap=5 known positive", (CAP5,)),
                            ("A2 cap lifted, merged() removed", (CAP, NOMERGED)),
                            ("A3 cap lifted, dedupe bypassed", (CAP, NODEDUPE))):
            shutil.copyfile(keep, target)
            if sha256(target) != PRISTINE_SHA256:
                raise SystemExit("restore failed before %s" % name)
            if pairs:
                patch(target, *pairs)
                if sha256(target) == PRISTINE_SHA256:
                    raise SystemExit("arm %s changed nothing" % name)
            lines = run_cases(wt)
            out[name] = lines
            print("%-34s %d cases" % (name, len(lines)))
        shutil.copyfile(keep, target)
        if sha256(target) != PRISTINE_SHA256:
            raise SystemExit("restore failed at the end")
    finally:
        if keep.exists():
            shutil.copyfile(keep, target)
            keep.unlink()
    rows, commits = set(), set()
    for l in out["A0 pristine"]:
        q, sha, rest = l.split(" ", 2)
        commits.add(sha)
        f, folder = rest.split(" | ")[0].strip(), rest.split(" | ")[1].strip()
        rows.add((f, folder))
    print("C  over A0: %d distinct commits, %d distinct (file, folder) rows" % (len(commits), len(rows)))
    print()
    print("cap vs yield: %s" % ("16 is the CAP, the yield is larger" if len(out["A1 cap lifted"]) > len(out["A0 pristine"])
                               else "the cap is inert here; 16 is the rule's own yield"))
    if len(out["A1b cap=5 known positive"]) != 5:
        raise SystemExit("known positive did not fire: the QUESTIONS edit does not reach the slice")
    print("merged() binds: %d -> %d" % (len(out["A2 cap lifted, merged() removed"]), len(out["A1 cap lifted"])))
    print("dedupe() binds: %d -> %d" % (len(out["A3 cap lifted, dedupe bypassed"]), len(out["A1 cap lifted"])))


if __name__ == "__main__":
    main()
