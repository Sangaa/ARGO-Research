#!/usr/bin/env python3
"""Run the claim-provenance family on ONE record and report where they disagree.

WHY THIS EXISTS. MAAT measured on 2026-12-18 (MAAT_TOOLTEST_B_CLAIM_PROVENANCE)
that three tools give three answers about one record, and named the cause:

    "the B family has no shared record shape. The two Markdown scanners cannot
     be fed the record that the two classifiers weigh, so nothing runs them
     together."

That is the whole defect. Each tool is correct on its own input and none of
them can see another's, so a record can pass one and fail another and nobody
finds out, because no run ever puts them side by side. SEMER's findings table
carries it as NEEDS_LINK, assigned to CLAUDE.

WHAT THIS DOES. It takes one record -- Markdown or JSON -- normalises it into
the fields the family actually reads, feeds each member that can be fed, and
reports the verdicts together with whether they are compatible.

WHAT IT DOES NOT DO, deliberately. It does not resolve a disagreement. Deciding
which tool is right is a change to what every existing record's class means,
and that is the owner's call, not this tool's. It reports; somebody else rules.

AGREEMENT IS NOT A MAJORITY. Two members agreeing while a third was never fed
is not agreement about the record; it is agreement about the part of the record
two tools can see. So a run where fewer than two members could be fed is
UNVERIFIED, not AGREE, and every member that could not be fed is named with the
reason.

EXIT: 0 compatible · 1 a real disagreement · 2 fewer than two members could be
fed, so there was no agreement to measure.

EVIDENCE CLASS: MEASURED for each member's verdict on the normalised record.
Whether the normalisation preserved the author's meaning is DERIVED, and the
mapping is printed so a reader can check it.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import sys

TOOLS = pathlib.Path(__file__).resolve().parent

# The field shapes the Markdown scanners in this family already use: a field
# name, an optional wrapper of backticks or asterisks, a separator, a value on
# the SAME line. A sentence mentioning the word is not a field.
def _field(name):
    return re.compile(
        r'(?:^|[\s`*_|(])(?:%s)[`*_]{0,2}[ \t]*[=:][`*_]{0,2}[ \t]*'
        r'(?P<value>[^\s`*|]+)' % name, re.IGNORECASE)


FIELDS = {
    'seat_id': _field('SEAT_ID|SEAT'),
    'session_id': _field('SESSION_ID|SESSION[ _]NAME'),
    'observed_by': _field('observed_by|observer|source'),
    'declared': _field('declared|evidence_class|EVIDENCE CLASS'),
    'evidence_id': _field('evidence_id|evidence_ref'),
}


class MemberMissing(Exception):
    """A family member could not be loaded, so it cannot be fed."""


def load(name):
    """Load one family member, or say which one is missing.

    This used to let the import error escape, and the process died with a
    traceback and exit 1 -- indistinguishable from a real disagreement.
    A CRASH IS NOT A REFUSAL, and it was this file's own must-fail arm that
    found it: the arm put a mutant in a temporary directory where no family
    member exists, the mutant crashed with exit 1, and the arm read that as
    the guard being load-bearing. Same shape as the card this seat wrote on
    2026-12-18, three days earlier.
    """
    path = TOOLS / ('%s.py' % name)
    if not path.is_file():
        raise MemberMissing('%s is not beside this tool (looked in %s)'
                            % (path.name, TOOLS))
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except Exception as exc:
        raise MemberMissing('%s would not import: %s: %s'
                            % (path.name, type(exc).__name__, exc))
    return mod


def normalise(path: pathlib.Path):
    """One record, either shape, reduced to the fields the family reads."""
    text = path.read_text(encoding='utf-8', errors='replace')
    if path.suffix.lower() == '.json':
        try:
            data = json.loads(text)
        except ValueError as exc:
            return None, 'not readable as JSON (%s)' % type(exc).__name__
        row = data[0] if isinstance(data, list) and data else data
        if not isinstance(row, dict):
            return None, 'the JSON record is not a mapping'
        out = {k: row.get(k) for k in
               ('claim', 'outcome', 'observed_by', 'observer', 'source',
                'declared', 'evidence_class', 'evidence_id', 'session_id',
                'seat_id', 'asserted_by', 'authoritative')}
        out['_text'] = text
        return out, None
    out = {'_text': text}
    for key, pat in FIELDS.items():
        m = pat.search(text)
        out[key] = m.group('value').strip('`*_",.;:') if m else None
    m = re.search(r'^\s*(?:claim|outcome)\s*[=:]\s*(?P<v>.+)$', text,
                  re.IGNORECASE | re.MULTILINE)
    out['claim'] = m.group('v').strip() if m else None
    return out, None


def _first(row, *keys):
    for k in keys:
        v = row.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
        if v is True:
            return v
    return None


def run_family(row, path: pathlib.Path, asserted_by):
    """Each member's verdict, or why it could not be fed."""
    verdicts, unfed = {}, {}

    observer = _first(row, 'observed_by', 'observer', 'source')
    declared = _first(row, 'declared', 'evidence_class') or 'MEASURED'
    author = asserted_by or _first(row, 'asserted_by', 'seat_id')

    if not author:
        unfed['self_observation'] = ('no author: name it as the second '
                                     'argument, or give SEAT_ID/asserted_by')
        unfed['independence'] = unfed['self_observation']
    elif not observer:
        unfed['self_observation'] = 'no observer field in the record'
        unfed['independence'] = unfed['self_observation']
    else:
        so = ind = None
        for attr, nm in (('so', 'self_observation'), ('ind', 'independence')):
            try:
                mod = load(nm)
            except MemberMissing as exc:
                unfed[nm] = str(exc)
                continue
            if attr == 'so':
                so = mod
            else:
                ind = mod
        try:
            if so is None:
                raise MemberMissing(unfed.get('self_observation', 'not loaded'))
            got = so.classify(row.get('claim') or row.get('outcome') or '?',
                              author, observer, declared,
                              _first(row, 'evidence_id'))
            verdicts['self_observation'] = got['evidence_class']
        except MemberMissing:
            pass
        except Exception as exc:
            unfed['self_observation'] = 'refused: %s' % exc
        try:
            if ind is None:
                raise MemberMissing(unfed.get('independence', 'not loaded'))
            w = ind.weigh(row.get('claim') or row.get('outcome') or '?',
                          author, observer, _first(row, 'evidence_id'),
                          declared)
            verdicts['independence'] = w['evidence_class']
        except MemberMissing:
            pass
        except Exception as exc:
            unfed['independence'] = 'refused: %s' % exc

    # The Markdown scanners read a FILE, so they can only be fed one.
    if path.suffix.lower() == '.json':
        unfed['review_provenance_declared'] = ('reads Markdown; this record is '
                                               'JSON, which is the gap itself')
    else:
        try:
            rpd = load('review_provenance_declared')
        except MemberMissing as exc:
            unfed['review_provenance_declared'] = str(exc)
            rpd = None
        try:
            if rpd is None:
                raise MemberMissing('not loaded')
            label, values = rpd.classify(row['_text'], path.name)
            verdicts['review_provenance_declared'] = label
        except MemberMissing:
            pass
        except Exception as exc:
            unfed['review_provenance_declared'] = 'refused: %s' % exc
    return verdicts, unfed


