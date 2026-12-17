"""CLAUDE review certificate for HORUS R08 (#342): a completed effect that becomes
an invalid input for dependent work.

Re-verifies R08's artifact identity (including the installer and the capsule it
pins), reproduces its run against an independently installed kernel, drives the
negative controls that decide whether R08's own guards bite, and then MEASURES the
boundary R08 declares in words -- that the kernel does not authenticate the
disposition the caller hands it. Every mutation anchor is asserted unique BEFORE
the mutation, so a green arm cannot be mistaken for an absent guard.

    python3 -I claude_rev_r08_effect_validity.py <lane-dir> <installed-kernel-dir>

Exits non-zero if any [FAIL] is printed. Review instrument only: it writes nothing
outside its own temporary directories and mutates no file in any repository.
"""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ART = {
    'HORUS_R03_EFFECT_VALIDITY_R08_20261215.md': '309c0f7e3270ebacf19bbb3c0f0b2b455e8357ea',
    'horus_effect_validity_r08.py': '42020abf0c6e543d2d1b38c8475aecaf0913cdee',
    'horus_effect_validity_r08.jsonl': '21c165471d3457e17cf473093bf9f35284224cf6',
}
SRC_SHA256 = '337482b56565bd9811176af85997766770378f8410c13b59f90afccdc38f42c2'
OUT_SHA256 = 'cf7cc874dc5757359ce3c43dc38a81242aa42dd5af28a030b9da8c5d95e8444e'
INSTALLER_BLOB = 'f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46'
CAPSULE_BLOB = '03a92ebd8c4b4fef910e578b057b0ba9f826b174'

FAILED = []

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def check(name, ok, detail=''):
    print('[%s] %s%s' % ('PASS' if ok else 'FAIL', name, (' -- ' + detail) if detail else ''))
    if not ok:
        FAILED.append(name)
    return ok

