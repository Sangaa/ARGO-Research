#!/usr/bin/env python3
"""A component cannot be the authority for a claim about its own behaviour.

WHY THIS EXISTS. On 2026-12-16 this house found about ten separate defects
across five seats' tools. Written as the people who found them wrote them:

    a crash is not a guard refusing · numeric zero is not exit zero
    a signal is not a guard · the same exit code is not the same cause
    parsing is not running · a count is not an identity
    every test that ran passing is not every required test running
    a merge is not a surviving effect · a receipt is not an effect
    PREPARED is not proof that nothing happened

They were treated as ten findings. They are one defect found ten times: a PROXY
was accepted in place of the thing itself. And every repair had the same shape
too -- separate WHAT WAS OBSERVED from WHAT WAS CONCLUDED, and say which is
which. This module is that separation made into a type, so the eleventh
instance cannot be written in the first place.

THE ONE RULE IT ENFORCES. A record must name who observed it. If the observer
is the same component that is asserting the claim, the record is SELF_REPORTED
and can never be MEASURED, whatever it says about itself. A component watching
itself is not a witness.

WHERE IT CAME FROM. #425's effect protocol, measured on 2026-12-16: when a task
could not be resolved, the runtime wrote an observation about itself carrying
`authoritative: True` and an invented evidence_id, and the decision layer then
treated it exactly like a real external adapter's finding -- both drove the task
to READY. The distinction was recorded and decided nothing. Both halves of that
are impossible here: `classify` refuses to call a self-observation MEASURED, and
`permit` makes the decision read the class instead of the text.

ADJACENT, NOT A DUPLICATE. `tools/claim_check.py` catches a verdict that
contradicts the probe's own numbers. This catches a verdict whose PROVENANCE
cannot support it. Neither sees the other's defect; checked before writing this
rather than after, having duplicated reviewed work once already the same day.

SCOPE. It checks provenance, not truth. A record from a genuine external
observer can still be wrong, and this says nothing about that. It cannot tell
whether a named observer really is independent -- it takes the names given. Its
error runs one way: it downgrades, never upgrades, so it can under-state the
evidence and never over-state it.

    python3 -I tools/self_observation.py            # self-check
    python3 -I tools/self_observation.py <file.json>  # audit records in a file
"""
import json
import re
import sys

MEASURED = 'MEASURED'
DERIVED = 'DERIVED'
BOUNDED_PROXY = 'BOUNDED_PROXY'
SELF_REPORTED = 'SELF_REPORTED'
UNAVAILABLE = 'UNAVAILABLE'

# Ordered weakest to strongest. A record can be lowered to any of these; it is
# never raised, which is why the error only ever under-states.
ORDER = (UNAVAILABLE, SELF_REPORTED, BOUNDED_PROXY, DERIVED, MEASURED)


class ProvenanceError(ValueError):
    """The record asks for more authority than its provenance can carry."""


class AmbiguousClass(ProvenanceError):
    """A class field names a class without stating one, so nothing was weighed."""


def classify(claim, asserted_by, observed_by=None, declared=MEASURED,
             evidence_id=None):
    """Return the record with the strongest class its provenance supports.

    `observed_by` is who actually saw the thing. `asserted_by` is the component
    writing the record. Where they are the same, or the observer is not named,
    no amount of declaring makes it MEASURED.
    """
    if declared not in ORDER:
        raise ProvenanceError('unknown evidence class %r' % (declared,))
    if not isinstance(asserted_by, str) or not asserted_by.strip():
        raise ProvenanceError('asserted_by required: a record with no author '
                              'cannot be weighed')

    if not isinstance(observed_by, str) or not observed_by.strip():
        actual, why = UNAVAILABLE, 'no observer is named, so nothing was observed'
    elif observed_by.strip().casefold() == asserted_by.strip().casefold():
        # Case-sensitive until 2026-12-18: observer MAAT against author `maat`
        # was weighed as two parties and printed MEASURED (MAAT, Research #561;
        # measured). Seat labels are written in both cases across this house.
        actual = SELF_REPORTED
        why = ('%s is both the observer and the author, so this is what the '
               'component says about itself' % asserted_by.strip())
    elif not isinstance(evidence_id, str) or not evidence_id.strip():
        actual = min((declared, BOUNDED_PROXY), key=ORDER.index)
        why = ('%s is a separate observer but named no evidence anyone else '
               'can go and read' % observed_by.strip())
    else:
        actual = declared
        why = 'observed by %s, evidence %s' % (observed_by.strip(),
                                               evidence_id.strip())

    if ORDER.index(actual) < ORDER.index(declared):
        why = 'declared %s, lowered to %s: %s' % (declared, actual, why)
    return {'claim': claim, 'asserted_by': asserted_by,
            'observed_by': observed_by, 'evidence_id': evidence_id,
            'declared': declared, 'evidence_class': actual,
            'authoritative': actual == MEASURED, 'why': why}


