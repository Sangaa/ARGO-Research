"""Bound the discriminating power of HORUS #414's eight-case diagnostic contract.

HORUS declares the scope as "fixed two required IDs, not a general schema". This puts a
MEASURED number on that: over a fixed, declared mutant family of the archived subject's
gate, how many mutants do the eight cases reject, and does any mutant that survives the
eight differ from the original on a wider enumerated input space?

Subject pinned by blob id. Usage: python3 -I -B claude_rev_horus_diag_coverage.py <repo-root>
"""
import hashlib, itertools, json, sys
from collections import Counter
from pathlib import Path

LANE = 'tools/horus_receipt_integration'
SUBJECT_BLOB = 'ba235cdce9d791b3ec9877d7e105acc09663df6e'
DIAG_BLOB = '4d039bed6f9727351473f0126a5c954122947068'

# The eight cases, read out of the archived diagnostic, not retyped from its prose.
ANCHOR = "CASES = ("


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def unverified(msg):
    print('UNVERIFIED: ' + msg, file=sys.stderr)
    raise SystemExit(2)


def load_gate(src_text):
    ns = {'__name__': '<mutant>', 'Counter': Counter}
    exec(compile(src_text, '<mutant>', 'exec'), ns)
    return ns['gate']


# Declared mutant family: each is a single textual edit of the archived gate body.
# 'equivalent' marks edits expected to be behaviourally identical — they are the
# control against calling an inert edit a caught defect.
MUTANTS = [
    ('erase_missing', "missing=dict(a-b)", "missing={}", False),
    ('erase_unexpected', "unexpected=dict(b-a)", "unexpected={}", False),
    ('collapse_counts', "unexpected=dict(b-a)", "unexpected={k:1 for k in b-a}", False),
    ('swap_diffs', "missing=dict(a-b),unexpected=dict(b-a)", "missing=dict(b-a),unexpected=dict(a-b)", False),
    ('ok_from_missing_only', "ok=a==b", "ok=not dict(a-b)", False),
    ('ok_from_unexpected_only', "ok=a==b", "ok=not dict(b-a)", False),
    ('ok_from_length', "ok=a==b", "ok=len(observed)==len(required)", False),
    ('ok_from_set_equality', "ok=a==b", "ok=set(observed)==set(required)", False),
    ('ok_always_false', "ok=a==b", "ok=False", False),
    ('ok_subset', "ok=a==b", "ok=not (a-b)", False),
    # declared-equivalent controls
    # Declared equivalent WITH its reason, so an inert edit is never read as a caught defect:
    #   required=('A','B') gives every required element count 1, so no a-b count can exceed 1.
    ('collapse_missing_counts', "missing=dict(a-b)", "missing={k:1 for k in a-b}", True),
    ('reorder_required', "required=('A','B')", "required=('B','A')", True),
    ('ok_via_counters', "ok=a==b", "ok=(not (a-b)) and (not (b-a))", True),
    ('missing_via_items', "missing=dict(a-b)", "missing={k:v for k,v in (a-b).items()}", True),
]


