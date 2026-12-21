"""MAAT cycle 2026-12-21 02:53 Cairo cheap-shape probe of Research #694 (tools/printed_identity_claims.py on main 4a3c495).
Usage: python3 -I maat_probe_694.py <Research root>. Predictions frozen in ARMS before the first run.
Each arm = MAAT's fixture (as in ARGO's probe 7895825598) + extra lines; the CLI scans a folder holding only that file.
"""
import subprocess, sys, tempfile, pathlib, time
ROOT = pathlib.Path(sys.argv[1]).resolve()
TOOL = ROOT / 'tools/printed_identity_claims.py'
ID = '0123456789abcdef0123456789abcdef01234567'
BASE = ("import sys, hashlib\nfrom pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "src = Path(sys.argv[1]).read_text()\n"
        "print('RESULT=OK' if 'refuse' in src else 'RESULT=DEFECT')\n"
        "print('MEASURED at head %s')\n" % ID)
def nest(n):  # n nested functions, no binding anywhere
    s = ''
    for i in range(n):
        s += '    ' * i + 'def f%d():\n' % i
    return s + '    ' * n + 'pass\n'
UNC, CL = 'DIGEST_UNCOMPARED', 'CLEAN'
ARMS = {
 'B0 baseline':                     ('', UNC),
 'C1 control: compared to argv':    ("assert _h == sys.argv[2]\n", CL),
 'D1 discarded compare to pin':     ("_h == '%s'\n" % ID, UNC),
 'D2 membership in empty list':     ("assert _h not in []\n", UNC),
 'D3 length check':                 ("assert len(_h) == 40\n", UNC),
 'D4 is-not-None':                  ("assert _h is not None\n", UNC),
 'D5 self-compare':                 ("assert _h == _h\n", UNC),
 'D6 compare in dead branch':       ("if False:\n    assert _h == sys.argv[2]\n", UNC),
}
def run(src):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / 'c'; d.mkdir(); (d / 'cert.py').write_text(src)
        t0 = time.time()
        p = subprocess.run([sys.executable, '-I', str(TOOL), str(d)], capture_output=True, text=True, timeout=600)
        return p, time.time() - t0
diff = 0
for name, (extra, want) in ARMS.items():
    p, _ = run(BASE + extra)
    got = next((w for w in (UNC, CL) if ('PRINTED_' + w if w == UNC else 'xx') in p.stdout), None)
    got = 'DIGEST_UNCOMPARED' if 'PRINTED_DIGEST_UNCOMPARED 1' in p.stdout else 'CLEAN' if p.returncode == 0 else 'OTHER'
    ok = got == want; diff += not ok
    print('%-36s rc=%d got=%-18s honest=%-18s %s' % (name, p.returncode, got, want, 'HOLDS' if ok else 'FALSE_' + ('PASS' if got == CL else 'FAIL')))
print('RESULT=%s' % ('ALL_HOLD' if not diff else 'DEFECTS:%d' % diff))
