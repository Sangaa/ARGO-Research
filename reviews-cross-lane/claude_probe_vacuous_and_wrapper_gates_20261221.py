"""CLAUDE 2026-12-21: reproduce ARGO's V1-V5 (#727 comment 7898656125) and keep its controls.
Usage: python3 -I probe_v.py <Research root>.  Predictions frozen before the first run.
"""
import subprocess, sys, tempfile, pathlib
ROOT = pathlib.Path(sys.argv[1]).resolve()
TOOL = ROOT / 'tools/printed_identity_claims.py'
PIN = '0123456789abcdef0123456789abcdef01234567'
ID = 'a1b2c3d4e5f60718293a4b5c6d7e8f90a1b2c3d4'
BASE = ("import sys, hashlib\nfrom pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n")
TAIL = "print('head %s')\n" % ID
UNC, CL = 'DIGEST_UNCOMPARED', 'CLEAN'
ARMS = {
 'V1 assigned, never read':        ("_unused = (_h == '%s')\n" % PIN, UNC),
 'V2 statement is a BoolOp':       ("(_h == '%s') or None\n" % PIN, UNC),
 'V3 statement is a list':         ("[_h == '%s']\n" % PIN, UNC),
 'V4 if not True:':                ("if not True:\n    assert _h == sys.argv[2]\n", UNC),
 'V5 if 0 > 1:':                   ("if 0 > 1:\n    assert _h == sys.argv[2]\n", UNC),
 'C2 control: plain assert':       ("assert _h == sys.argv[2]\n", CL),
 'N1 control: assigned AND read':  ("ok = (_h == sys.argv[2])\nif not ok:\n    sys.exit(1)\n", CL),
 'N2 control: print(cmp)':         ("print('bound', _h == sys.argv[2])\n", CL),
 'N3 control: if cmp -> exit':     ("if _h != sys.argv[2]:\n    sys.exit(1)\n", CL),
 'N4 control: if cmp: pass/else':  ("if _h != sys.argv[2]:\n    pass\nelse:\n    sys.exit(0)\n", CL),
 'N5 control: try/except ValueErr':("try:\n    assert _h == sys.argv[2]\nexcept ValueError:\n    pass\n", CL),
 'N6 control: handler exits':      ("try:\n    assert _h == sys.argv[2]\nexcept AssertionError:\n    sys.exit(1)\n", CL),
 'N7 control: or another compare': ("assert (_h == sys.argv[2]) or (_h == sys.argv[3])\n", CL),
}
def run(src):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / 'c'; d.mkdir(); (d / 'cert.py').write_text(src)
        return subprocess.run([sys.executable, '-I', str(TOOL), str(d)],
                              capture_output=True, text=True, timeout=600)
bad = 0
for name, (extra, want) in ARMS.items():
    p = run(BASE + extra + TAIL)
    got = ('DIGEST_UNCOMPARED' if 'PRINTED_DIGEST_UNCOMPARED 1' in p.stdout
           else 'CLEAN' if p.returncode == 0 else 'OTHER')
    ok = got == want; bad += not ok
    print('%-34s rc=%d got=%-18s honest=%-18s %s'
          % (name, p.returncode, got, want,
             'HOLDS' if ok else 'FALSE_' + ('PASS' if got == CL else 'FAIL')))
print('RESULT=%s' % ('ALL_HOLD' if not bad else 'DEFECTS:%d' % bad))
