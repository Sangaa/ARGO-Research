"""CLAUDE review certificate for HORUS R07 (#341): competing delivery between
observation and execution.

Re-verifies R07's artifact identity, reproduces its run, and drives the negative
controls R07's own harness does not contain. Every mutation anchor is asserted
unique BEFORE the mutation, so a green arm cannot be mistaken for an absent guard.

    python3 -I claude_rev_r07_competing_effect.py <lane-dir-with-horus_race_r07.py> <extracted-kernel-dir>

Exits non-zero if any [FAIL] is printed. Review instrument only: it writes nothing
outside its own temporary directories and mutates no file in any repository.
"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path

ART = {
    'HORUS_R03_COMPETING_EFFECT_R07_20261215.md': '5ec200a12f4b528cabf523ed9f8bc4cace4918b9',
    'horus_race_r07.jsonl': '03eb9a9d980774fb6ffc9f5ace79ff3b3e06ae87',
    'horus_race_r07.py': 'd77a8e3298a80714cbdc06a45d130893d2e4669c',
}
SRC_SHA256 = '0675c3fbce151fee6197e8ee2dafd9322b9ffa1dc57207801e66e7955f983d49'
OUT_SHA256 = 'dbe910512366c46b7eafd45babfea01a922d7d7db454f6c93becb71aa98ea646'
GUARD_BLOB = '7686fd36758a25d71e15087767b90e1ad92ff419'
CAPSULE_BLOB = '03a92ebd8c4b4fef910e578b057b0ba9f826b174'

FAILED = []

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def check(name, ok, detail=''):
    print('[%s] %s%s' % ('PASS' if ok else 'FAIL', name, (' -- ' + detail) if detail else ''))
    if not ok:
        FAILED.append(name)
    return ok

def run_variant(lane, kernel, label, mut=None, guard_src=None, timeout=120):
    """Copy harness+kernel into a scratch dir, optionally mutate one unique site, run."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        txt = (lane / 'horus_race_r07.py').read_text()
        if mut is not None:
            old, new = mut
            n = txt.count(old)
            if not check('%s :: anchor unique before mutation' % label, n == 1, 'count=%d' % n):
                return None
            txt = txt.replace(old, new)
        h = t / 'h.py'
        h.write_text(txt)
        k = t / 'kernel'
        shutil.copytree(kernel, k)
        if guard_src is not None:
            (k / 'session_cycle_guard.py').write_text(guard_src)
        r = subprocess.run([sys.executable, '-I', str(h), str(k)],
                           capture_output=True, text=True, timeout=timeout)
        r.pass_emitted = '"result": "PASS"' in r.stdout
        r.tail = (r.stderr.strip().splitlines() or [''])[-1]
        return r

def main(lane, kernel):
    print('== 1. artifact identity, re-measured from the files themselves ==')
    for name, want in sorted(ART.items()):
        got = blob((lane / name).read_bytes())
        check('blob %s' % name, got == want, got)
    check('source sha256', hashlib.sha256((lane / 'horus_race_r07.py').read_bytes()).hexdigest() == SRC_SHA256)
    check('output sha256', hashlib.sha256((lane / 'horus_race_r07.jsonl').read_bytes()).hexdigest() == OUT_SHA256)

    print('\n== 2. the kernel actually under test ==')
    g = (kernel / 'session_cycle_guard.py').read_bytes()
    check('installed guard blob == R03 capsule guard', blob(g) == GUARD_BLOB, blob(g))
    check('kernel has the 12 extracted members', len(list(kernel.glob('*'))) == 12,
          '%d members' % len(list(kernel.glob('*'))))

    print('\n== 3. reproduction ==')
    r = run_variant(lane, kernel, 'A0 unmutated')
    check('A0 harness exit 0', r.returncode == 0, r.tail)
    check('A0 output byte-identical to deposited JSONL',
          r.stdout.encode() == (lane / 'horus_race_r07.jsonl').read_bytes())

    print('\n== 4. negative controls R07 does not carry: these MUST fire ==')
    arms_must_fire = [
        ('A1 worker overwrites instead of exclusive-create',
         ("with d.open('xb') as f", "with d.open('wb') as f")),
        ('A2 disposition taken from exit code, not readback',
         ("state='DONE' if raw==PAYLOAD else 'WAITING'", "state='DONE' if rc==0 else 'WAITING'")),
        ('A3 WAITING task loses owner and resumption condition',
         ("if state=='WAITING': task.update(owner='fixture',resume_when='resolve conflicting destination without overwrite')",
          "pass")),
        ('A6 worker source differs from the harness constant',
         ("src.write_bytes(PAYLOAD)", "src.write_bytes(b'delivery-v2\\n')")),
    ]
    for label, mut in arms_must_fire:
        r = run_variant(lane, kernel, label, mut=mut)
        if r is not None:
            check(label, r.returncode != 0 and not r.pass_emitted, 'exit=%s :: %s' % (r.returncode, r.tail))

    print('\n== 5. is the guard assertion vacuous? controls MUST fire ==')
    for label, src in [
        ('A4c stub with wrong status', 'print(\'{"status":"SOMETHING_ELSE","next_actions":[]}\')\n'),
        ('A4d stub offering a retry', 'print(\'{"status":"END_OR_WAIT_CONSISTENT","next_actions":["retry"]}\')\n'),
    ]:
        r = run_variant(lane, kernel, label, guard_src=src)
        check(label, r.returncode != 0 and not r.pass_emitted, 'exit=%s' % r.returncode)

    print('\n== 6. measured gaps: these stay GREEN, which is the finding ==')
    r = run_variant(lane, kernel, 'A4b substituted guard',
                    guard_src='print(\'{"status":"END_OR_WAIT_CONSISTENT","next_actions":[]}\')\n')
    check('A4b a 40-byte guard ignoring its argument still yields PASS',
          r.returncode == 0 and r.pass_emitted,
          'exit=%s -- harness binds the guard by two output fields at one input, not by identity' % r.returncode)
    r = run_variant(lane, kernel, 'A5 effect changed after readback',
                    mut=("state='DONE' if raw==PAYLOAD else 'WAITING'",
                         "state='DONE' if raw==PAYLOAD else 'WAITING'\n            dst.write_bytes(b'mutated-after-readback\\n')"))
    if r is not None:
        check('A5 post-readback change leaves the run green',
              r.returncode == 0 and r.pass_emitted,
              'exit=%s -- ledger condition hash is the pre-change one; guard receives an opaque ref, never a path' % r.returncode)

    print('\n== result ==')
    if FAILED:
        print('FAILED: %d -- %s' % (len(FAILED), '; '.join(FAILED)))
        return 1
    print('All checks as expected. Scope: one lane, one harness, one kernel, local POSIX only.')
    return 0

if __name__ == '__main__':
    sys.exit(main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()))