# Which pairs cannot both be true of one record. Each entry is measured, not
# assumed: the left verdict says the provenance carries no real session or no
# independence, and the right says the record's class is the strongest there is.
INCOMPATIBLE = (
    ('review_provenance_declared', ('DECLARED_PLACEHOLDER', 'NO_PROVENANCE',
                                    'CONTEXT_ONLY'),
     'self_observation', ('MEASURED',),
     'one says the record declares no usable session, the other grants it the '
     'strongest class there is'),
    ('self_observation', ('MEASURED',), 'independence', ('UNAVAILABLE',),
     'one grants MEASURED while the other cannot weigh the observer at all'),
)


def disagreements(verdicts):
    out = []
    for a, av, b, bv, why in INCOMPATIBLE:
        if verdicts.get(a) in av and verdicts.get(b) in bv:
            out.append('%s=%s vs %s=%s -- %s'
                       % (a, verdicts[a], b, verdicts[b], why))
    return out


def main(argv) -> int:
    if len(argv) < 2:
        print('UNVERIFIED: usage: %s <record.md|record.json> [asserted_by]'
              % pathlib.Path(argv[0]).name)
        print('  No record was given, so no family was run and nothing was')
        print('  measured. This is not a pass.')
        return 2
    path = pathlib.Path(argv[1])
    if not path.is_file():
        print('UNVERIFIED: no such record: %s' % path)
        return 2
    row, why = normalise(path)
    if row is None:
        print('UNVERIFIED: %s: %s' % (path, why))
        print('  Nothing was measured, so this is not a pass.')
        return 2

    verdicts, unfed = run_family(row, path,
                                 argv[2] if len(argv) > 2 else None)

    print('record: %s' % path)
    print('normalised: observer=%r declared=%r seat=%r session=%r'
          % (_first(row, 'observed_by', 'observer', 'source'),
             _first(row, 'declared', 'evidence_class'),
             _first(row, 'seat_id'), _first(row, 'session_id')))
    print()
    for name in sorted(verdicts):
        print('  %-28s %s' % (name, verdicts[name]))
    for name in sorted(unfed):
        print('  %-28s COULD NOT BE FED: %s' % (name, unfed[name]))
    print()

    if len(verdicts) < 2:
        print('FAMILY=UNVERIFIED (%d of %d members could be fed, so there was '
              'no agreement to measure)' % (len(verdicts),
                                            len(verdicts) + len(unfed)))
        print('  Agreement among fewer than two members is not agreement about')
        print('  the record. This is not a pass.')
        return 2

    bad = disagreements(verdicts)
    if bad:
        print('FAMILY=DISAGREE (%d incompatible pair(s) over %d fed member(s))'
              % (len(bad), len(verdicts)))
        for b in bad:
            print('  * %s' % b)
        print('  Which one is right is not this tool\'s call: it changes what')
        print('  every existing record\'s class means. Route it to the owner.')
        return 1
    print('FAMILY=COMPATIBLE (%d fed member(s), no incompatible pair)'
          % len(verdicts))
    print('  SCOPE: compatible over the pairs this tool knows, on the fields')
    print('  the normalisation carried. Members that could not be fed are')
    print('  listed above and are not evidence of agreement.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