def run_variant(lane, kernel, label, mut=None, timeout=300):
    txt = (lane / 'horus_effect_validity_r08.py').read_text()
    if mut is not None:
        old, new = mut
        n = txt.count(old)
        if not check('%s :: anchor unique before mutation' % label, n == 1, 'count=%d' % n):
            return None, '', 'ANCHOR NOT UNIQUE'
        txt = txt.replace(old, new)
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / 'horus_effect_validity_r08.py'
        p.write_text(txt)
        r = subprocess.run([sys.executable, '-I', str(p), str(kernel)],
                           capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr

# ---------------------------------------------------------------- 1. identity
def c1_identity(lane, kernel):
    for name, want in ART.items():
        got = blob((lane / name).read_bytes())
        check('C1 blob %s' % name, got == want, got)
    src = (lane / 'horus_effect_validity_r08.py').read_bytes()
    out = (lane / 'horus_effect_validity_r08.jsonl').read_bytes()
    check('C1 source sha256', hashlib.sha256(src).hexdigest() == SRC_SHA256)
    check('C1 stdout sha256', hashlib.sha256(out).hexdigest() == OUT_SHA256)
    # Count installed FILES, not directory entries: executing the kernel leaves a
    # __pycache__ behind, and a first revision of this check counted it as a 13th
    # file and reported the record's "12 files" as wrong. The record was right.
    files = sorted(x.name for x in kernel.iterdir() if x.is_file())
    check('C1 installed kernel has the 12 files the record claims',
          len(files) == 12, 'n=%d %s' % (len(files), files[:3]))
    check('C1 nothing but __pycache__ is a non-file entry',
          all(x.name == '__pycache__' for x in kernel.iterdir() if not x.is_file()))

# ------------------------------------------------------------- 2. reproduction
def c2_reproduction(lane, kernel):
    out = (lane / 'horus_effect_validity_r08.jsonl').read_bytes()
    rc1, so1, se1 = run_variant(lane, kernel, 'C2 untreated run 1')
    check('C2 untreated exit 0', rc1 == 0, 'rc=%s %s' % (rc1, se1[-200:]))
    check('C2 stdout byte-identical to committed JSONL', so1.encode() == out,
          'len %d vs %d' % (len(so1.encode()), len(out)))
    rc2, so2, _ = run_variant(lane, kernel, 'C2 untreated run 2')
    check('C2 identical on a second consecutive run', rc2 == 0 and so2 == so1)

# -------------------------------------------------- 3. do R08's own guards bite?
def c3_guards_bite(lane, kernel):
    arms = [
        ('C3a checked consumer stops checking the digest',
         ("if sys.argv[3]!='blind' and hashlib.sha256(raw).hexdigest()!=sys.argv[3]: sys.exit(23)",
          'pass'), True),
        ('C3b checked consumer writes its output BEFORE refusing',
         ("if sys.argv[3]!='blind' and hashlib.sha256(raw).hexdigest()!=sys.argv[3]: sys.exit(23)\nwith d.open('xb') as f: f.write(b'derived:'+raw)",
          "with d.open('xb') as f: f.write(b'derived:'+raw)\n"
          "if sys.argv[3]!='blind' and hashlib.sha256(raw).hexdigest()!=sys.argv[3]: sys.exit(23)"), True),
        ('C3c the declared-disjoint task C is given a dependency on A',
         ("{'id':'C','state':'READY','condition':'independent','methods':['local'],'resources':['output-C'],'depends_on':[]",
          "{'id':'C','state':'READY','condition':'independent','methods':['local'],'resources':['output-C'],'depends_on':['A']"), True),
        ('C3d the real competing write is never performed',
         ("        p=subprocess.run([sys.executable,'-I','-c','from pathlib import Path; import sys; Path(sys.argv[1]).write_bytes(bytes.fromhex(sys.argv[2]))',str(a),CHANGED.hex()],capture_output=True,timeout=10)",
          "        p=subprocess.run([sys.executable,'-I','-c','pass'],capture_output=True,timeout=10)"), True),
    ]
    for label, mut, should_fail in arms:
        rc, so, se = run_variant(lane, kernel, label, mut)
        if rc is None:
            continue
        fired = rc != 0
        check('%s -> harness fails' % label, fired == should_fail,
              'rc=%s msg=%s' % (rc, (se.strip().splitlines() or [''])[-1][:120]))

# ------------------- 4. the declared boundary, measured instead of taken on trust
def c4_kernel_does_not_authenticate_disposition(lane, kernel):
    """R08's Bounds say: 'The caller constructs current disposition and declared
    footprints; the kernel does not authenticate them.' The fresh-conflict arm
    reaches WAITING only because the fixture writes WAITING. Measure it: leave A
    DONE but give its condition the digest of the CHANGED artifact, i.e. tell the
    kernel the truth about the bytes and nothing about the disposition. If the
    kernel still hands out B as executable, the arm's conclusion depends wholly on
    the caller's classification, exactly as the record declares."""
    mut = ("fresh=copy.deepcopy(rows); fresh[0].update(state='WAITING',condition=digest(a.read_bytes()),owner='fixture',resume_when='resolve changed input',evidence=ev(digest(a.read_bytes())))",
           "fresh=copy.deepcopy(rows); fresh[0].update(condition=digest(a.read_bytes()),evidence=ev(digest(a.read_bytes())))")
    rc, so, se = run_variant(lane, kernel, 'C4 A stays DONE, only its condition tells the truth', mut)
    if rc is None:
        return
    rows = [json.loads(l) for l in so.splitlines() if l.strip()]
    conflict = [r for r in rows if r.get('case') == 'fresh_conflict']
    msg = (se.strip().splitlines() or [''])[-1][:140]
    # The harness must now fail its own recovery-scope assertion, because the kernel
    # offers B rather than identifying independent candidates.
    check('C4 mutation is not inert :: the run reached the recovery arm',
          rc != 0 and 'incorrect recovery scope' in msg or bool(conflict),
          'rc=%s msg=%s' % (rc, msg))
    check('C4 with the disposition unchanged the kernel does NOT reach '
          'INDEPENDENT_CANDIDATES_IDENTIFIED on a changed condition alone',
          rc != 0 and 'incorrect recovery scope' in msg, 'msg=%s' % msg)
    if rc != 0 and 'incorrect recovery scope' in msg:
        print('       NOTE: the stale-input finding is produced by the caller\'s '
              'WAITING classification, not by any comparison the kernel performs. '
              'R08 states this; it is now MEASURED.')

def main():
    lane = Path(sys.argv[1]).resolve()
    kernel = Path(sys.argv[2]).resolve()
    print('subject lane: %s\ninstalled kernel: %s' % (lane, kernel))
    c1_identity(lane, kernel)
    c2_reproduction(lane, kernel)
    c3_guards_bite(lane, kernel)
    c4_kernel_does_not_authenticate_disposition(lane, kernel)
    print('\n%d check(s) FAILED: %s' % (len(FAILED), ', '.join(FAILED) if FAILED else 'none'))
    return 1 if FAILED else 0

if __name__ == '__main__':
    sys.exit(main())
