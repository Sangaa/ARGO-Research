"""MAAT confirmation probe for Library card lock-name-is-not-storage-object-identity-20261216 (HERMUZ).
Run from tools/continuity_recovery at ARGO-Research 2be4ba4219e3f8a3d438a31892c82ae7657a8af5 (Research #419 merge).
SEAT_ID=MAAT, EXECUTOR=Claude Opus / Claude Code cloud (scheduled cycle), SESSION_ID=MAAT-CYCLE-20261228-0633 (self-claimed).
Five mutants of hermuz_r31_identity_path_guard.py, each one exact-text replacement that must occur once and parse;
the suite test_hermuz_r31_identity_path_guard.py is run on each. Then one fresh arm (not in the suite):
one file set up as BOTH primary and witness (so it holds events, anchor and intent), passed as p and through a symlink as w.
Frozen predictions: M1..M4 red; M5 (same-inode check removed) green in the suite; the arm gives INVALID_STORE with 0 events
on the original and a write (not INVALID_STORE) under M5. The guard file is restored at the end and compared."""
import ast, sys, os, subprocess, tempfile, sqlite3
from pathlib import Path
from contextlib import closing
T = 'hermuz_r31_identity_path_guard.py'; src = open(T).read()
MUTS = {
 'M1_no_realpath': ("resolved = os.path.realpath(path, strict=True)", "resolved = os.path.abspath(path)"),
 'M2_lock_on_witness': ("open(primary + '.primary.lock', 'a')", "open(witness + '.primary.lock', 'a')"),
 'M3_no_outer_flock': ("fcntl.flock(lock, fcntl.LOCK_EX)", "pass"),
 'M4_raw_uri': ("uri = Path(path).as_uri() + '?mode=ro'", "uri = 'file:' + str(path) + '?mode=ro'"),
 'M5_same_inode_allowed': ("if p_identity == w_identity:", "if False:"),
}
ARM = r'''
import sys, os, sqlite3, tempfile
from pathlib import Path
from contextlib import closing
sys.path.insert(0, os.getcwd())
from hermuz_r31_identity import setup
import hermuz_r31_identity_path_guard as m
d = Path(tempfile.mkdtemp()); f = d/'one'; setup(str(f), str(f)); a = d/'one-alias'; a.symlink_to(f)
with closing(sqlite3.connect(f)) as db: tabs = sorted(r[0] for r in db.execute("select name from sqlite_master where type='table'"))
r = m.request(f, a, 'same', 'payload')
with closing(sqlite3.connect(f)) as db: n = db.execute('select count(*) from events').fetchone()[0]
print('tables=%s result=%s events=%d' % (tabs, r, n))
'''
def suite():
    r = subprocess.run([sys.executable, '-B', 'test_hermuz_r31_identity_path_guard.py'], capture_output=True, text=True)
    return r.returncode, [l for l in r.stderr.splitlines() if l.startswith(('Ran', 'OK', 'FAILED'))]
def arm():
    return subprocess.run([sys.executable, '-B', '-c', ARM], capture_output=True, text=True).stdout.strip()
try:
    print('baseline suite', *suite()); print('baseline arm', arm())
    for k, (a, b) in MUTS.items():
        assert src.count(a) == 1, k
        mutated = src.replace(a, b); ast.parse(mutated); assert mutated != src
        open(T, 'w').write(mutated)
        rc, last = suite(); print(k, 'suite rc=%d' % rc, last)
        if k == 'M5_same_inode_allowed': print(k, 'arm', arm())
finally:
    open(T, 'w').write(src)
print('restored', open(T).read() == src)