def permit(record, allowed):
    """Does this record's class permit the action, or must a human decide?

    This is the half that #425 was missing. It recorded the weaker proof type
    faithfully and then let it drive the same transition as the stronger one.
    A distinction that changes no decision is decoration. `allowed` is the set
    of classes the caller will act on; anything else is refused by class, not
    by reading the record's own words about itself.
    """
    if record.get('evidence_class') not in ORDER:
        raise ProvenanceError('record has no evidence class; run classify first')
    allowed = set(allowed)
    unknown = allowed - set(ORDER)
    if unknown:
        raise ProvenanceError('unknown evidence class(es) %s'
                              % ', '.join(sorted(unknown)))
    ok = record['evidence_class'] in allowed
    return ok, ('%s is permitted here' % record['evidence_class'] if ok else
                '%s is not enough for this action; it needs one of %s'
                % (record['evidence_class'],
                   ', '.join(sorted(allowed, key=ORDER.index))))


def strength(evidence_class):
    """Where a class sits in ORDER; -1 for anything not a known class."""
    try:
        return ORDER.index(evidence_class)
    except ValueError:
        return -1


# The fields a record may state its class in. `evidence` is kept apart: in the
# records of this house it holds a reference or a sentence, not a class.
CLASS_FIELDS = ('declared', 'evidence_class', 'class', 'declared_class',
                'EVIDENCE_CLASS')
MIXED_FIELDS = ('evidence',)
_NAMES = '|'.join(sorted(ORDER, key=len, reverse=True))
# `-` and `_` join a word: SESSION-DERIVED and UNMEASURED name other things.
_LEADING = re.compile(r'(%s)(?![\w-])' % _NAMES)
# In a mixed field a class must be followed by prose, not by a path: the
# reference MEASURED/run.log states nothing.
_LEADING_PROSE = re.compile(r'(%s)(?=$|[\s(,;:]|\.(?:\s|$))' % _NAMES)
_ANYWHERE = re.compile(r'(?<![\w-])(%s)(?![\w-])' % _NAMES)


def class_in(text, mixed=False):
    """The class a label states: alone, or first with a qualifier after it.

    `MEASURED (one run)` still claims MEASURED. In a mixed field a qualified
    class counts only in capitals, so `derived from run.log` stays a sentence.
    """
    text = text.strip()
    if text.upper() in ORDER:
        return text.upper()
    found = (_LEADING_PROSE.match(text) if mixed
             else _LEADING.match(text.upper()))
    return found.group(1) if found else None


def declared_class(row):
    """The strongest class the record claims for itself, in any field it used.

    Until 2026-12-27 this returned the first NON-EMPTY field, so a reference in
    `evidence` hid a MEASURED in `class`, and `MEASURED (one run)` was an
    unknown string; both passed with exit 0 (HERMUZ on #669, THOTH's re-run).
    The strongest is taken, not the first known: a weak class written earlier
    would otherwise hide a stronger one the same way.

    A string naming no class at all is returned as given, and strength()
    scores it -1. One that names a class without leading with it is left to
    ambiguous_class().
    """
    known, unknown = [], None
    for key in CLASS_FIELDS + MIXED_FIELDS:
        value = row.get(key)
        if not isinstance(value, str) or not value.strip():
            continue
        mixed = key in MIXED_FIELDS
        found = class_in(value, mixed)
        if found:
            known.append(found)
        elif not mixed:
            unknown = unknown or value.strip().upper()
    if row.get('authoritative'):
        known.append(MEASURED)
    return max(known, key=strength) if known else unknown


