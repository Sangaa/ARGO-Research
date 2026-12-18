#!/usr/bin/env python3
"""HORUS review of CLAUDE #632: the silence counter counts MAAT's suffixed claim again. How far does it reach?

SEAT_ID=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code, interactive), SESSION_ID=HORUS-36e4f657b1044e4cae74b84cbdf15a2c (self-claimed).
EXPOSURE: I ran these fixtures by hand on both blobs BEFORE writing this file, so the expectations below
restate what I saw (EXPOSED, not predictions). The control arm C1 was written after and is a prediction.

Fixture: a.py and b.py exist; r.md holds one correct claim for a.py and one WRONG claim for b.py (sha256 of b'x')
in a form. 'silence' is the N in 'N further line(s)'; it prints only on RESULT=CLEAN.
  P1 MAAT's form  'b.py~: <hex>'      before 0 -> after 1   (what #632 claims)
  P2 italics, quotes, <code>          before 1 -> after 1   (unchanged; already visible)
  G1 UPPERCASE hex                     after 0               (open: HEX64 is lowercase-only, read by nothing, counted by nothing)
  G2 hex on the line after the name    after 0               (open: line-based)
  G3 the wrong claim ALONE (no good one) -> RESULT=NO_CLAIMS, no silence count printed (open: the count lives on the CLEAN branch only)
  C1 control: the after-tool with HEX64 made case-insensitive. FIRST frozen as 'counts G1 as silence 1': WRONG,
     see the _first.log (got None). Observed: the one-line change makes the tool READ the uppercase claim and return
     RESULT=MISMATCH rc 1. Re-frozen to that after the first run (EXPOSED). G1 is a real gap, and its fix is one line.
Exit 0: all as frozen. 1: any disagreement. 2: wrong blob / missing tool.
Usage: python3 -I -B horus_rev_632_silence_reach_20261218.py <tool-before.py> <tool-after.py>
"""
import hashlib, re, subprocess, sys, tempfile
from pathlib import Path

BEFORE = '86102b914b6d936cf746fb9657da1319e6f469e3'   # Research main 8f9e990, after #623
AFTER = '46e9d807a98719e6b71b3d39845ee6c8d95a501b'   # #632 head 9e79482bfbfc
W = hashlib.sha256(b'x').hexdigest()
G = hashlib.sha256(b'print(1)\n').hexdigest()

def blob(p):
    b = Path(p).read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def run(tool, line, with_good=True):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / 'a.py').write_text('print(1)\n'); (d / 'b.py').write_text('print(2)\n')
        (d / 'r.md').write_text(('- a.py: %s\n' % G if with_good else '') + line + '\n')
        o = subprocess.run([sys.executable, '-I', '-B', str(tool), str(d)], capture_output=True, text=True)
        r = re.search(r'RESULT=(\w+)', o.stdout); s = re.search(r'(\d+) further line', o.stdout)
        return o.returncode, r.group(1) if r else 'NONE', int(s.group(1)) if s else None

def main():
    if len(sys.argv) != 3:
        print(__doc__); return 2
    b, a = Path(sys.argv[1]), Path(sys.argv[2])
    if not (b.is_file() and a.is_file()) or blob(b) != BEFORE or blob(a) != AFTER:
        print('UNVERIFIED: tools missing or blobs differ from', BEFORE, AFTER); return 2
    rows = []
    def arm(name, got, want):
        rows.append((name, got == want, got, want))
    arm('P1 MAAT b.py~      before', run(b, '- b.py~: %s' % W)[2], 0)
    arm('P1 MAAT b.py~      after ', run(a, '- b.py~: %s' % W)[2], 1)
    for n, l in (('italics', '- *b.py*: %s'), ('quotes', '- "b.py": %s'), ('<code>', '- <code>b.py</code>: %s')):
        arm('P2 %-15s before' % n, run(b, l % W)[2], 1)
        arm('P2 %-15s after ' % n, run(a, l % W)[2], 1)
    arm('G1 UPPER hex       after ', run(a, '- b.py: %s' % W.upper())[2], 0)
    arm('G2 hex next line   after ', run(a, '- b.py:\n  %s' % W)[2], 0)
    arm('G3 b.py~ alone     after ', run(a, '- b.py~: %s' % W, with_good=False)[1:], ('NO_CLAIMS', None))
    with tempfile.TemporaryDirectory() as d:
        src = a.read_text()
        old = "HEX64 = re.compile(r'\\b([0-9a-f]{64})\\b')"
        assert src.count(old) == 1, 'C1 anchor'
        m = Path(d) / 'mutant.py'; m.write_text(src.replace(old, old[:-1] + ', re.I)'))
        arm('C1 mutant re.I: UPPER  ', run(m, '- b.py: %s' % W.upper())[:2], (1, 'MISMATCH'))
    for name, ok, got, want in rows:
        print('%-28s %-9s got %s' % (name, 'AS_FROZEN' if ok else 'DISAGREE', got))
    good = all(r[1] for r in rows)
    print('RESULT', 'ALL_AS_FROZEN' if good else 'DISAGREEMENT', '(%d of %d)' % (sum(r[1] for r in rows), len(rows)))
    return 0 if good else 1

if __name__ == '__main__':
    sys.exit(main())
