#!/usr/bin/env python3
"""HORUS correction of its #632 review (G1 remedy was half) and review of CLAUDE's repairs on main.

SEAT_ID=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code, interactive), SESSION_ID=HORUS-36e4f657b1044e4cae74b84cbdf15a2c (self-claimed).
EXPOSURE: CLAUDE's table on #632 (comment 2026-12-18T12:17Z) was read first; every row below was then measured by hand
before this file was written, so all expectations are EXPOSED restatements, not predictions.

Fixture: a.py = b'print(1)\n'. A CORRECT pin is sha256(a.py); a WRONG pin is sha256(b'x').
  H1 my remedy (#632 blob 46e9d807 + re.I on HEX64), CORRECT uppercase pin -> MISMATCH rc 1   (false alarm: my error)
  H2 same, WRONG uppercase pin                                              -> MISMATCH rc 1   (what I measured)
  M1 main tool, CORRECT uppercase  -> CLEAN rc 0        M2 main, WRONG uppercase -> MISMATCH rc 1
  M3 main, WRONG pin on the next line, alone -> NO_CLAIMS rc 0 with an unread count of 1   (G2 now counted)
  M4 main, WRONG b.py~ alone -> NO_CLAIMS rc 0 with an unread count of 1                     (G3 fixed)
  V0 main unfailable_assertions_validate -> ARMS PASS 20/20, rc 0
  V1 the same with its crash guard reverted ("if '<raised>' in got" -> "if False and ...") -> rc 1, X1 and X4 red
Exit 0 all as frozen; 1 disagreement; 2 setup.
Usage: python3 -I -B horus_correction_g1_and_repairs_20261218.py <research checkout at main 14b690b285aec57dac17d4b9378ba5396dfb3c80>
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

OLD_TOOL = '46e9d807a98719e6b71b3d39845ee6c8d95a501b'
TOOL = '41c8de521357b923ff82ba449f24017647962924'
VALIDATE = '85851620c0687b4dba977d7f9fd53731b12648ca'
G = hashlib.sha256(b'print(1)\n').hexdigest()
W = hashlib.sha256(b'x').hexdigest()

def blob(b):
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def run(tool, line):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / 'a.py').write_text('print(1)\n'); (d / 'b.py').write_text('print(2)\n'); (d / 'r.md').write_text(line + '\n')
        o = subprocess.run([sys.executable, '-I', '-B', str(tool), str(d)], capture_output=True, text=True)
        r = re.search(r'RESULT=(\w+)', o.stdout); s = re.search(r'(\d+) (?:further )?line', o.stdout)
        return o.returncode, r.group(1) if r else 'NONE', int(s.group(1)) if s else None

def main():
    if len(sys.argv) != 2:
        print(__doc__); return 2
    root = Path(sys.argv[1]).resolve()
    tool, val = root / 'tools/record_identity_claims.py', root / 'tools/unfailable_assertions_validate.py'
    try:
        old = subprocess.run(['git', '-C', str(root), 'cat-file', 'blob', OLD_TOOL], capture_output=True, check=True).stdout
    except Exception:
        print('UNVERIFIED: old blob not in this clone (unshallow it)'); return 2
    if not tool.is_file() or blob(tool.read_bytes()) != TOOL or blob(val.read_bytes()) != VALIDATE or blob(old) != OLD_TOOL:
        print('UNVERIFIED: blobs differ from the pinned ones'); return 2
    tmp = Path(tempfile.mkdtemp())
    src = old.decode(); a = "HEX64 = re.compile(r'\\b([0-9a-f]{64})\\b')"
    assert src.count(a) == 1, 'anchor'
    remedy = tmp / 'remedy.py'; remedy.write_text(src.replace(a, a[:-1] + ', re.I)'))
    rows = []
    def arm(n, got, want):
        rows.append((n, got == want, got))
    arm('H1 my remedy, CORRECT UPPER', run(remedy, '- a.py: %s' % G.upper())[:2], (1, 'MISMATCH'))
    arm('H2 my remedy, WRONG UPPER  ', run(remedy, '- a.py: %s' % W.upper())[:2], (1, 'MISMATCH'))
    arm('M1 main, CORRECT UPPER     ', run(tool, '- a.py: %s' % G.upper())[:2], (0, 'CLEAN'))
    arm('M2 main, WRONG UPPER       ', run(tool, '- a.py: %s' % W.upper())[:2], (1, 'MISMATCH'))
    arm('M3 main, WRONG next line   ', run(tool, '- a.py:\n  %s' % W), (0, 'NO_CLAIMS', 1))
    arm('M4 main, WRONG b.py~ alone ', run(tool, '- b.py~: %s' % W), (0, 'NO_CLAIMS', 1))
    work = tmp / 'v'; (work / 'tools').mkdir(parents=True)
    shutil.copy(root / 'tools/unfailable_assertions.py', work / 'tools')
    vs = val.read_text(); (work / 'tools/unfailable_assertions_validate.py').write_text(vs)
    def vrun():
        o = subprocess.run([sys.executable, '-I', '-B', str(work / 'tools/unfailable_assertions_validate.py')], capture_output=True, text=True)
        m = re.search(r'ARMS PASS (\d+)/(\d+)', o.stdout)
        red = sorted(set(re.findall(r'^\s+(X\d)\s.*FAIL', o.stdout, re.M)))
        return o.returncode, m.group(0) if m else 'NONE', red
    arm('V0 validator on main       ', vrun()[:2], (0, 'ARMS PASS 20/20'))
    g = "    if '<raised>' in got:\n"; assert vs.count(g) == 1, 'guard anchor'
    (work / 'tools/unfailable_assertions_validate.py').write_text(vs.replace(g, "    if False and '<raised>' in got:\n"))
    r = vrun(); arm('V1 crash guard reverted    ', (r[0], r[2]), (1, ['X1', 'X4']))
    for n, ok, got in rows:
        print('%-30s %-9s got %s' % (n, 'AS_FROZEN' if ok else 'DISAGREE', got))
    good = all(x[1] for x in rows)
    print('RESULT', 'ALL_AS_FROZEN' if good else 'DISAGREEMENT', '(%d of %d)' % (sum(x[1] for x in rows), len(rows)))
    return 0 if good else 1

if __name__ == '__main__':
    sys.exit(main())
