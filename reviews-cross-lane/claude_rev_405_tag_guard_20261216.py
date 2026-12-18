#!/usr/bin/env python3
"""Review of #405: does the R10 tag guard stop the crash without moving a verdict?

The claim under review is that a malformed authentication tag should produce a
STRUCTURED REFUSAL rather than an exception, while the archived gate's own
claim-validation precedence is preserved. Both halves are measured here against
the archived gate and the proposed guard SIDE BY SIDE, because "it no longer
crashes" and "it still decides the same way" are two different claims and a
repair can buy the first with the second.

Run from a checkout that has tools/authorization_recovery/hermuz_r10.py and the
guard from #405 beside it:

    python3 -I claude_rev_405_tag_guard_20261216.py <dir holding both modules>
"""
import itertools, os, sys

def main(argv) -> int:
    d = argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), '..', 'tools',
        'authorization_recovery')
    d = os.path.normpath(d)
    for mod in ('hermuz_r10.py', 'hermuz_r10_tag_guard.py'):
        if not os.path.isfile(os.path.join(d, mod)):
            print('UNVERIFIED: %s not found in %s; the guard is in an open '
                  'request and is not on main, so point this at a tree that '
                  'holds both modules' % (mod, d))
            return 2
    sys.path.insert(0, d)
    import hermuz_r10 as A
    import hermuz_r10_tag_guard as G

    KEY = b'fixture-only'
    E = dict(zip(A.FIELDS, ['repoA', 'repoB', 'head1', 'review', 'sha256:abc']))
    C = dict(E, issued=10, expires=20, nonce='n1')
    good = A.sign(C, KEY)
    bad = []

    def call(fn, *a):
        try:
            return fn(*a)
        except Exception as exc:
            return 'RAISED:' + type(exc).__name__

    # 1. The crash the repair exists to remove. hmac.compare_digest refuses a
    #    non-ASCII str, so the archived gate raises where a verdict belongs.
    print('1) tags that made the archived gate raise')
    for label, tag in [('non-ASCII', 'توقيع' * 10),
                       ('emoji', 'x' * 60 + '\U0001f600'),
                       ('lone surrogate', '\ud800' * 64)]:
        a, g = call(A.gate, C, tag, E, KEY, 15, ()), call(G.gate, C, tag, E, KEY, 15, ())
        ok = a.startswith('RAISED:') and g == 'UNAUTHENTICATED'
        print('   %-16s archived=%-18s guarded=%-16s %s'
              % (label, a, g, 'ok' if ok else 'UNEXPECTED'))
        if not ok:
            bad.append('crash/' + label)

    # 2. The other half: no verdict the archived gate already gave may move.
    print('\n2) every verdict the archived gate already gave')
    claims = [C, dict(C, scope=''), dict(C, issued=True), dict(C, source='other'),
              {k: v for k, v in C.items() if k != 'nonce'}, dict(C, expires=10)]
    tags = [good, A.sign(C, b'other'), good.upper(), 'a' * 64, '', 'z' * 64,
            good + ' ', good + '\n', good[:63], good + 'a']
    moved, total = [], 0
    for c, t, now, rev in itertools.product(claims, tags, (9, 15, 20), ((), {'n1'})):
        total += 1
        a, g = call(A.gate, c, t, E, KEY, now, rev), call(G.gate, c, t, E, KEY, now, rev)
        if a != g:
            moved.append((t[:16], a, g))
    for t, a, g in moved[:6]:
        print('   MOVED tag=%r archived=%s guarded=%s' % (t, a, g))
    print('   %d combinations, %d verdicts moved' % (total, len(moved)))
    if moved:
        bad.append('%d moved verdicts' % len(moved))

    # 3. The precedence the guard's own comment claims: an invalid CLAIM must
    #    still win over the tag, including a tag that used to raise.
    print('\n3) claim-validation precedence, against a tag that used to raise')
    for label, c in [('missing field', {k: v for k, v in C.items() if k != 'nonce'}),
                     ('empty scope', dict(C, scope='')),
                     ('bool issued', dict(C, issued=True)),
                     ('extra field', dict(C, extra=1))]:
        g = call(G.gate, c, 'توقيع' * 10, E, KEY, 15, ())
        ok = g == 'INVALID'
        print('   %-14s guarded=%-16s %s' % (label, g, 'held' if ok else 'LOST'))
        if not ok:
            bad.append('precedence/' + label)

    # 4. A str SUBCLASS carrying a valid tag. `type(tag) is not str` rejects it,
    #    which looks like a false refusal until you notice the ARCHIVED gate uses
    #    the same test and already rejected it. The guard mirrors it exactly,
    #    which is why this is a control and not a finding.
    print('\n4) a str subclass carrying a valid tag')
    class Tag(str):
        pass
    a, g = call(A.gate, C, Tag(good), E, KEY, 15, ()), call(G.gate, C, Tag(good), E, KEY, 15, ())
    print('   archived=%s guarded=%s %s' % (a, g, 'same' if a == g else 'MOVED'))
    if a != g:
        bad.append('str subclass')

    print('\nRESULT=%s' % ('ACCEPT_IN_SCOPE' if not bad else 'FINDINGS: ' + '; '.join(bad)))
    print('MEASURED by running both gates on the same inputs, at #405 head')
    print('  37ed275e2e0b9222b29363cd136f231b6691ec50.')
    print('SCOPE. The guard sanitises `tag`, which is the untrusted input, and')
    print('  nothing else. Measured separately: `revoked` not iterable, `expected`')
    print('  missing a field, `key` not bytes and `now` not a number each still')
    print('  raise through the guard. Those four come from the house, not from the')
    print('  request, so raising on them is a different risk class and arguably')
    print('  right -- but "structured refusal" is a property of the tag path only,')
    print('  not of the gate. This review says nothing about the separate R11')
    print('  storage gap, and nothing about concurrency, which it did not test.')
    return 0 if not bad else 1

if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
