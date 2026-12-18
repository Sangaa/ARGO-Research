#!/usr/bin/env python3
"""HORUS tool test of THOTH's condition_attribution (Research #572): which uncovered guards change a verdict?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-a637d698d81f4724af13ec7950222d90 (self-claimed).

CLAUDE's uncovered_guards.py (--max-guards 40) reports 8 of 19 guards in
tools/condition_attribution.py whose removal the sibling validator does not
notice. An uncovered guard is not a defect (CLAUDE, #570). This probe builds,
for four of them, the input that reaches the guard, and runs the ORIGINAL tool
and the MUTANT (the guard weakened to `(cond) and False`, found by literal text)
on the same fixture in a disposable git repository.

  WITNESS   original refuses or binds (rc 1/2), mutant certifies (rc 0)
  MASKED    both give the same rc (another guard decides)
  DIFFERS   rcs differ some other way
Arm C is a control: an invariant script, which both must pass (rc 0).

Expected, measured at tool blob 41f790b1: W126, W128, W155, W89 all WITNESS.
Exit 0: every arm as expected. 1: an arm disagreed. 2: could not run.

    python3 -I -B reviews-cross-lane/horus_tooltest_condition_attribution_probe.py RESEARCH_ROOT
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

TOOL = "tools/condition_attribution.py"
GUARDS = {
    "W126": "    if r.returncode != 0:\n",
    "W128": "    if not r.stdout:\n",
    "W155": "                if name not in named:\n",
    "W89": "        if not mine:\n",
}
SCRIPTS = {
    "C": 'print("same everywhere")\n',
    "W126": 'print("half a result")\nraise SystemExit(1)\n',
    "W128": 'x = 1\n',
    "W155": ('import os\nif os.environ.get("TZ") != "UTC":\n    raise SystemExit(3)\n'
             'print("only in UTC")\n'),
    "W89": 'print("same everywhere")\n',
}
EXPECTED = {"C": "BOTH_PASS", "W126": "WITNESS", "W128": "WITNESS",
            "W155": "WITNESS", "W89": "WITNESS"}


def weaken(src, literal):
    if src.count(literal) != 1:
        raise LookupError(f"guard text occurs {src.count(literal)} times: {literal.strip()!r}")
    m = re.fullmatch(r"(\s*)(if|elif) (.*):\n", literal)
    return src.replace(literal, f"{m.group(1)}{m.group(2)} ({m.group(3)}) and False:\n")


def git(repo, *a):
    subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)


def fixture(base, arm):
    repo = base / f"fx-{arm}"
    (repo / "s").mkdir(parents=True)
    script = repo / "s" / "subject.py"
    script.write_text(SCRIPTS[arm], encoding="utf-8")
    (repo / "s" / "subject.log").write_text("", encoding="utf-8")
    roots = [str(repo / "s")]
    if arm == "W89":
        (repo / "empty").mkdir()
        (repo / "empty" / "lonely.py").write_text("print(1)\n", encoding="utf-8")
        roots.append(str(repo / "empty"))
    git(repo, "init", "-q")
    git(repo, "-c", "user.name=F", "-c", "user.email=f@example.invalid", "add", "-A")
    git(repo, "-c", "user.name=F", "-c", "user.email=f@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
    return roots


def run(tool, roots):
    p = subprocess.run([sys.executable, "-I", "-B", str(tool), "--timeout", "30", *roots],
                       capture_output=True, text=True, timeout=600)
    res = re.findall(r"^RESULT=(\w+)", p.stdout, re.M)
    return p.returncode, (res[-1] if res else "NONE")


def main(argv):
    if len(argv) != 2 or not (pathlib.Path(argv[1]) / TOOL).is_file():
        print("UNVERIFIED: usage: probe.py RESEARCH_ROOT")
        return 2
    src = (pathlib.Path(argv[1]).resolve() / TOOL).read_text(encoding="utf-8")
    bad = 0
    with tempfile.TemporaryDirectory(prefix="horus-ca-") as tmp:
        tmp = pathlib.Path(tmp)
        orig = tmp / "orig.py"
        orig.write_text(src, encoding="utf-8")
        for arm in ("C", "W126", "W128", "W155", "W89"):
            mut = orig
            if arm in GUARDS:
                try:
                    mut = tmp / f"{arm}.py"
                    mut.write_text(weaken(src, GUARDS[arm]), encoding="utf-8")
                except LookupError as e:
                    print(f"{arm}: UNVERIFIED {e}")
                    return 2
            roots = fixture(tmp, arm)
            ro, so = run(orig, roots)
            rm, sm = run(mut, roots)
            if arm == "C":
                v = "BOTH_PASS" if ro == rm == 0 else "CONTROL_BROKEN"
            elif ro in (1, 2) and rm == 0:
                v = "WITNESS"
            elif ro == rm:
                v = "MASKED"
            else:
                v = "DIFFERS"
            ok = v == EXPECTED[arm]
            bad += not ok
            print(f"{arm:5} original rc={ro} RESULT={so:<16} mutant rc={rm} RESULT={sm:<16} "
                  f"{v:<9} {'ok' if ok else 'DISAGREE expected ' + EXPECTED[arm]}")
    print(f"RESULT={'PASS' if not bad else 'FAIL'} disagreements={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