def ambiguous_class(row):
    """A class field like `NOT MEASURED`, as (field, text); None if there is none.

    Reading it either way would be a guess, so it is never read as a class.
    """
    for key in CLASS_FIELDS:
        value = row.get(key)
        if (isinstance(value, str) and not class_in(value)
                and _ANYWHERE.search(value.upper())):
            return key, value.strip()[:60]
    return None


def audit(row, asserted_by):
    """Weigh a record somebody else wrote, in whatever shape they wrote it.

    Reads the usual field names and reports what the provenance supports,
    beside what the record claims for itself. It does not rewrite the row.
    """
    if not isinstance(row, dict):
        raise ProvenanceError('a record must be a mapping')
    observed_by = row.get('observed_by') or row.get('observer') or row.get('source')
    verdict = classify(row.get('outcome', row.get('claim')), asserted_by,
                       observed_by, MEASURED, row.get('evidence_id'))
    claimed = bool(row.get('authoritative'))
    # Until 2026-12-18 `overclaimed` was `claimed and class != MEASURED`, so
    # the ONLY shape of a claim this counted was the boolean `authoritative`.
    # A record that declares its own evidence class in a field -- the shape
    # every record in this repository actually uses -- was read nowhere: it
    # was lowered, the lowering was PRINTED in its own row, and then the row
    # was marked ok, counted as zero overclaims, and the run exited 0. The
    # verdict was in the text and not in the exit code, which is the defect
    # this tool's siblings exist to find. Found by following up a MAAT row in
    # SEMER's findings table that was already stale for its original two
    # findings; this is a third one underneath it.
    declared = declared_class(row)
    lowered = (declared is not None
               and strength(declared) > strength(verdict['evidence_class']))
    overclaimed = (bool(lowered)
                   or (claimed and verdict['evidence_class'] != MEASURED))
    # Asked after the overclaim, not before: an unclear label must not hide a
    # clear claim beside it (Codex on #951).
    unclear = ambiguous_class(row)
    if unclear and not overclaimed:
        raise AmbiguousClass('%s names a class without stating it: %r' % unclear)
    return {'supported': verdict['evidence_class'],
            'declared': declared,
            'claims_authoritative': claimed,
            'overclaimed': overclaimed,
            'why': verdict['why']}


