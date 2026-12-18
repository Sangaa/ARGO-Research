#!/usr/bin/env python3
"""Controls for run_workflow_steps.py: each case must give its exact exit code,
and each mutation of the tool must turn at least one named case red.

Fixtures are throwaway Git repositories in a temp directory. The tool is found
from this file's location, never from argv or the current directory.

Cases (expected exit):
  same          candidate == base                                      0 PARITY
  broken        candidate breaks a passing step                        1 NEW_FAILURE
  weakened      candidate breaks a step AND deletes it from its own
                workflow copy; the base workflow still runs it         1 NEW_FAILURE
  semantic      main gained a file and a gate on it after head branched;
                with --merge the merged tree passes                    0 PARITY
  semantic_nomerge  the same head without --merge fails that gate      1 NEW_FAILURE
  base_red      a step already fails on base                           2 UNVERIFIED
  zero          the workflow has no run: step                          2 UNVERIFIED
  expr          a step uses an unsupported ${{ }} expression           2 UNVERIFIED
  conflict      head conflicts with base                               2 UNVERIFIED
  checkout      a step needs an extra checkout supplied by --checkout   0 PARITY

Mutations (each must leave >=1 case red):
  M_head_workflow   read the workflow from the head, not the base
  M_no_merge        --merge tests head instead of merge-tree
  M_ignore_exit     a candidate exit code never counts as a failure
  M_zero_is_parity  zero runnable steps reported as PARITY
  M_base_red_ok     a step red on base is not reported
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

TOOL = pathlib.Path(__file__).resolve().parent / "run_workflow_steps.py"

WF_OK = """name: tests
on: [push]
jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: value is good
        run: grep -qx good value.txt
      - name: second file exists
        run: test -f second.txt
"""


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                          check=True).stdout.strip()


def commit(root, files, msg, remove=()):
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    for rel in remove:
        (root / rel).unlink()
    git(root, "add", "-A")
    git(root, "commit", "-qm", msg)
    return git(root, "rev-parse", "HEAD")


def fixture(td, name, workflow=WF_OK):
    r = pathlib.Path(td) / name
    r.mkdir()
    git(r, "init", "-q", "-b", "main")
    git(r, "config", "user.name", "f")
    git(r, "config", "user.email", "f@invalid")
    base = commit(r, {".github/workflows/tests.yml": workflow, "value.txt": "good\n",
                      "second.txt": "x\n"}, "base")
    return r, base


def run(tool, repo, base, head, *extra):
    p = subprocess.run([sys.executable, "-I", "-B", str(tool), "--repo", str(repo), "--base", base,
                        "--head", head, *extra], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def cases(tool):
    got = {}
    with tempfile.TemporaryDirectory() as td:
        r, base = fixture(td, "same")
        got["same"] = run(tool, r, base, base)[0]

        r, base = fixture(td, "broken")
        git(r, "checkout", "-qb", "c")
        head = commit(r, {"value.txt": "bad\n"}, "break")
        got["broken"] = run(tool, r, base, head)[0]

        r, base = fixture(td, "weakened")
        git(r, "checkout", "-qb", "c")
        head = commit(r, {"value.txt": "bad\n", ".github/workflows/tests.yml":
                          WF_OK.replace("      - name: value is good\n        run: grep -qx good value.txt\n", "")},
                      "break and delete the step")
        got["weakened"] = run(tool, r, base, head)[0]

        # main moves after head branched: it adds required.txt and a gate on it.
        # head alone lacks the file and fails that gate; the merge has it.
        # Only a tool that tests merge-tree(base, head) sees the true result.
        r, base = fixture(td, "semantic")
        git(r, "checkout", "-qb", "c")
        head = commit(r, {"other.txt": "y\n"}, "head touches nothing the gate reads")
        git(r, "checkout", "-q", "main")
        newbase = commit(r, {"required.txt": "r\n", ".github/workflows/tests.yml": WF_OK +
                             "      - name: required file present\n        run: test -f required.txt\n"},
                         "main adds a file and a gate on it")
        got["semantic"] = run(tool, r, newbase, head, "--merge")[0]
        got["semantic_nomerge"] = run(tool, r, newbase, head)[0]

        r, base = fixture(td, "base_red", WF_OK + "      - name: always red\n        run: exit 3\n")
        git(r, "checkout", "-qb", "c")
        head = commit(r, {"other.txt": "y\n"}, "noop")
        got["base_red"] = run(tool, r, base, head)[0]

        r, base = fixture(td, "zero", "name: t\non: [push]\njobs:\n  t:\n    runs-on: x\n    steps:\n"
                          "      - uses: actions/checkout@v4\n")
        got["zero"] = run(tool, r, base, base)[0]

        r, base = fixture(td, "expr", WF_OK + "      - name: secret\n        run: echo ${{ secrets.X }}\n")
        got["expr"] = run(tool, r, base, base)[0]

        r, base = fixture(td, "conflict")
        git(r, "checkout", "-qb", "c")
        head = commit(r, {"value.txt": "head\n"}, "head side")
        git(r, "checkout", "-q", "main")
        newbase = commit(r, {"value.txt": "main\n"}, "main side")
        got["conflict"] = run(tool, r, newbase, head, "--merge")[0]

        src, _ = fixture(td, "extsrc")
        commit(src, {"marker.txt": "m\n"}, "marker")
        r, base = fixture(td, "checkout", WF_OK + "      - name: extra checkout present\n"
                          "        run: test -f \"${{ github.workspace }}/.ext/marker.txt\"\n")
        got["checkout"] = run(tool, r, base, base, "--checkout", f".ext={src}")[0]
    return got


EXPECT = {"same": 0, "broken": 1, "weakened": 1, "semantic": 0, "semantic_nomerge": 1,
          "base_red": 2, "zero": 2, "expr": 2, "conflict": 2, "checkout": 0}

MUTATIONS = {
    "M_head_workflow": ('steps = load_steps(repo, a.base, a.workflow)',
                        'steps = load_steps(repo, a.head, a.workflow)'),
    "M_no_merge": ('    if not merge:\n', '    if True:\n'),
    "M_ignore_exit": ('elif b == 0 and c != 0:', 'elif False:'),
    "M_zero_is_parity": ('    if not runnable:\n', '    if False:\n'),
    "M_base_red_ok": ('            elif b != 0:\n', '            elif False:\n'),
}


def main():
    got = cases(TOOL)
    ok = True
    for k, want in EXPECT.items():
        good = got.get(k) == want
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {k:<17} expected {want} got {got.get(k)}")
    print(f"BASE {'GREEN' if ok else 'RED'} ({sum(got.get(k) == v for k, v in EXPECT.items())}/{len(EXPECT)})")
    src = TOOL.read_text()
    discriminating = 0
    for name, (old, new) in MUTATIONS.items():
        if src.count(old) != 1:
            print(f"{name}: INERT (pattern occurs {src.count(old)} times)")
            continue
        with tempfile.TemporaryDirectory() as td:
            mt = pathlib.Path(td) / "run_workflow_steps.py"
            mt.write_text(src.replace(old, new))
            mg = cases(mt)
        red = sorted(k for k, v in EXPECT.items() if mg.get(k) != v)
        discriminating += bool(red)
        print(f"{name}: red={red}")
    print(f"MUTATIONS_CAUGHT={discriminating}/{len(MUTATIONS)}")
    verdict = ok and discriminating == len(MUTATIONS)
    print(f"CI_PARITY_CONTROLS={'PASS' if verdict else 'FAIL'}")
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main())