def main():
    if len(sys.argv) != 2:
        unverified('usage: %s <repo-root>' % Path(sys.argv[0]).name)
    root = Path(sys.argv[1]).resolve() / LANE
    try:
        subject = (root / 'identity_probe.py').read_bytes()
        diag = (root / 'identity_diagnostics_probe.py').read_bytes()
    except OSError as e:
        unverified('subject tree unreadable: %s' % e)
    if blob(subject) != SUBJECT_BLOB:
        unverified('identity_probe.py is blob %s, pinned %s' % (blob(subject), SUBJECT_BLOB))
    if blob(diag) != DIAG_BLOB:
        unverified('identity_diagnostics_probe.py is blob %s, pinned %s' % (blob(diag), DIAG_BLOB))

    # Read the eight cases out of the archived diagnostic itself.
    dtext = diag.decode()
    if dtext.count(ANCHOR) != 1:
        unverified('CASES table anchor is not unique in the archived diagnostic')
    ns = {}
    start = dtext.index(ANCHOR)
    end = dtext.index('\n)\n', start) + 3
    exec(compile(dtext[start:end], '<cases>', 'exec'), ns)
    cases = ns['CASES']
    if len(cases) != 8:
        unverified('expected eight cases, read %d' % len(cases))

    # Only the gate definition is exercised; the subject's own self-test is not re-run.
    stext = subject.decode()
    cut = stext.index('for observed,want in')
    gate_src = stext[:cut]
    base = load_gate(gate_src)

    # Original must satisfy all eight, or nothing below means anything.
    for name, observed, missing, unexpected, ok in cases:
        want = dict(missing=missing, unexpected=unexpected, ok=ok)
        if base(observed) != want:
            unverified('archived gate fails its own case %s' % name)

    wide = [t for n in range(0, 5) for t in itertools.product('ABC', repeat=n)]

    rows, inconsistent = [], []
    for name, old, new, equivalent in MUTANTS:
        if gate_src.count(old) != 1:
            unverified('mutant %s is inert: %d occurrences of its anchor' % (name, gate_src.count(old)))
        g = load_gate(gate_src.replace(old, new))
        caught_by_8 = [c[0] for c in cases if g(c[1]) != dict(missing=c[2], unexpected=c[3], ok=c[4])]
        differs_wide = [t for t in wide if g(t) != base(t)]
        row = dict(mutant=name, declared_equivalent=equivalent,
                   rejected_by_eight_cases=bool(caught_by_8),
                   first_rejecting_case=caught_by_8[0] if caught_by_8 else None,
                   differs_on_wide_space=len(differs_wide),
                   first_wide_difference=''.join(differs_wide[0]) if differs_wide else None)
        rows.append(row)
        # Consistency: an edit declared equivalent must differ nowhere; a real mutant
        # rejected by nothing while differing somewhere is an escape.
        if equivalent and (caught_by_8 or differs_wide):
            inconsistent.append(name + ':declared-equivalent-but-differs')
        if not equivalent and not differs_wide:
            inconsistent.append(name + ':inert-not-a-mutant')

    for r in rows:
        print(json.dumps(r, sort_keys=True))

    # Closure test: does ONE extra case — a required element duplicated while every
    # required element is still present — reject whatever escaped the eight?
    extra = ('duplicate_and_complete', ('A', 'A', 'B'))
    if any(c[1] == extra[1] for c in cases):
        unverified('the proposed extra case is already in the archived eight')
    closure = []
    for name, old, new, equivalent in MUTANTS:
        if equivalent:
            continue
        g = load_gate(gate_src.replace(old, new))
        rejected_by_8 = any(g(c[1]) != dict(missing=c[2], unexpected=c[3], ok=c[4]) for c in cases)
        if not rejected_by_8:
            closure.append(dict(mutant=name, extra_case=''.join(extra[1]),
                                rejected_by_extra_case=g(extra[1]) != base(extra[1]),
                                mutant_says=g(extra[1]), archived_gate_says=base(extra[1])))
    for c in closure:
        print(json.dumps(c, sort_keys=True))

    real = [r for r in rows if not r['declared_equivalent']]
    caught = [r for r in real if r['rejected_by_eight_cases']]
    escapes = [r for r in real if not r['rejected_by_eight_cases'] and r['differs_on_wide_space']]
    print(json.dumps(dict(wide_space_size=len(wide), declared_mutants=len(MUTANTS),
                          real_mutants=len(real), rejected_by_eight=len(caught),
                          escaped_eight_but_differ=len(escapes),
                          escaped=[r['mutant'] for r in escapes]), sort_keys=True))
    if inconsistent:
        print('COVERAGE=UNSOUND: ' + '; '.join(inconsistent))
        return 1
    if len(caught) != len(real):
        print('COVERAGE=PARTIAL: the eight cases reject %d of %d declared mutants; %d escape'
              % (len(caught), len(real), len(escapes)))
        return 0
    print('COVERAGE=TOTAL over this declared family: the eight cases reject %d of %d real mutants'
          % (len(caught), len(real)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
