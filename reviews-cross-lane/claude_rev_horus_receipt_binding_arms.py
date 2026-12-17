"""Falsifier arms for HORUS #414's identity_binding_replay.py (SOURCE_BINDING_DELTA).

Reproducing a PASS proves nothing. Each arm mutates the replay so that exactly one
of its own `require(...)` guards SHOULD fire, and asserts that it does. One must-pass
arm keeps the harness from passing vacuously, and every mutation asserts its own
textual effectiveness (unique anchor, bytes actually changed) before it is run, so an
inert edit cannot be reported as a gap.

Subject is pinned by blob id. Usage: python3 -I -B claude_rev_horus_receipt_binding_arms.py <repo-root>
"""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

LANE = 'tools/horus_receipt_integration'
REPLAY_BLOB = 'dc5c60cc08703fdd70890af71dcd9442416f44ee'
SUBJECT_BLOB = 'ba235cdce9d791b3ec9877d7e105acc09663df6e'
DIAG_BLOB = '4d039bed6f9727351473f0126a5c954122947068'
ARCHIVED_STDOUT_BLOB = 'c7e63d505388cb91e9babb978c0e5a1d1a204f4b'


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def unverified(msg):
    print('UNVERIFIED: ' + msg, file=sys.stderr)
    raise SystemExit(2)


# (name, old_bytes, new_bytes, expected_exit, expected_stderr_substring, why)
ARMS = [
    ('must_pass', b'', b'', 0, 'PASS 8/8 controlled source-binding observations',
     'unmutated copy must reproduce the archived stdout exactly'),
    ('bound_is_really_old',
     b"for label, source in [('old', old), ('bound', new)]:",
     b"for label, source in [('old', old), ('bound', old)]:",
     1, 'bound: consumed source',
     'if the repaired implementation re-read the path, the consumed-source guard must fire'),
    ('substitution_never_happens',
     b"sys.settrace(trace)\ntry:",
     b"pass\ntry:",
     1, 'old: interleaving',
     'a run where the substitution never fires must not be allowed to pass as a PASS'),
    ('anchor_after_execution',
     b"if line == '    with contextlib.redirect_stdout(io.StringIO()):')",
     b"if line == '    check(gate)')",
     1, 'old: consumed source',
     'the old arm marker must come from read-again ordering, not from the driver always writing it'),
    ('subject_pin_broken',
     b"SUBJECT = 'ba235cdce9d791b3ec9877d7e105acc09663df6e'",
     b"SUBJECT = 'ba235cdce9d791b3ec9877d7e105acc09663df6f'",
     2, 'UNVERIFIED: archived input identity mismatch',
     'the replay must refuse, not pass, when its pinned subject identity is wrong'),
]


def main():
    if len(sys.argv) != 2:
        unverified('usage: %s <repo-root>' % Path(sys.argv[0]).name)
    root = Path(sys.argv[1]).resolve() / LANE
    try:
        replay = (root / 'identity_binding_replay.py').read_bytes()
        subject = (root / 'identity_probe.py').read_bytes()
        diag = (root / 'identity_diagnostics_probe.py').read_bytes()
    except OSError as e:
        unverified('subject tree unreadable: %s' % e)
    pins = {'identity_binding_replay.py': (blob(replay), REPLAY_BLOB),
            'identity_probe.py': (blob(subject), SUBJECT_BLOB),
            'identity_diagnostics_probe.py': (blob(diag), DIAG_BLOB)}
    for name, (got, want) in pins.items():
        if got != want:
            unverified('%s is blob %s, pinned %s' % (name, got, want))

    results, failures = [], []
    for name, old_b, new_b, want_exit, want_text, why in ARMS:
        if name == 'must_pass':
            source, effective = replay, True
        else:
            occurrences = replay.count(old_b)
            source = replay.replace(old_b, new_b)
            effective = occurrences == 1 and source != replay
            if not effective:
                # An inert mutation reported as a gap is a false finding. Refuse instead.
                unverified('arm %s is inert: %d occurrences of its anchor' % (name, occurrences))
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / 'identity_binding_replay.py').write_bytes(source)
            (d / 'identity_probe.py').write_bytes(subject)
            (d / 'identity_diagnostics_probe.py').write_bytes(diag)
            p = subprocess.run([sys.executable, '-I', '-B', str(d / 'identity_binding_replay.py')],
                               capture_output=True, cwd=str(d))
        text = (p.stdout + p.stderr).decode(errors='replace')
        fired = p.returncode == want_exit and want_text in text
        stdout_ok = (name != 'must_pass') or blob(p.stdout) == ARCHIVED_STDOUT_BLOB
        ok = fired and stdout_ok
        results.append(dict(arm=name, expected_exit=want_exit, exit=p.returncode,
                            expected_signal=want_text, signal_present=want_text in text,
                            stdout_blob=blob(p.stdout), mutation_effective=effective,
                            verdict='PASS' if ok else 'FAIL', why=why))
        if not ok:
            failures.append(name)

    for r in results:
        print(json.dumps(r, sort_keys=True))
    if failures:
        print('ARMS=FAIL (%d): %s' % (len(failures), '; '.join(failures)))
        return 1
    print('ARMS=PASS %d/%d — every guard in identity_binding_replay.py is load-bearing'
          % (len(results), len(ARMS)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
