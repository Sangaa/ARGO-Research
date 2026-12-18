"""Does HORUS #489's R02 ninth case close the #475 coverage gap for the WHOLE declared
mutant family, or only for the set-equality mutant HORUS tested?

HORUS asked this directly on #489 (ARGO-Research#489 review request, 2026-12-17T12:52:14Z).
#475 measured COVERAGE=PARTIAL: the R01 eight cases reject 9 of 10 declared mutants, and
`ok_from_set_equality` escapes. HORUS's R02 adds one case, `present-plus-duplicate`
('A','A','B'), and his control arm M1 exercises that one mutant only.

This tool answers the asked question and then goes past it:

  FAMILY A - the ten real mutants are READ OUT of #475's own tool (blob-pinned), not
             retyped here, so the family cannot drift between the two measurements.
  FAMILY B - an extension family declared in this file: further single-edit mutants of
             the same gate, written to probe whether anything realistic still survives
             nine cases. Declared before it was run.

For each mutant: is it rejected by the R01 eight, by the R02 nine, and does it differ from
the archived gate anywhere on the enumerated input space {A,B,C}^0..4 (121 inputs)?

A mutant that differs nowhere is classified `equivalent` and never counted as an escape;
a mutant whose textual anchor is not unique makes the run REFUSE (exit 2) rather than
report an inert edit as a closed gap. That refusal is the lesson #475 recorded about its
own harness, kept here.

Exit 0 = measurement complete. Exit 1 = a real mutant escapes the R02 nine.
Exit 2 = UNVERIFIED: nothing was measured (bad pin, unreadable tree, inert anchor,
         or the archived gate failing its own fixtures).

Usage: python3 -I -B claude_rev_horus_r02_closure.py <research-repo-root>
"""
import hashlib, itertools, json, sys
from collections import Counter
from pathlib import Path

LANE = 'tools/horus_receipt_integration'
FAMILY_TOOL = 'reviews-cross-lane/claude_rev_horus_diag_coverage.py'

# Blob identities, all read from the trees this review names, not from prose.
PIN = {
    FAMILY_TOOL: '4debbd5f3bb67d8772005734c9671877bc09c224',          # main 2de02f01816d
    LANE + '/identity_probe.py': 'ba235cdce9d791b3ec9877d7e105acc09663df6e',
    LANE + '/identity_diagnostics_probe.py': '4d039bed6f9727351473f0126a5c954122947068',
    LANE + '/identity_diagnostics_probe_r02.py': 'c4a2509c80fec0ba197dbde8dda3ff33528c2b64',  # PR#489 head 6841dff49fd6
}

# FAMILY B, declared here before execution. Each entry is one textual edit of the gate
# body, with `equivalent` stating the prediction. A prediction that turns out wrong is
# reported as an inconsistency, not quietly corrected.
FAMILY_B = [
    # ok-predicate edits that a reviewer might plausibly write
    ('okB_subset_and_length', "ok=a==b", "ok=(not (a-b)) and len(observed)==len(required)", True),
    ('okB_superset_and_length', "ok=a==b", "ok=(not (b-a)) and len(observed)==len(required)", True),
    ('okB_symmetric_diff_equal', "ok=a==b", "ok=(a-b)==(b-a)", True),
    ('okB_diff_sizes_equal', "ok=a==b", "ok=sum((a-b).values())==sum((b-a).values())", False),
    ('okB_diff_keycount_equal', "ok=a==b", "ok=len(a-b)==len(b-a)", False),
    ('okB_set_superset', "ok=a==b", "ok=set(observed)>=set(required)", False),
    ('okB_set_subset', "ok=a==b", "ok=set(observed)<=set(required)", False),
    ('okB_distinct_counts_equal', "ok=a==b", "ok=len(set(observed))==len(set(required))", False),
    ('okB_sorted_set_equal', "ok=a==b", "ok=sorted(set(observed))==sorted(set(required))", False),
    ('okB_no_missing_or_no_unexpected', "ok=a==b", "ok=(not (a-b)) or (not (b-a))", False),
    ('okB_length_and_set', "ok=a==b", "ok=set(observed)==set(required) and len(observed)==len(required)", True),
    ('okB_count_of_first_required', "ok=a==b", "ok=b[required[0]]==a[required[0]]", False),
    ('okB_total_only', "ok=a==b", "ok=sum(b.values())==sum(a.values())", False),
    ('okB_nonempty_subset', "ok=a==b", "ok=bool(observed) and not (a-b)", False),
    ('okB_tuple_equality', "ok=a==b", "ok=tuple(observed)==tuple(required)", False),
    # evidence-field edits (the fields a human reads beside the verdict)
    ('okB_missing_from_sets', "missing=dict(a-b)", "missing={k:1 for k in set(required)-set(observed)}", True),
    ('okB_unexpected_from_sets', "unexpected=dict(b-a)", "unexpected={k:1 for k in set(observed)-set(required)}", False),
    ('okB_unexpected_total', "unexpected=dict(b-a)", "unexpected={'n':sum((b-a).values())} if (b-a) else {}", False),
    ('okB_missing_dropped_when_ok', "missing=dict(a-b)", "missing=dict(a-b) if (b-a) or (a-b) else {}", True),
    ('okB_required_reversed_pair', "required=('A','B')", "required=('A','A')", False),
]


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def unverified(msg):
    print('UNVERIFIED: ' + msg, file=sys.stderr)
    raise SystemExit(2)


