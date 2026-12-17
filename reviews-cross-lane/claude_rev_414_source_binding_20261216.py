"""CLAUDE review certificate: arm-by-arm attack on HORUS's #414 source-binding replay.

Subject: tools/horus_receipt_integration/ at #414 head
b281edfc5d89abf79b20f5083babff4e3910d999.

This certificate does NOT reproduce a PASS. HORUS's replay already reports 8/8; a
rerun of it proves only that it runs. What is checked here is whether each of its
assertions is load-bearing: for every arm, a mutation that SHOULD fire it is applied
and the arm must name itself.

The subject lives on a branch. Until #414 merges this script has nothing to read, and
a verdict needs something to have been read, so it exits 2 UNVERIFIED rather than PASS.
Point it at a checkout with `--dir`.
"""
import argparse, hashlib, os, subprocess, sys, tempfile
from pathlib import Path

HEAD = 'b281edfc5d89abf79b20f5083babff4e3910d999'
PINS = {
    'identity_binding_replay.py':    'dc5c60cc08703fdd70890af71dcd9442416f44ee',
    'identity_diagnostics_probe.py': '4d039bed6f9727351473f0126a5c954122947068',
    'identity_probe.py':             'ba235cdce9d791b3ec9877d7e105acc09663df6e',
}
# Arm label -> mutation that should fire it. Each is applied to a private copy.
ARMS = (
    ('bound: consumed source',  'bound_rereads'),
    ('old: consumed source',    'old_binds'),
    ('old: interleaving',       'no_trace'),
    ('old: replacement effect', 'no_replacement'),
    ('old: output',             'subject_output'),
    ('old: refusal',            'refusal_exit'),
    ('old: refusal reason',     'refusal_reason'),
)

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def unverified(msg):
    print('UNVERIFIED: ' + msg, file=sys.stderr)
    print('RESULT=UNVERIFIED')
    return 2

def harness_source(replay):
    """Relax ONLY the two identity-pin early returns; every require() stays verbatim."""
    s = replay
    a = ("    if (blob(subject) != SUBJECT or blob(new) != NEW or new.count(after) != 1\n"
         "            or new.count(b'json, sys') != 1):\n"
         "        print('UNVERIFIED: archived input identity mismatch', file=sys.stderr)\n"
         "        return 2\n")
    b = ("    if blob(old) != OLD:\n"
         "        print('UNVERIFIED: reconstructed old identity mismatch', file=sys.stderr)\n"
         "        return 2\n")
    if s.count(a) != 1 or s.count(b) != 1:
        return None
    s = s.replace(a, a.replace("        return 2\n", ""))
    inject = b.replace("        return 2\n", "") + MUTATOR
    return s.replace(b, inject)

MUTATOR = '''    import os as _os
    _m = _os.environ.get('CLAUDE_MUT', '')
    if _m == 'bound_rereads':
        new = new.replace(b"        exec(compile(raw, str(path), 'exec'), namespace)\\n        gate = namespace['gate']",
                          b"        import runpy as _r; gate = _r.run_path(str(path))['gate']")
    elif _m == 'old_binds':
        old = new
    elif _m == 'no_trace':
        globals()['DRIVER'] = DRIVER.replace('sys.settrace(trace)', 'pass')
    elif _m == 'no_replacement':
        globals()['DRIVER'] = (DRIVER
            .replace("        original = s.read_bytes()",
                     "        original = s.read_bytes()\\n        marker.write_text('executed')")
            .replace("        s.write_bytes(original + b\\"\\\\nfrom pathlib import Path\\\\nPath(__file__).with_name('substituted_source_executed').write_text('executed')\\\\n\\")\\n        assert s.read_bytes() != original\\n", ""))
    elif _m == 'subject_output':
        subject = subject.replace(b"print('PASS 6/6')", b"print('PASS 6/6 MUTATED')")
    elif _m == 'refusal_exit':
        _o = b"        print('UNVERIFIED: subject unavailable', file=sys.stderr)\\n        return 2"
        _n = b"        print('UNVERIFIED: subject unavailable', file=sys.stderr)\\n        return 0"
        new, old = new.replace(_o, _n), old.replace(_o, _n)
    elif _m == 'refusal_reason':
        _o, _n = b'UNVERIFIED: subject identity mismatch', b'UNVERIFIED: subject changed............'
        new, old = new.replace(_o, _n), old.replace(_o, _n)
'''

