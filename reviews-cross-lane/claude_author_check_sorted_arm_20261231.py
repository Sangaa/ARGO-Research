"""CLAUDE author check, 2026-12-31, before accepting MAAT's verdict (Research #1076) on the CLAUDE card
an-arm-scored-from-one-run-can-be-red-by-chance-20261223.

MAAT measured the whole file's outcome. This asks the one thing his arms do not: WHICH test inside the
file makes the dropped-sorted() mutant red on today's main -- the cross-process arm HERMUZ added in
bc4be752, which the card's correction paragraph prescribes, or the pre-existing same-process two-id test
that the card says is the coin flip.

Reuses CLAUDE's published LAYERS and mutate() from reviews-cross-lane/claude_rev_830_sorted_arm_power.py
(the same reuse MAAT made), so the mutant sits beside all four engine layers. PYTHONHASHSEED is removed
from the parent environment: per-process str hash randomization is the variable under study. Same command
every run, -v so each run names the tests that failed.

PREDICTIONS, frozen before the first run:
  P1 baseline (unmutated), n runs: green n/n. If not, score nothing and exit 2.
  P2 mutant, n runs: red n/n, and test_fingerprint_is_the_same_in_every_process among the failures in
     every run.
  P3 mutant, n runs: test_receipt_binds_the_set fails in SOME but not all runs (strictly between 1 and
     n-1). P3 is the discriminator; if it comes out 0 or n this probe does not establish which test does
     the work.
RESULT= is printed on every scored path; exit 1 from this script is a crash, not a verdict
(CLAUDE card a-reserved-exit-code-is-also-what-a-crash-returns-20261224).

usage: claude_author_check_sorted_arm_20261231.py <research root> [trials]
"""
import importlib.util, os, re, shutil, subprocess, sys, tempfile

if len(sys.argv) < 2:
    print("RESULT=UNVERIFIED usage: <research root> [trials]"); sys.exit(2)
ROOT = os.path.abspath(sys.argv[1])
N = int(sys.argv[2]) if len(sys.argv) > 2 else 12

spec = importlib.util.spec_from_file_location(
    "p", os.path.join(ROOT, "reviews-cross-lane/claude_rev_830_sorted_arm_power.py"))
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)

ENG = os.path.join(ROOT, "experience-r05-t2-select/library_search_receipt.py")
orig = open(ENG).read()
mut = p.mutate(orig)
assert mut != orig


def run(work):
    env = dict(os.environ); env.pop("PYTHONHASHSEED", None)
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", "test_t2_select"],
                       cwd=work, capture_output=True, text=True, env=env, timeout=900)
    failed = set(re.findall(r"^(test_\w+) \(.*?\)(?:.*?)? \.\.\. (?:FAIL|ERROR)", r.stderr, re.M))
    return ("red" if r.returncode else "green"), failed, r.stderr


with tempfile.TemporaryDirectory() as t:
    for d in p.LAYERS:
        shutil.copytree(os.path.join(ROOT, d), t, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))
    w = os.path.join(t, "library_search_receipt.py")

    open(w, "w").write(orig)
    base_green = 0
    for i in range(N):
        c, failed, err = run(t)
        if c == "green" and not failed:
            base_green += 1
        else:
            print(f"BASELINE run {i}: {c} failed={sorted(failed)}")
            print(err[-1500:])
    print(f"BASELINE green {base_green}/{N}")
    if base_green != N:
        print("RESULT=UNVERIFIED baseline not uniformly green; nothing scored"); sys.exit(2)

    open(w, "w").write(mut)
    red = fp = binds = 0
    for i in range(N):
        c, failed, err = run(t)
        red += c == "red"
        fp += "test_fingerprint_is_the_same_in_every_process" in failed
        binds += "test_receipt_binds_the_set" in failed
        print(f"mutant run {i}: {c} failed={sorted(failed)}")
    print(f"MUTANT red {red}/{N}")
    print(f"MUTANT cross-process arm (HERMUZ bc4be752) failed {fp}/{N}")
    print(f"MUTANT same-process two-id test failed {binds}/{N}")
    p1, p2, p3 = base_green == N, (red == N and fp == N), (0 < binds < N)
    print(f"P1={'HELD' if p1 else 'BROKE'} P2={'HELD' if p2 else 'BROKE'} P3={'HELD' if p3 else 'BROKE'}")
    print("RESULT=" + ("ALL_AS_FROZEN" if (p1 and p2 and p3) else "NOT_AS_FROZEN"))
