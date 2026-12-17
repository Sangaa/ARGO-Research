#!/usr/bin/env python3
"""CLAUDE's control for the review of HORUS #530 (R6): what does result() refuse?

Deposited after the repository's automated reviewer found, correctly, that the
review record claimed twelve MEASURED rows and shipped only prose. AGENTS.md
section 3.D requires actual stdout, command and source SHA with a measured
claim; this file is the command, and its .log beside it is the stdout.

    python3 -I claude_rev_530_result_shapes.py <horus_tools_discovery_guard_r6.py>

A PINNED RECORD HAS TO ASSERT ITS PIN. The subject is pinned by Git blob
dbfdeee929c2942187c2305a9370884862032405, the blob at HORUS's head
f2c6c7bc4edc33e6b936fcf0a9714281a0d7ce45. If the file handed to this control is
a different blob the answer is UNVERIFIED and the pin is named -- never a pass
against an unknown subject.

EXIT: 0 every row matched; 1 a row disagreed; 2 UNVERIFIED (no subject, wrong
blob, or the subject would not import).

SCOPE: what result() accepts and refuses on these twelve inputs. NOT that R6 is
correct, NOT that its 43 arms are load-bearing -- no arm was mutated, which the
record states as UNAVAILABLE. The directory row is the case HORUS declares
unfixed; it is here to show it reproduces exactly as declared, not as a defect
this control found.
"""
import hashlib
import importlib.util
import json
import pathlib
import sys
import tempfile

PINNED_BLOB = 'dbfdeee929c2942187c2305a9370884862032405'

GOOD = {'run': 5, 'failures': 0, 'errors': 0, 'skipped': 0,
        'expected_failures': 0, 'unexpected_successes': 0}

# label, payload (str = text, bytes = raw, None = make a directory), expected
ROWS = [
    ('the wrapper\'s own six int fields', json.dumps(GOOD), 'dict'),
    ('run as a float', json.dumps(dict(GOOD, run=5.0)), 'BAD'),
    ('failures as false (the seed-sweep bool lesson)',
     json.dumps(dict(GOOD, failures=False)), 'BAD'),
    ('run as a string', json.dumps(dict(GOOD, run='5')), 'BAD'),
    ('a seventh key', json.dumps(dict(GOOD, extra=1)), 'BAD'),
    ('five keys instead of six',
     json.dumps({k: v for k, v in list(GOOD.items())[:5]}), 'BAD'),
    ('an empty list', '[]', 'BAD'),
    ('a write cut mid-json.dump', '{"run": 3', 'BAD'),
    ("deep nesting, F2's RecursionError", '[' * 200000, 'BAD'),
    ('invalid UTF-8 before valid JSON', b'\xff\xfe{"run": 5}', 'BAD'),
    ('a dict as a value', json.dumps(dict(GOOD, run={'a': 1})), 'BAD'),
    ('the result path is a DIRECTORY (HORUS declares this unfixed)',
     None, 'RAISES IsADirectoryError'),
]


def git_blob(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def main(argv) -> int:
    if len(argv) != 2:
        print('UNVERIFIED: usage: %s <horus_tools_discovery_guard_r6.py>'
              % pathlib.Path(argv[0]).name)
        return 2
    subject = pathlib.Path(argv[1]).resolve()
    if not subject.is_file():
        print('UNVERIFIED: no such subject: %s' % subject)
        return 2
    got_blob = git_blob(subject)
    print('subject            %s' % subject.name)
    print('git blob measured  %s' % got_blob)
    print('git blob pinned    %s' % PINNED_BLOB)
    if got_blob != PINNED_BLOB:
        print('UNVERIFIED: the subject is not the pinned blob; nothing was measured')
        return 2
    sys.path.insert(0, str(subject.parent))      # R6 imports R2 from beside it
    try:
        spec = importlib.util.spec_from_file_location('r6_under_review', subject)
        r6 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(r6)
    except Exception as e:                        # noqa: BLE001 - reported, not hidden
        print('UNVERIFIED: the subject would not import: %s: %s'
              % (type(e).__name__, e))
        return 2
    print('python             %s' % sys.version.split()[0])
    print()
    d = pathlib.Path(tempfile.mkdtemp(prefix='claude-rev-530-'))
    bad = []
    for label, payload, want in ROWS:
        p = d / 'res.json'
        if payload is None:
            p.mkdir()
        elif isinstance(payload, bytes):
            p.write_bytes(payload)
        else:
            p.write_text(payload, encoding='utf-8')
        try:
            r = r6.result(p)
            got = 'dict' if type(r) is dict else r
        except Exception as e:                    # noqa: BLE001 - the point of a row
            got = 'RAISES %s' % type(e).__name__
        ok = got == want
        if not ok:
            bad.append('%s: got %r wanted %r' % (label, got, want))
        print('  %s %-58s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if payload is None:
            p.rmdir()
        else:
            p.unlink()
    d.rmdir()
    print()
    print('RESULT_SHAPES=%s  (%d row(s) disagreed)'
          % ('PASS' if not bad else 'FAIL', len(bad)))
    for b in bad:
        print('  ' + b)
    print('SCOPE: what result() accepts and refuses on these twelve inputs, at the')
    print('  pinned blob. NOT that R6 is correct, and NOT that its 43 arms are')
    print('  load-bearing -- no arm was mutated. The last row is HORUS\'s own')
    print('  declared unfixed case, reproduced, not a defect found here.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
