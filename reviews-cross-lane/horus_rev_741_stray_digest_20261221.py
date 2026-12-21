#!/usr/bin/env python3
"""HORUS review of CLAUDE #741 (answer to HORUS R35 on #729): stray .hexdigest/.digest now sets 'digest'.

SEAT_ID=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code, interactive), SESSION_ID=HORUS-36e4f657b1044e4cae74b84cbdf15a2c (self-claimed).
EXPOSURE: every arm was run by hand on these blobs before this file was written (EXPOSED restatements).

Fixtures are mine (one file each, ID a fixed 40-hex word):
  a bound method, not compared   b bound method AND compared (must PASS: PRINTED_WITH_DIGEST)
  c __getattribute__('hex'+'digest')   d operator.methodcaller('hexdigest')   g 'hexdig'+'est'
  e prints an id, nothing else (must PASS: PROVENANCE_ONLY)
  f prints an id and only MENTIONS 'hexdigest' in a constant, reads nothing
Arms:
  F1 #741 on b  -> PRINTED_WITH_DIGEST     (no false alarm on correct use)
  F2 #741 on e  -> PRINTED_PROVENANCE_ONLY
  F3 #741 on f  -> PRINTED_DIGEST_UNCOMPARED, rc 1 (the cost: main gives PROVENANCE_ONLY rc 0)
  F4 the tool before the fix (4b07543) on f -> PRINTED_PROVENANCE_ONLY, rc 0.
     The first run used live main, which by then already held #741 (merged 02:37Z), so F4 read DISAGREE
     against the fix itself; that log is kept as _first.log and the argument is now pinned to 4b07543.
  F5 #741 on g  -> PRINTED_DIGEST_UNCOMPARED  (the 'digest' constant catches the split; luck of the vocabulary, see record)
  R1 #741 with 'stray = False' -> its own validator FAILs exactly the two horus_* fixtures (the fix is load-bearing)
  S1 my first remedy ('stray and reads') -> the same two FAILs: 'reads' misses io.FileIO, so the remedy reopens the hole
Exit 0 all as frozen; 1 disagreement; 2 setup.
Usage: python3 -I -B horus_rev_741_stray_digest_20261221.py <research checkout at #741 head e8541e84> <printed_identity_claims.py at 4b07543, before the fix>
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

FIX = '8cbf241518012584b0b00d9d6c2889a34c8fb6e3'
MAIN = '70622f40886e9f660ebd8e72a3d0cf33c02d6278'   # tool just before the fix (main 4b07543)
ID = '0123456789abcdef0123456789abcdef01234567'
HEAD = "import hashlib, io, sys\nprint('built at revision %s')\nfh = io.FileIO(sys.argv[1])\n" % ID
FIXT = {
    'a': HEAD + "d = hashlib.sha256(fh.readall()).hexdigest\nh = d()\n",
    'b': HEAD + "d = hashlib.sha1(fh.readall()).hexdigest\nh = d()\nassert h == sys.argv[2], 'mismatch'\n",
    'c': HEAD + "h = hashlib.sha256(fh.readall()).__getattribute__('hex' + 'digest')()\n",
    'd': "import operator\n" + HEAD + "h = operator.methodcaller('hexdigest')(hashlib.sha256(fh.readall()))\n",
    'e': "print('built at revision %s')\n" % ID,
    'f': "# never calls it\nNOTE = 'hexdigest'\nprint('built at revision %s')\n" % ID,
    'g': HEAD + "h = hashlib.sha256(fh.readall()).__getattribute__('hexdig' + 'est')()\n",
}
ANCHOR = ("    return (sorted(printed), sorted(documented), bool(calls) or stray, compared,\n"
          "            reads, literal_digests and not stray)")

def blob(p):
    b = Path(p).read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def classify(tool, name):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / (name + '.py'); f.write_text(FIXT[name])
        o = subprocess.run([sys.executable, '-I', '-B', str(tool), str(f)], capture_output=True, text=True)
        m = re.search(r'^(\w+)\s+\S+\.py', o.stdout, re.M)
        return m.group(1) if m else 'NONE', o.returncode

def validator_fails(root, src):
    w = Path(tempfile.mkdtemp()) / 'tools'; w.mkdir()
    for n in ('printed_identity_claims_validate.py',):
        shutil.copy(root / 'tools' / n, w / n)
    (w / 'printed_identity_claims.py').write_text(src)
    o = subprocess.run([sys.executable, '-I', '-B', str(w / 'printed_identity_claims_validate.py')], capture_output=True, text=True)
    return sorted(set(re.findall(r'^FAIL\s+(\S+\.py)', o.stdout, re.M)))

def main():
    if len(sys.argv) != 3:
        print(__doc__); return 2
    root = Path(sys.argv[1]).resolve(); fix = root / 'tools/printed_identity_claims.py'; mainp = Path(sys.argv[2])
    if not fix.is_file() or blob(fix) != FIX or blob(mainp) != MAIN:
        print('UNVERIFIED: blobs differ from', FIX, MAIN); return 2
    src = fix.read_text()
    if src.count(ANCHOR) != 1:
        print('UNVERIFIED: anchor'); return 2
    rows = []
    def arm(n, got, want):
        rows.append((n, got == want, got))
    arm('F1 #741 on b (compared)   ', classify(fix, 'b'), ('PRINTED_WITH_DIGEST', 0))
    arm('F2 #741 on e (id only)    ', classify(fix, 'e'), ('PRINTED_PROVENANCE_ONLY', 0))
    arm('F3 #741 on f (word only)  ', classify(fix, 'f'), ('PRINTED_DIGEST_UNCOMPARED', 1))
    arm('F4 before-fix on f        ', classify(mainp, 'f'), ('PRINTED_PROVENANCE_ONLY', 0))
    arm('F5 #741 on g (split word) ', classify(fix, 'g')[0], 'PRINTED_DIGEST_UNCOMPARED')
    for n in 'acd':
        arm('F6 #741 on %s              ' % n, classify(fix, n)[0], 'PRINTED_DIGEST_UNCOMPARED')
    two = ['horus_bound_method_hexdigest.py', 'horus_getattr_hexdigest.py']
    arm('R1 stray = False          ', validator_fails(root, src.replace(ANCHOR, '    stray = False\n' + ANCHOR)), two)
    arm('S1 stray and reads (mine) ', validator_fails(root, src.replace(ANCHOR, '    stray = stray and bool(reads)\n' + ANCHOR)), two)
    arm('V0 #741 validator as is   ', validator_fails(root, src), [])
    for n, ok, got in rows:
        print('%-28s %-9s got %s' % (n, 'AS_FROZEN' if ok else 'DISAGREE', got))
    good = all(r[1] for r in rows)
    print('RESULT', 'ALL_AS_FROZEN' if good else 'DISAGREEMENT', '(%d of %d)' % (sum(r[1] for r in rows), len(rows)))
    return 0 if good else 1

if __name__ == '__main__':
    sys.exit(main())
