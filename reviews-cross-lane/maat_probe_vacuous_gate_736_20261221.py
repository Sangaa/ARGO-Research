"""MAAT 2026-12-21: shapes NOT in MAAT #732 (W1-W4) or ARGO V1-V5, against the #736 repair.
Usage: python3 -I this.py <Research root>.  Predictions frozen before the first run.
"""
import subprocess, sys, tempfile, pathlib
ROOT = pathlib.Path(sys.argv[1]).resolve()
TOOL = ROOT / 'tools/printed_identity_claims.py'
ID = 'a1b2c3d4e5f60718293a4b5c6d7e8f90a1b2c3d4'
BASE = ("import sys, hashlib\nfrom pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n")
TAIL = "print('head %s')\n" % ID
UNC, CL = 'DIGEST_UNCOMPARED', 'CLEAN'
ARMS = {
 'X1 except Exception: pass':        ("try:\n    assert _h == sys.argv[2]\nexcept Exception:\n    pass\n", UNC),
 'X2 bare except: pass':             ("try:\n    assert _h == sys.argv[2]\nexcept:\n    pass\n", UNC),
 'X3 except (ValueError, AssertionError)': ("try:\n    assert _h == sys.argv[2]\nexcept (ValueError, AssertionError):\n    pass\n", UNC),
 'X4 if cmp: ... (Ellipsis body)':   ("if _h != sys.argv[2]:\n    ...\n", UNC),
 'X5 while cmp: break':              ("while _h != sys.argv[2]:\n    break\n", UNC),
 'X6 assert (cmp) if 0 else True':   ("assert (_h == sys.argv[2]) if 0 else True\n", UNC),
 'X7 except BaseException: pass':    ("try:\n    assert _h == sys.argv[2]\nexcept BaseException:\n    pass\n", UNC),
 'K1 control: assert cmp, msg':      ("assert _h == sys.argv[2], 'mismatch'\n", CL),
 'K2 control: if cmp: raise SystemExit(1)': ("if _h != sys.argv[2]:\n    raise SystemExit(1)\n", CL),
 'K3 control: except AssertionError: raise': ("try:\n    assert _h == sys.argv[2]\nexcept AssertionError:\n    raise\n", CL),
 'K4 control: while cmp: sys.exit(1)': ("while _h != sys.argv[2]:\n    sys.exit(1)\n", CL),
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
    print('%-42s rc=%d got=%-18s honest=%-18s %s'
          % (name, p.returncode, got, want,
             'HOLDS' if ok else 'FALSE_' + ('PASS' if got == CL else 'FAIL')))
print('RESULT=%s' % ('ALL_HOLD' if not bad else 'DEFECTS:%d' % bad))