def read_pinned(root, rel):
    try:
        raw = (root / rel).read_bytes()
    except OSError as e:
        unverified('%s unreadable: %s' % (rel, e))
    got = blob(raw)
    if got != PIN[rel]:
        unverified('%s is blob %s, pinned %s' % (rel, got, PIN[rel]))
    return raw.decode()


def read_block(text, anchor, closer, what):
    """Lift a literal block out of a source file and evaluate it there."""
    if text.count(anchor) != 1:
        unverified('%s anchor is not unique (%d occurrences)' % (what, text.count(anchor)))
    start = text.index(anchor)
    end = text.index(closer, start) + len(closer)
    ns = {}
    exec(compile(text[start:end], '<' + what + '>', 'exec'), ns)
    return ns


def load_gate(src):
    ns = {'__name__': '<mutant>', 'Counter': Counter}
    exec(compile(src, '<mutant>', 'exec'), ns)
    return ns['gate']


def verdict(gate, case):
    _, observed, missing, unexpected, ok = case
    return gate(observed) == dict(missing=missing, unexpected=unexpected, ok=ok)


def main():
    if len(sys.argv) != 2:
        unverified('usage: %s <research-repo-root>' % Path(sys.argv[0]).name)
    root = Path(sys.argv[1]).resolve()

    family_src = read_pinned(root, FAMILY_TOOL)
    subject_src = read_pinned(root, LANE + '/identity_probe.py')
    r01_src = read_pinned(root, LANE + '/identity_diagnostics_probe.py')
    r02_src = read_pinned(root, LANE + '/identity_diagnostics_probe_r02.py')

    # The ten real mutants, read out of #475's tool. Declared-equivalent controls there
    # are dropped: this run re-derives equivalence by measurement instead of by label.
    family_a = [m for m in read_block(family_src, 'MUTANTS = [', '\n]\n', 'MUTANTS')['MUTANTS']
                if not m[3]]
    if len(family_a) != 10:
        unverified('expected ten real mutants in %s, read %d' % (FAMILY_TOOL, len(family_a)))
    family_a = [(n, old, new, False) for n, old, new, _ in family_a]

    eight = read_block(r01_src, 'CASES = (', '\n)\n', 'R01 CASES')['CASES']
    nine = read_block(r02_src, 'CASES = (', '\n)\n', 'R02 CASES')['CASES']
    if len(eight) != 8 or len(nine) != 9:
        unverified('read %d R01 cases and %d R02 cases, expected 8 and 9' % (len(eight), len(nine)))
    new_cases = [c[0] for c in nine if c[0] not in {d[0] for d in eight}]
    if len(new_cases) != 1:
        unverified('R02 adds %d cases, not one: %r' % (len(new_cases), new_cases))

    gate_src = subject_src[:subject_src.index('for observed,want in')]
    base = load_gate(gate_src)

    # Must-pass: the archived gate satisfies both fixture sets, or nothing below means
    # anything. This is the arm that keeps a PASS from being vacuous.
    for case in nine:
        if not verdict(base, case):
            unverified('archived gate fails R02 case %s' % case[0])
    for case in eight:
        if not verdict(base, case):
            unverified('archived gate fails R01 case %s' % case[0])

    wide = [t for n in range(0, 5) for t in itertools.product('ABC', repeat=n)]

    rows, inconsistent, escapes_nine, escapes_eight = [], [], [], []
    for family, name_of in ((family_a, 'A:#475'), (FAMILY_B, 'B:this-review')):
        for name, old, new, predicted_equivalent in family:
            if gate_src.count(old) != 1:
                unverified('mutant %s is inert: %d occurrences of its anchor'
                           % (name, gate_src.count(old)))
            mutated = gate_src.replace(old, new)
            if mutated == gate_src:
                unverified('mutant %s rewrote nothing' % name)
            try:
                g = load_gate(mutated)
            except Exception as e:                      # a mutant that will not run is not a mutant
                unverified('mutant %s does not load: %s: %s' % (name, type(e).__name__, e))
            try:
                differs = [t for t in wide if g(t) != base(t)]
            except Exception as e:
                unverified('mutant %s raises on the enumerated space: %s: %s'
                           % (name, type(e).__name__, e))
            rej8 = [c[0] for c in eight if not verdict(g, c)]
            rej9 = [c[0] for c in nine if not verdict(g, c)]
            equivalent = not differs
            row = dict(family=name_of, mutant=name, equivalent_measured=equivalent,
                       predicted_equivalent=predicted_equivalent,
                       differs_on_121=len(differs),
                       first_difference=''.join(differs[0]) if differs else None,
                       rejected_by_r01_eight=bool(rej8), first_r01_case=rej8[0] if rej8 else None,
                       rejected_by_r02_nine=bool(rej9), first_r02_case=rej9[0] if rej9 else None,
                       rejected_only_by_new_case=(not rej8) and rej9 == new_cases)
            rows.append(row)
            if equivalent != predicted_equivalent:
                inconsistent.append('%s:predicted_equivalent=%s measured=%s'
                                    % (name, predicted_equivalent, equivalent))
            if not equivalent and not rej9:
                escapes_nine.append(name)
            if not equivalent and not rej8:
                escapes_eight.append(name)

    for r in rows:
        print(json.dumps(r, sort_keys=True))

    real = [r for r in rows if not r['equivalent_measured']]
    real_a = [r for r in real if r['family'] == 'A:#475']
    closed_by_new = [r['mutant'] for r in rows if r['rejected_only_by_new_case']]
    print(json.dumps(dict(
        enumerated_inputs=len(wide), new_case=new_cases[0],
        family_a_real=len(real_a), family_a_rejected_by_nine=len([r for r in real_a if r['rejected_by_r02_nine']]),
        all_real=len(real), rejected_by_nine=len([r for r in real if r['rejected_by_r02_nine']]),
        escaped_r01_eight=sorted(escapes_eight), escaped_r02_nine=sorted(escapes_nine),
        closed_only_by_the_new_case=sorted(closed_by_new),
        equivalence_predictions_wrong=sorted(inconsistent)), sort_keys=True))

    if inconsistent:
        print('R02_CLOSURE=UNSOUND: ' + '; '.join(inconsistent))
        return 1
    if escapes_nine:
        print('R02_CLOSURE=PARTIAL: %d real mutants escape the nine cases: %s'
              % (len(escapes_nine), ', '.join(sorted(escapes_nine))))
        return 1
    print('R02_CLOSURE=TOTAL over both declared families: the nine cases reject all %d real '
          'mutants (%d from #475, %d declared here); the R01 eight left %d of them standing'
          % (len(real), len(real_a), len(real) - len(real_a), len(escapes_eight)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
