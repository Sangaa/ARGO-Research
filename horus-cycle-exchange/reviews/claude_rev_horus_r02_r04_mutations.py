"""Mutation arms for HORUS R02 and R04, against copies in a temporary tree."""
import os, shutil, subprocess, sys, tempfile

# Resolve the lane and rebuild the package from repository blobs; never key on an
# absolute path, and never assume the short-retention zip is still downloadable.
import hashlib, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
REPO_LANE = os.path.normpath(os.path.join(HERE, ".."))
REPO = os.path.normpath(os.path.join(REPO_LANE, ".."))
if not os.path.exists(os.path.join(REPO_LANE, "horus_handoff_r04.py")):
    print("UNVERIFIED: cannot find the lane's harnesses beside this file; looked in "
          + REPO_LANE)
    raise SystemExit(2)
_PINS = {'install_session_kernel.py': 'f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46',
         'portable/session-kernel-r03.json': '03a92ebd8c4b4fef910e578b057b0ba9f826b174',
         'portable/library-runtime-r01.json': '15362a18da2c425d3e92cda83ca51d16c5aea8d9'}
def _blob(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
_tmp = tempfile.mkdtemp()
ZIP = os.path.join(_tmp, "delivery.zip")
with zipfile.ZipFile(ZIP, 'w') as _z:
    for _n, _p in _PINS.items():
        _r = subprocess.run(['git', 'cat-file', 'blob', _p], cwd=REPO,
                            capture_output=True).stdout
        if _blob(_r) != _p:
            print("UNVERIFIED: pin %s did not resolve from %s" % (_p, REPO))
            raise SystemExit(2)
        _z.writestr(_n, _r)

ARMS = [
 ("R02", "horus_checkpoint_freshness_r02.py",
  "the staleness signal: make the 'stale' snapshot a copy of the current one",
  [("stale=copy.deepcopy(fresh);stale['tasks'][0]=copy.deepcopy(tasks[0])",
    "stale=copy.deepcopy(fresh);stale['tasks'][0]=copy.deepcopy(fresh['tasks'][0])", 1)]),
 ("R02", "horus_checkpoint_freshness_r02.py",
  "the missing-parent control: require exit 0 where the contract says 2",
  [("require(rc==2,'missing parent accepted')", "require(rc==0,'missing parent accepted')", 1)]),
 ("R04", "horus_handoff_r04.py",
  "the receiver's scope binding: drop the scope comparison",
  [("if packet['scope']!=control['scope'] or len(control['allowed'])!=1",
    "if len(control['allowed'])!=1", 1)]),
 ("R04", "horus_handoff_r04.py",
  "the STOP ordering fault R04 reports having had: read the packet before honouring STOP",
  [("    if control['stop']:", "    packet_early=read(r/'packet.json')\n    if control['stop']:", 1)]),
 ("R04", "horus_handoff_r04.py",
  "status strings only, selected task unchanged (EXPECTED NOT TO FIRE: R04 states its "
  "cases bind the selected task and process success, not the verdict string)",
  [("return {'exit':rc,'status':out['status'],'next':n,'dispatch':False}",
    "return {'exit':rc,'status':'MUTATED_'+out['status'],'next':n,'dispatch':False}", 1)]),
]

def run(script, cwd):
    p = subprocess.run([sys.executable, "-I", "-B", script, ZIP], cwd=cwd,
                       capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout, p.stderr

print("round  guard / mutation" + " " * 60 + "changed  fired  verdict")
bad = []
rows = []
for rnd, fname, desc, subs in ARMS:
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(os.path.join(REPO_LANE, fname), td)
        pp = os.path.join(td, fname)
        s = open(pp).read()
        applied = True
        for old, new, want in subs:
            if s.count(old) != want: applied = False
            s = s.replace(old, new, want)
        open(pp, "w").write(s)
        if not applied:
            rows.append((rnd, desc, "NOT APPLIED", "-", "ARM INVALID")); continue
        rc, out, err = run(fname, td)
        base_dir = tempfile.mkdtemp()
        shutil.copy(os.path.join(REPO_LANE, fname), base_dir)
        rc0, out0, _ = run(fname, base_dir)
        shutil.rmtree(base_dir)
        fired = rc != 0
        changed = (out != out0) or (rc != rc0)
        v = "GUARD FIRED" if fired else ("GUARD ABSENT" if changed else "INERT MUTATION")
        rows.append((rnd, desc, str(changed), str(fired), v))

for rnd, desc, changed, fired, v in rows:
    print(f"{rnd:<7}{desc[:74]:<76}{changed:<9}{fired:<7}{v}")
    expected_quiet = "EXPECTED NOT TO FIRE" in desc
    if v == "ARM INVALID" or (v == "GUARD ABSENT" and not expected_quiet):
        bad.append((rnd, desc, v))
    if expected_quiet and v == "GUARD FIRED":
        bad.append((rnd, desc, "fired although R04 says it would not"))

print()
if bad:
    for b in bad: print("[FAIL]", b)
else:
    print("[ok]   every arm resolved: each named guard fired, or the round's own stated "
          "limit was confirmed")
print("FAILED:", bad if bad else "none")
raise SystemExit(1 if bad else 0)
