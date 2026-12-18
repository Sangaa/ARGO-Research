#!/usr/bin/env python3
"""
Arms for claude_rev_absolute_path_subjects.py.

A probe that cannot reach a failing exit is not a guard, and a probe that
reaches one for any input is not a measurement. Each arm below builds its OWN
fixture repository pair in its own temporary directory, so no arm perturbs what
another reads, and asserts the subject's exit code -- never its text, which can
stay derived-looking while the predicate under it has been reverted.

  1  no arguments                       -> 2  (a verdict needs an input)
  2  the two trees are the same commit  -> 2  (nothing diverges)
  3  the divergent tree is not a repo   -> 2
  4  the absent path exists             -> 2  (the absent arm would be inert)
  5  population empty                   -> 2  (never PASS over nothing)
  6  a tracked .py does not parse       -> 2  (never dropped silently)
  7  MUST FAIL: a member that answers differently with no identity  -> 1
  8  a member that pins a revision in its own source                -> 0
  9  a member that refuses at the divergent tree                    -> 0

Usage: claude_rev_absolute_path_subjects_arms.py <path-to-subject>
"""
import os, pathlib, shutil, subprocess, sys, tempfile

def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)

def mkrepo(root, name, files):
    root.mkdir(parents=True, exist_ok=True)
    for rel, body in files.items():
        f = root / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(body)
    sh("git", "init", "-q", ".", cwd=root)
    sh("git", "remote", "add", "origin", f"https://example.invalid/{name}.git", cwd=root)
    sh("git", "add", "-A", cwd=root)
    sh("git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "f", cwd=root)
    return sh("git", "rev-parse", "HEAD", cwd=root).stdout.strip()

NAME = "fixture-tree"
LIT = f"/home/claude/{NAME}"

def run(subject, p, d, nx, extra=()):
    r = sh(sys.executable, "-I", str(subject), str(p), str(d), str(nx), *extra)
    return r.returncode, r.stdout

def main():
    # Arm 1 below requires the SUBJECT to refuse a missing input with rc=2. This file
    # enforced that rule and broke it: with no argument of its own it raised IndexError
    # and exited 1, which is "a failing exit for any input" -- the second half of the
    # defect its own docstring names. The eighteen sibling arms files in this directory
    # refuse cleanly; this is the same guard, in the same shape.
    if len(sys.argv) != 2:
        print("UNVERIFIED: usage: %s <path-to-subject>" % pathlib.Path(sys.argv[0]).name,
              file=sys.stderr)
        return 2
    subject = pathlib.Path(sys.argv[1]).resolve()
    if not subject.is_file():
        print("UNVERIFIED: subject not a file: %s" % subject, file=sys.stderr)
        return 2
    results = []

    # 1 -- zero input
    rc = sh(sys.executable, "-I", str(subject)).returncode
    results.append(("1 no arguments", 2, rc))

    base = pathlib.Path(tempfile.mkdtemp(prefix="aps_arms_"))

    def pair(tag, p_files, d_files, extra_tracked=None):
        """Two fixture repositories differing only as the caller says."""
        a, b = base / tag / "P", base / tag / "D"
        f1 = dict(p_files); f2 = dict(d_files)
        if extra_tracked:
            f1.update(extra_tracked); f2.update(extra_tracked)
        mkrepo(a, NAME, f1); mkrepo(b, NAME, f2)
        return a, b, base / tag / "absent"

    # the member under test in arms 2-7: reads a data file from the literal and
    # prints it, with no identity of the tree anywhere in the output.
    silent = {"probe.py": f'print(open("{LIT}/data.txt").read().strip())\n'}

    # 2 -- same commit on both sides: build one repo and hand it to itself
    a = base / "same" / "P"; mkrepo(a, NAME, {**silent, "data.txt": "x\n"})
    rc, _ = run(subject, a, a, base / "same" / "absent")
    results.append(("2 both trees the same commit", 2, rc))

    # 3 -- divergent side is not a repository
    a, b, nx = pair("notrepo", {**silent, "data.txt": "x\n"}, {**silent, "data.txt": "y\n"})
    shutil.rmtree(b / ".git")
    rc, _ = run(subject, a, b, nx)
    results.append(("3 divergent tree is not a repository", 2, rc))

    # 4 -- the absent path exists, so the absent arm would prove nothing
    a, b, nx = pair("nxexists", {**silent, "data.txt": "x\n"}, {**silent, "data.txt": "y\n"})
    nx.mkdir(parents=True, exist_ok=True)
    rc, _ = run(subject, a, b, nx)
    results.append(("4 the absent path exists", 2, rc))

    # 5 -- no member carries an absolute literal at all
    a, b, nx = pair("empty", {"probe.py": "print(1)\n"}, {"probe.py": "print(2)\n"})
    rc, out = run(subject, a, b, nx)
    results.append(("5 population empty", 2, rc))

    # 6 -- a tracked .py that does not parse must not be dropped
    a, b, nx = pair("unparsed", {**silent, "data.txt": "x\n", "broken.py": "def (\n"},
                    {**silent, "data.txt": "y\n", "broken.py": "def (\n"})
    rc, _ = run(subject, a, b, nx)
    results.append(("6 a tracked .py does not parse", 2, rc))

    # 7 -- MUST FAIL: answers differently, names no tree
    a, b, nx = pair("silent", {**silent, "data.txt": "x\n"}, {**silent, "data.txt": "y\n"})
    rc, out = run(subject, a, b, nx)
    results.append(("7 MUST FAIL silent different answer", 1, rc))
    arm7_class = "SILENT_DIFFERENT_ANSWER" in out

    # 8 -- pins a revision written in its own source: same answer at both trees
    a_dir, b_dir = base / "pinned" / "P", base / "pinned" / "D"
    head = mkrepo(a_dir, NAME, {"data.txt": "x\n", "placeholder.py": "print(0)\n"})
    pinned = {"probe.py": (
        f'import subprocess\n'
        f'R = "{LIT}"\n'
        f'SNAP = "{head}"\n'
        f'print(subprocess.run(["git","-C",R,"show",SNAP+":data.txt"],'
        f'capture_output=True,text=True).stdout.strip())\n')}
    (a_dir / "probe.py").write_text(pinned["probe.py"])
    sh("git", "add", "-A", cwd=a_dir)
    sh("git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "p", cwd=a_dir)
    shutil.copytree(a_dir, b_dir)
    (b_dir / "data.txt").write_text("y\n")
    sh("git", "add", "-A", cwd=b_dir)
    sh("git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "d", cwd=b_dir)
    rc, out = run(subject, a_dir, b_dir, base / "pinned" / "absent")
    results.append(("8 pinned in its own source", 0, rc))
    arm8_class = "SAME_ANSWER_PINNED" in out

    # 9 -- refuses at the divergent tree
    refusing = {"probe.py": (
        f'import sys\n'
        f'v = open("{LIT}/data.txt").read().strip()\n'
        f'print("value", v)\n'
        f'sys.exit(0 if v == "x" else 1)\n')}
    a, b, nx = pair("refuse", {**refusing, "data.txt": "x\n"},
                    {**refusing, "data.txt": "y\n"})
    rc, out = run(subject, a, b, nx)
    results.append(("9 refuses at the divergent tree", 0, rc))
    arm9_class = "REFUSED_ON_DIVERGENT" in out

    shutil.rmtree(base, ignore_errors=True)

    print("=" * 72)
    print("ARMS")
    print("=" * 72)
    bad = 0
    for name, want, got in results:
        ok = want == got
        bad += not ok
        print(f"  [{'ok' if ok else 'FAIL'}] {name:46} want rc={want} got rc={got}")
    for label, ok in (("arm 7 classified SILENT_DIFFERENT_ANSWER", arm7_class),
                      ("arm 8 classified SAME_ANSWER_PINNED", arm8_class),
                      ("arm 9 classified REFUSED_ON_DIVERGENT", arm9_class)):
        bad += not ok
        print(f"  [{'ok' if ok else 'FAIL'}] {label}")
    print()
    if bad:
        print(f"[FAIL] {bad} arm(s) did not behave as required")
        print("ARMS=FAIL")
        return 1
    print("ARMS=PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())