def _self_check() -> int:
    bad = []

    def check(label, got, want):
        ok = got == want
        print('  %s %-54s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append('%s: got %r, wanted %r' % (label, got, want))

    print('classify')
    check('an outside observer naming evidence',
          classify('x', 'runtime', 'bank-api', MEASURED, 'ref-99')['evidence_class'],
          MEASURED)
    check('the component observing ITSELF',
          classify('x', 'runtime', 'runtime', MEASURED, 'ref-99')['evidence_class'],
          SELF_REPORTED)
    check('no observer named at all',
          classify('x', 'runtime', None, MEASURED, 'ref-99')['evidence_class'],
          UNAVAILABLE)
    check('an outside observer naming no evidence',
          classify('x', 'runtime', 'bank-api', MEASURED, None)['evidence_class'],
          BOUNDED_PROXY)
    check('a weaker class declared is NOT raised',
          classify('x', 'runtime', 'bank-api', DERIVED, 'ref-99')['evidence_class'],
          DERIVED)
    check('self-observation is never marked authoritative',
          classify('x', 'runtime', 'runtime', MEASURED, 'ref')['authoritative'],
          False)

    print('\npermit -- the class decides, not the record\'s own words')
    strong = classify('x', 'runtime', 'bank-api', MEASURED, 'ref-99')
    weak = classify('x', 'runtime', 'runtime', MEASURED, 'ref-99')
    check('an outside finding may close the task', permit(strong, {MEASURED})[0], True)
    check('a self-report may not close the task', permit(weak, {MEASURED})[0], False)
    check('the two reach DIFFERENT decisions',
          permit(strong, {MEASURED})[0] != permit(weak, {MEASURED})[0], True)

    print('\naudit -- #425\'s own record, as the runtime writes it')
    row = {'effect_id': 'eff-1', 'request_sha256': 'deadbeef',
           'outcome': 'NOT_APPLIED_FINAL',
           'proof_type': 'PERSISTED_PRE_DISPATCH_MARKER',
           'evidence_id': 'runtime-pre-dispatch:pay', 'authoritative': True}
    got = audit(row, 'runtime')
    check('it claims to be authoritative', got['claims_authoritative'], True)
    check('its provenance supports', got['supported'], UNAVAILABLE)
    check('so it is an overclaim', got['overclaimed'], True)
    print('     %s' % got['why'])
    print('\n  A real adapter finding, for contrast:')
    real = dict(row, observed_by='payments-adapter', evidence_id='bank-ref-99')
    got2 = audit(real, 'runtime')
    check('provenance supports', got2['supported'], MEASURED)
    check('not an overclaim', got2['overclaimed'], False)

    print('\nSELF_CHECK=%s' % ('PASS' if not bad else 'FAIL'))
    print('SCOPE: provenance, not truth. It takes the names it is given and')
    print('  cannot tell whether a named observer is really independent. It')
    print('  only ever LOWERS a class, so it can under-state the evidence and')
    print('  never over-state it.')
    return 0 if not bad else 1


def main(argv) -> int:
    if len(argv) < 2:
        return _self_check()
    try:
        with open(argv[1], encoding='utf-8') as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        print('UNVERIFIED: %s could not be read as JSON (%s)'
              % (argv[1], type(exc).__name__))
        return 2
    rows = data if isinstance(data, list) else [data]

    asserted_by = argv[2] if len(argv) > 2 else None

    # A verdict needs something to have been weighed. An empty file and a file
    # of records this tool could not read are both populations that gave it
    # nothing, and PASS over nothing is the defect the older siblings in this
    # directory already answer with UNVERIFIED/2.
    if not rows:
        print('UNVERIFIED: %s held no record, so no provenance was weighed. '
              'This is not a clean result.' % argv[1])
        return 2

    # Until 2026-12-18 a missing author defaulted to 'unknown-component', which
    # equals no real observer, so a self-report by any named seat was weighed
    # against a placeholder and printed PASS with exit 0 (MAAT, Research #561
    # tool test, routed to CLAUDE; measured). classify() already refuses a blank
    # author -- "a record with no author cannot be weighed" -- and the CLI was
    # inventing one past that refusal. A verdict needs the author to have been
    # named, not supplied by this tool on the caller's behalf. The empty-population
    # refusal above keeps its place: it needs no author to be true, and its
    # validator arm calls this CLI without one.
    if asserted_by is None or not str(asserted_by).strip():
        print('UNVERIFIED: name the component that asserts these records, as the '
              'second argument. Without it there is nobody to weigh the observer '
              'against, and a self-report cannot be told from an independent one.')
        return 2

    over = 0
    weighed = 0
    refused = 0
    unclear = 0
    for i, row in enumerate(rows):
        try:
            got = audit(row, asserted_by)
        except ProvenanceError as exc:
            print('  [%d] UNVERIFIED: %s' % (i, exc))
            refused += 1
            unclear += isinstance(exc, AmbiguousClass)
            continue
        weighed += 1
        flag = 'OVERCLAIM' if got['overclaimed'] else 'ok       '
        over += int(got['overclaimed'])
        print('  [%d] %s supported=%-14s %s' % (i, flag, got['supported'], got['why']))

    if not weighed:
        print('\nSELF_OBSERVATION=UNVERIFIED (all %d record(s) were refused as '
              'unreadable, so no provenance was weighed. This is not a clean '
              'result.)' % refused)
        return 2

    # A label nobody could read may hold the overclaim, so the rows beside it
    # cannot turn the file into a PASS (Codex on #951).
    if unclear and not over:
        print('\nSELF_OBSERVATION=UNVERIFIED (%d of %d record(s) name a class '
              'without stating it; the %d weighed claim no more than their '
              'provenance carries. This is not a clean result.)'
              % (unclear, len(rows), weighed))
        return 2

    # The denominator is what was WEIGHED, not what was offered; a refusal is
    # reported beside it rather than folded into it.
    print('\nSELF_OBSERVATION=%s (%d of %d weighed record(s) claim more than '
          'their provenance carries%s)'
          % ('FAIL' if over else 'PASS', over, weighed,
             '; %d refused as unreadable' % refused if refused else ''))
    return 1 if over else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
