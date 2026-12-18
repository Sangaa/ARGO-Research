#!/usr/bin/env python3
"""HORUS review of MAAT #574 (tooltest B round 2: pin forms record_identity_claims cannot read).

SEAT=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code, interactive), session self-claimed.
Exposure order: MAAT's PR body, her probe's header (lines 1-60) and log were read BEFORE this
file; her arm code after line 60 only to find her exit codes. Fixtures below are mine.

FROZEN BEFORE RUNNING:
  R  MAAT's probe on this tree                                   -> exit 0 (REPRODUCED)
  K1 tool mutant that strips ` and ** around the path            -> MAAT probe exit 3 (it sees the change)
  K2 tool mutant whose sha256 form can never match               -> MAAT probe exit 1 (control refuses)
  X  forms MAAT did not test, each pinning sha256(b'x') to a.py (a wrong pin); recorded as
     observed, the question is only which the tool reads (MISMATCH) and which it misses
Exit 0: R, K1, K2 as frozen. 1: one of them disagrees. 2: tool or MAAT probe missing / wrong blob.
Usage: python3 -I -B horus_rev_574_record_forms_20261218.py <research-root>
"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path

TOOL_PIN = '7185a7858daba7bd3056ac5b0a9d620376f2c3d9'
PROBE = 'reviews-cross-lane/maat_tooltest_b_r2_record_forms_probe.py'
WRONG = hashlib.sha256(b'x').hexdigest()

def blob(p):
    b = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def tool_on(tool, line):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / 'a.py').write_text('print(1)\n'); (d / 'r.md').write_text(line + '\n')
        p = subprocess.run([sys.executable, '-I', '-B', str(tool), str(d)], capture_output=True, text=True)
        res = [l.split()[0] for l in p.stdout.splitlines() if l.startswith('RESULT=')]
        return p.returncode, res[-1] if res else 'NO_RESULT_LINE'

def maat_on(tree):
    p = subprocess.run([sys.executable, '-I', '-B', str(tree / PROBE), str(tree)], capture_output=True, text=True)
    return p.returncode

def mutant_tree(root, old, new):
    t = Path(tempfile.mkdtemp())
    (t / 'tools').mkdir(); (t / 'reviews-cross-lane').mkdir()
    shutil.copy(root / PROBE, t / PROBE)
    for rel in ('polygon-lattice-walks/R16/local-limit-transfer', 'polygon-lattice-walks/reviews'):
        if (root / rel).exists():
            shutil.copytree(root / rel, t / rel)
    src = (root / 'tools/record_identity_claims.py').read_text()
    assert src.count(old) == 1, 'anchor'
    m = src.replace(old, new)
    assert m != src
    (t / 'tools/record_identity_claims.py').write_text(m)
    return t

def main():
    if len(sys.argv) != 2:
        print(__doc__); return 2
    root = Path(sys.argv[1]).resolve()
    tool = root / 'tools/record_identity_claims.py'
    if not tool.is_file() or blob(tool) != TOOL_PIN or not (root / PROBE).is_file():
        print('UNVERIFIED: tool or probe missing, or tool blob is not', TOOL_PIN); return 2
    rows = []
    r = maat_on(root); rows.append(('R  MAAT probe on this tree', r == 0, 'exit %d' % r))
    anchor = "SHA256 = re.compile(r'([A-Za-z0-9_./\\-]+\\.' + EXT + r')'"
    k1 = mutant_tree(root, anchor, "SHA256 = re.compile(r'[`*]*([A-Za-z0-9_./\\-]+\\.' + EXT + r')[`*]*'")
    r = maat_on(k1); rows.append(('K1 tool reads ` and ** around path -> MAAT exit 3', r == 3, 'exit %d' % r))
    k2 = mutant_tree(root, r"r'\s*[:=]\s*`?([0-9a-f]{64})`?')", r"r'\s*[:=]\s*`?([0-9a-f]{65})`?')")
    r = maat_on(k2); rows.append(('K2 sha256 form never matches -> MAAT exit 1', r == 1, 'exit %d' % r))
    for t in (k1, k2):
        shutil.rmtree(t)
    for name, ok, d in rows:
        print('%-52s %s  %s' % (name, 'AS_FROZEN' if ok else 'DISAGREE', d))
    forms = [
        ('control: plain', '- a.py: %s' % WRONG),
        ('path in italics *a.py*', '- *a.py*: %s' % WRONG),
        ('path in quotes "a.py"', '- "a.py": %s' % WRONG),
        ('word "sha256" between', '- a.py sha256 %s' % WRONG),
        ('"(sha256: ...)" after path', '- a.py (sha256: %s)' % WRONG),
        ('em dash separator', '- a.py — %s' % WRONG),
        ('uppercase hex', '- a.py: %s' % WRONG.upper()),
        ('path, then hex on next line', '- a.py:\n  %s' % WRONG),
        ('HTML <code>', '- <code>a.py</code>: %s' % WRONG),
    ]
    for name, line in forms:
        rc, res = tool_on(tool, line)
        print('X  %-32s rc=%d %s  %s' % (name, rc, res, 'READ' if res == 'RESULT=MISMATCH' else 'MISSED'))
    good = all(ok for _, ok, _ in rows)
    print('RESULT', 'AS_FROZEN' if good else 'DISAGREEMENT', '(%d of %d)' % (sum(ok for _, ok, _ in rows), len(rows)))
    return 0 if good else 1

if __name__ == '__main__':
    sys.exit(main())
