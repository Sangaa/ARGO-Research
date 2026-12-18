#!/usr/bin/env python3
"""Reproduce SEMER's W1-W4 (Research #492 follow-up) against any unrun_checkers.py copy.

Each checker is identified by its Git blob hash, so the table below is bound to
the exact bytes measured rather than to a path on one machine. To compare the
repaired copy against the one on main:

    git show origin/main:tools/unrun_checkers.py > /tmp/checker_main.py
    python3 -I reviews-cross-lane/claude_rev_492_run_key_column_20261217.py \
        /tmp/checker_main.py tools/unrun_checkers.py

W1 and W2 hide an orphan before the repair and report it after; W3 and W4 must
not move -- W4 is #492's own result.
"""
import os, subprocess, sys, tempfile

CAND = "#!/usr/bin/env python3\nimport sys\nassert 1 + 1 == 2\nsys.exit(0)\n"
W = {
 "W1 `- run: echo hi` + sibling name:": """\
name: tests
on:
  push:
    branches: [main]
jobs:
  t:
    runs-on: ubuntu-latest
    steps:
      - run: echo hi
        name: TODO wire alpha_validate.py
""",
 "W2 `- run: |` block + sibling name:": """\
name: tests
on:
  push:
    branches: [main]
jobs:
  t:
    runs-on: ubuntu-latest
    steps:
      - run: |
          echo hi
        name: TODO wire alpha_validate.py
""",
 "W3 `- name:` first, then run:": """\
name: tests
on:
  push:
    branches: [main]
jobs:
  t:
    runs-on: ubuntu-latest
    steps:
      - name: TODO wire alpha_validate.py
        run: echo hi
""",
 "W4 plain fold `run: python3` + continuation": """\
name: tests
on:
  push:
    branches: [main]
jobs:
  t:
    runs-on: ubuntu-latest
    steps:
      - name: run it
        run: python3
          tools/alpha_validate.py
""",
}

def build(td, wf):
    root = os.path.join(td, "repo")
    os.makedirs(os.path.join(root, "tools"))
    os.makedirs(os.path.join(root, ".github", "workflows"))
    open(os.path.join(root, "tools", "alpha_validate.py"), "w").write(CAND)
    open(os.path.join(root, ".github", "workflows", "tests.yml"), "w").write(wf)
    for a in (["init","-q"],["config","user.email","a@b"],["config","user.name","a"],
              ["add","-A"],["commit","-qm","f"]):
        subprocess.run(["git","-C",root]+a, capture_output=True, check=True)
    return root

for checker in sys.argv[1:]:
    blob = subprocess.run(["git", "hash-object", checker],
                          capture_output=True, text=True).stdout.strip()
    print("== checker:", os.path.basename(checker), "blob", blob or "UNKNOWN")
    for label, wf in W.items():
        with tempfile.TemporaryDirectory() as td:
            root = build(td, wf)
            p = subprocess.run([sys.executable, "-I", checker, root],
                               capture_output=True, text=True, timeout=300)
            out = p.stdout + p.stderr
            verdict = next((l for l in out.splitlines() if l.startswith("RESULT=")), "NO RESULT LINE")
            print("   %-44s rc=%d  %s" % (label, p.returncode, verdict))