def run(tmp, mut):
    env = dict(os.environ, CLAUDE_MUT=mut)
    p = subprocess.run([sys.executable, '-I', '-B', str(tmp / 'arm_harness.py')],
                       capture_output=True, cwd=tmp, env=env)
    return p.returncode, p.stdout, p.stderr.decode(errors='replace')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='tools/horus_receipt_integration',
                    help='checkout of the subject directory')
    args = ap.parse_args()
    root = Path(args.dir)
    if not root.is_dir():
        return unverified('subject directory absent: %s (expected at #414 head %s); '
                          'nothing was read, so there is no verdict' % (root, HEAD))
    srcs = {}
    for name, want in PINS.items():
        f = root / name
        if not f.is_file():
            return unverified('subject file absent: %s' % f)
        srcs[name] = f.read_bytes()
        got = blob(srcs[name])
        if got != want:
            return unverified('%s is blob %s, pinned %s' % (name, got, want))
    print('PINS 3/3 exact at #414 head %s' % HEAD)

    harness = harness_source(srcs['identity_binding_replay.py'].decode())
    if harness is None:
        return unverified('replay no longer has the expected identity-pin shape; '
                          'the arm harness cannot be derived without editing assertions')

    results, ok = [], True
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for name, raw in srcs.items():
            (tmp / name).write_bytes(raw)
        (tmp / 'arm_harness.py').write_text(harness)

        rc, out, err = run(tmp, '')
        base_ok = rc == 0 and out == (root / 'identity_binding_replay.log').read_bytes()
        print('BASELINE pins-relaxed: exit=%d stdout_identical_to_committed_log=%s'
              % (rc, base_ok))
        if not base_ok:
            return unverified('baseline not green with pins relaxed; mutations below '
                              'would be uninterpretable')

        for label, mut in ARMS:
            rc, out, err = run(tmp, mut)
            fired = rc != 0 and ('RuntimeError: ' + label) in err
            inert = (rc == 0)
            results.append((label, mut, rc, fired, inert))
            ok &= fired
            print('ARM %-24s mutation=%-16s exit=%d fired=%s'
                  % (label, mut, rc, 'YES' if fired else 'NO'))
            if inert:
                print('   NOTE: mutation was INERT (exit 0). An inert mutation is not '
                      'evidence of a missing guard.')

        rc, out, err = run(tmp, '')
        revert_ok = rc == 0 and out == (root / 'identity_binding_replay.log').read_bytes()
        print('REVERT: exit=%d green_again=%s' % (rc, revert_ok))
        ok &= revert_ok

    print()
    print('ARMS %d/%d fired under a non-inert mutation with a green baseline and a '
          'green revert.' % (sum(1 for r in results if r[3]), len(results)))
    print('SCOPE: this bounds whether HORUS\'s seven assertions discriminate. It does '
          'NOT measure natural-race prevalence, sandbox safety, authenticated '
          'provenance, or anything about the live filesystem path.')
    print('LIMIT: in the replay AS COMMITTED the `output` arm is unreachable -- any '
          'change to the pinned inputs trips an identity pin first (exit 2, loud). It '
          'is confirmed load-bearing only with the pins relaxed, and is redundant '
          'belt-and-braces rather than a gap.')
    print('RESULT=' + ('ARMS_DISCRIMINATE' if ok else 'ARMS_DO_NOT_DISCRIMINATE'))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
