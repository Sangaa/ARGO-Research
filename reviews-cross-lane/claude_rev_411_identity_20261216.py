#!/usr/bin/env python3
"""Review of #411 — stable operation identity across a lost acknowledgement.

The claim is that a retry after a lost reply must not repeat the effect, and
that four situations must be told apart: a new request, the same request again,
the same identity with different content, and a different identity with the
same content. Measured by running the entrypoint, with the store read directly
afterwards, because a status string is not evidence that nothing was written.

    python3 -I claude_rev_411_identity_20261216.py <dir holding the modules>
"""
import os, subprocess, sqlite3, sys, tempfile, unicodedata
from collections import Counter
from contextlib import closing

def main(argv) -> int:
    d = os.path.normpath(argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), '..', 'tools',
        'continuity_recovery'))
    need = ('hermuz_r30.py', 'hermuz_r31.py', 'hermuz_r31_identity.py')
    for mod in need:
        if not os.path.isfile(os.path.join(d, mod)):
            print('UNVERIFIED: %s not found in %s; the identity module is in an '
                  'open request and is not on main, so point this at a tree that '
                  'holds all of %s' % (mod, d, ', '.join(need)))
            return 2
    sys.path.insert(0, d)
    import hermuz_r31 as R
    import hermuz_r31_identity as I
    bad = []

    def store():
        t = tempfile.mkdtemp()
        p, w = os.path.join(t, 'log.db'), os.path.join(t, 'wit.db')
        R.setup(p, w)
        return p, w

    def events(p):
        with closing(sqlite3.connect(p)) as db:
            return db.execute('SELECT COUNT(*) FROM events').fetchone()[0]

    print('1) the four situations the entrypoint claims to separate')
    p, w = store()
    for label, args, want in [
            ('a new request', ('op-1', 'A'), 'APPLIED'),
            ('the same request again', ('op-1', 'A'), 'ALREADY_APPLIED'),
            ('same identity, other content', ('op-1', 'B'), 'CONFLICT'),
            ('other identity, same content', ('op-2', 'A'), 'APPLIED')]:
        got = I.request(p, w, *args)
        ok = got == want
        print('   %-30s %-18s %s' % (label, got, 'ok' if ok else 'expected ' + want))
        if not ok:
            bad.append(label)

    print('\n2) the reply is lost AFTER the append; a retry must not repeat it')
    p, w = store()
    code = ("import sys;sys.path.insert(0,%r);import hermuz_r31_identity as I;"
            "I.request(%r,%r,'op-x','p',crash='lost_reply')" % (d, p, w))
    rc = subprocess.run([sys.executable, '-I', '-c', code],
                        capture_output=True).returncode
    before = events(p)
    got = I.request(p, w, 'op-x', 'p')
    after = events(p)
    ok = rc == 76 and before == 1 and got == 'ALREADY_APPLIED' and after == before
    print('   first call exited %d, %d event stored, retry says %s, %d event after'
          % (rc, before, got, after))
    print('   %s' % ('ok -- the effect was not repeated' if ok else 'UNEXPECTED'))
    if not ok:
        bad.append('lost reply')

    print('\n3) malformed input must be refused with nothing written')
    p, w = store()
    for label, rid, pay in [('lone surrogate identity', '\ud800', 'p'),
                            ('lone surrogate content', 'op', '\ud800'),
                            ('empty identity', '', 'p'),
                            ('identity not a string', 7, 'p'),
                            ('content not a string', 'op', 7)]:
        try:
            got = I.request(p, w, rid, pay)
        except Exception as exc:
            got = 'RAISED:' + type(exc).__name__
        ok = got == 'INVALID_REQUEST'
        print('   %-26s %-18s %s' % (label, got, 'ok' if ok else 'UNEXPECTED'))
        if not ok:
            bad.append(label)
    if events(p):
        print('   WROTE %d event(s) while refusing' % events(p))
        bad.append('wrote while refusing')
    else:
        print('   nothing written by any of the five  ok')

    print('\n4) eight concurrent callers, one identity')
    p, w = store()
    code = ("import sys;sys.path.insert(0,%r);import hermuz_r31_identity as I;"
            "print(I.request(%r,%r,'op-c','p'))" % (d, p, w))
    procs = [subprocess.Popen([sys.executable, '-I', '-c', code],
                              stdout=subprocess.PIPE, text=True) for _ in range(8)]
    seen = Counter(x.communicate()[0].strip() for x in procs)
    ok = seen.get('APPLIED') == 1 and events(p) == 1
    # Counter keeps insertion order, and insertion order here follows which of the
    # eight processes answered APPLIED, so the printed mapping reordered itself
    # between runs (THOTH, Research #572). Sorted: the counts are the claim, the
    # winner's index is not, and it cannot be reproduced in any case.
    print('   %s, %d event stored  %s' % (dict(sorted(seen.items())), events(p),
                                          'ok' if ok else 'UNEXPECTED'))
    if not ok:
        bad.append('concurrency')

    print('\n5) declared limits, confirmed rather than assumed')
    p, w = store()
    R.operate(p, w, event='plain text, not an envelope')
    first, second = I.request(p, w, 'op-1', 'p'), I.request(p, w, 'op-1', 'p')
    print('   a foreign event in the store -> %s, then %s' % (first, second))
    print('      fails closed, but PERMANENTLY: the name UNKNOWN invites a retry')
    print('      and no retry through this entrypoint can clear it.')
    p, w = store()
    a = unicodedata.normalize('NFC', 'é')
    b = unicodedata.normalize('NFD', 'é')
    print('   identity by literal text: NFC -> %s, NFD -> %s, %d events for one'
          % (I.request(p, w, a, 'p'), I.request(p, w, b, 'p'), events(p)))
    print('      human identity. The house must FIX how operation identities are')
    print('      produced; this entrypoint cannot infer it.')
    print('   the lock is keyed on the witness path while the dedup reads the log')
    print('      path, so exclusion holds only for callers passing the SAME')
    print('      witness. That is a precondition the docstring does not state.')

    print('\nRESULT=%s' % ('ACCEPT_IN_SCOPE' if not bad else 'FINDINGS: ' + '; '.join(bad)))
    print('MEASURED at #411 head ddd49830fbf5923e6c7948333960d8b909cdf64e, by')
    print('  running the entrypoint and reading the store directly after each')
    print('  case. NOT a claim about loads above eight callers, about stores')
    print('  shared with a direct archive writer, or about external effects,')
    print('  which this entrypoint does not reach.')
    return 0 if not bad else 1

if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
