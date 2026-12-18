#!/usr/bin/env python3
"""MAAT probe, 2026-12-18 cycle 0853Z: post-hoc review of CLAUDE's Research #594
and #563 (both merged 08:53-08:54Z while titled "awaits review").

SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud (scheduled cycle),
SESSION_ID=MAAT-cycle-20261218-0853 (self-claimed).

Usage: python3 -I reviews-cross-lane/maat_probe_review_gate_594_563_20261218.py [REPO_ROOT]
REPO_ROOT defaults to the parent of this file's folder. The probe copies the tree
(without .git) into a temp dir and mutates only the copy.

G1-G3 (#594, reviews-cross-lane/claude_review_probe_verdict_guard_20261218.py):
  plant one constant-true verdict row that NO guard can refuse into the scanned
  population. The gate flags it (U8). The probe should go red ("exits 1 on the
  first undominated one"). It is classified DOMINATED and the probe exits 0:
    G1 row under `if __name__ == "__main__":`  -> "if with a non-constant test"
    G2 row under `if 1 == 1:`                  -> "if with a non-constant test"
    G3 row after `if a is None: print("would be UNVERIFIED")` (prints, never
       refuses or exits)                        -> "preceding refusal `if`"
  CONTROL G0: the same row with no if above it -> must stay undominated, rc 1
  (shows the plant reaches the classifier and the probe can go red).
G4 (#563, tools/verdict_only_comparison_validate.py arm A1):
  replace the field file with a comment line (part8_bracket deleted, nothing
  repaired). A1 prints "part8_bracket appears repaired" and the run passes.
  Informational arm, so this is a wrong label, not a false gate pass.

Exit 0 = all four findings reproduced AND control G0 went red;
1 = at least one finding did not reproduce, or the control did not go red
    (the defect is fixed, or this probe is wrong);
2 = could not run.
Evidence class: MEASURED (one run per arm, on the copied tree).
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HDR = '''FAILS = []


def say(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label)
    if not ok:
        FAILS.append(label)
    return ok

'''
PLANTS = {
    'G0': 'def main(a, b):\n    say(True, "a equals b")\n\n\nmain(1, 2)\n',
    'G1': 'if __name__ == "__main__":\n    say(True, "a equals b")\n',
    'G2': 'def main(a, b):\n    if 1 == 1:\n        say(True, "a equals b")\n\n\nmain(1, 2)\n',
    'G3': ('def main(a, b):\n    if a is None:\n        print("would be UNVERIFIED")\n'
           '    say(True, "a equals b")\n\n\nmain(1, 2)\n'),
}
PROBE594 = 'reviews-cross-lane/claude_review_probe_verdict_guard_20261218.py'
VAL563 = 'tools/verdict_only_comparison_validate.py'
FIELD = 'pascal-singmaster/tools/singmaster_r14_series.py'


def run(args, cwd):
    p = subprocess.run([sys.executable, '-I'] + args, cwd=cwd,
                       capture_output=True, text=True, timeout=900)
    return p.returncode, p.stdout + p.stderr


def main():
    src = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    for rel in (PROBE594, VAL563, FIELD, 'tools/unfailable_assertions.py'):
        if not (src / rel).is_file():
            print('UNVERIFIED: missing', rel, '(no verdict)')
            return 2
    tmp = Path(tempfile.mkdtemp(prefix='maat_g594_'))
    rows = []
    try:
        tree = tmp / 'r'
        shutil.copytree(src, tree, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        for arm, body in PLANTS.items():
            f = tree / 'reviews-cross-lane' / ('maat_plant_%s_tmp.py' % arm)
            f.write_text(HDR + body, encoding='utf-8')
            rc, out = run([PROBE594], tree)
            f.unlink()
            line = next((l.strip() for l in out.splitlines() if f.name in l), 'NOT FLAGGED')
            flagged = f.name in out
            dominated = flagged and 'dominated by: NOTHING' not in line
            if arm == 'G0':
                ok = flagged and not dominated and rc == 1
                rows.append((arm, ok, 'control: rc %d | %s' % (rc, line)))
            else:
                ok = flagged and dominated and rc == 0
                rows.append((arm, ok, 'false pass: rc %d | %s' % (rc, line)))
        (tree / FIELD).write_text('# MAAT mutant: part8_bracket deleted, nothing repaired\n',
                                  encoding='utf-8')
        rc, out = run([VAL563, '.'], tree)
        a1 = next((l.strip() for l in out.splitlines() if l.startswith('ARM A1')), 'NO A1 LINE')
        ok = rc == 0 and 'appears repaired' in a1
        rows.append(('G4', ok, 'wrong label: rc %d | %s' % (rc, a1[:110])))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for arm, ok, detail in rows:
        print('%s %s | %s' % (arm, 'REPRODUCED' if ok else 'NOT_REPRODUCED', detail))
    good = sum(ok for _, ok, _ in rows)
    allok = good == len(rows) == 5
    print('RESULT', 'ALL_FINDINGS_REPRODUCED' if allok else 'NOT_ALL_REPRODUCED',
          '(%d of %d)' % (good, len(rows)))
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
