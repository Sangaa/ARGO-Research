#!/usr/bin/env python3
"""A seat label is not a session. A record that names only its seat says nothing
about which context produced it.

WHY THIS EXISTS. `AGENTS.md` §1 of this repository requires, of any worker
record: "Record actual session name and platform session ID, or UNKNOWN; a role
label or generated naming code is not platform identity." On 2026-12-17 an
external automated reviewer (`chatgpt-codex-connector`) filed that finding
against `#461`, a CLAUDE review record that identified its executor only as the
"CLAUDE" seat. The finding was verified at source and is correct.

The seat then wrote, in its correction, that "this seat's other recent review
records in this repository carry the same omission, so it is a standing gap and
not only this one." That sentence was published without a count. Counted here,
it is both understated and misattributed: at `main`
`3e1d7f8623ab642524d00d3cb864ec6033d66387`, **136 of 137** CLAUDE review
records declare no session identity at all, while **9 of 9** HORUS review
records in the same population do. So it is not a house-wide habit. It is this
seat's, and another seat was already doing it.

WHAT IT CHECKS, and the honest shape of each answer:

  * `DECLARED_VALUE`     - a `SESSION_ID`/`SESSION_NAME` field carrying a
                           value that is not `UNKNOWN`. It is a PROXY and the
                           weakest-sounding name is the honest one: §1 states
                           that "a role label or generated naming code is not
                           platform identity", and this tool CANNOT tell a real
                           platform session ID from a generated naming code.
                           The first real file it met in this class carries
                           `SESSION_NAME: ARGOWORK9276B0BB88ADB108191RESEARCHHORUS`,
                           which is exactly the generated code §1 excludes. A
                           `DECLARED_VALUE` still needs a human to read it.
  * `DECLARED_UNKNOWN`   - a `SESSION_ID` field whose value is `UNKNOWN`.
                           Compliant with §1 by its own words, which permit
                           `UNKNOWN` explicitly. It is a PROXY and nothing more:
                           it establishes that the author faced the question,
                           NOT that the context was separate or independent.
  * `CONTEXT_ONLY`       - no session field, but a context class is declared
                           (`SEPARATE_CONTEXT`, `INTERNAL`, `CONTEXT_CLASS`).
                           Partial: §1 asks for both, and a context class
                           without a session identity is the half that cannot
                           be checked by anyone.
  * `NO_PROVENANCE`      - neither. This is the DEFECT class.
  * `INDEX_NOT_A_RECORD` - `README.md` / `INDEX.md`, counted and reported
                           rather than silently skipped, because a sweep whose
                           population was quietly narrowed is the defect this
                           family of tools exists to find.

TWO DEFECTS THIS TOOL HAD ON ITS FIRST RUN AGAINST THE REAL POPULATION, kept
here rather than tidied away. Pointed at all 12 review directories it reported
one `DECLARED_VALUE`, and the value it printed was `\\` -- a single backslash. The
record writes `SESSION_NAME: \\`ARGOWORK...\\``, an escaped backtick, and the
value group stopped at the backtick having consumed the escape. So (1) a value
must now contain at least one alphanumeric character, and leading escape and
quoting characters are stripped before it is read; arm `A12` pins this. And (2)
the same line showed the stronger class was misnamed: what it had found was a
generated naming code, which §1 says is not platform identity, so the label
became `DECLARED_VALUE` and says what it cannot distinguish. One line of one
record moved both the parser and the vocabulary; neither was visible from the
synthetic fixtures.

THE FALSE POSITIVE THIS TOOL WAS BUILT AROUND. A record that merely MENTIONS
the requirement -- "AGENTS.md §1 requires an actual session name and platform
SESSION_ID" -- is not a record that declares one. A bare token search passes
such a file, and the first file this tool would ever be pointed at (the
correction that prompted it) contains exactly that sentence alongside a real
declaration. So the field is matched in FIELD shape only: the name, an optional
markdown emphasis wrapper, a `=` or `:`, and a non-empty value on the same
line. A mention in prose does not count, and arm `A5` of the validator fires if
that stops being true.

WHAT IT DOES NOT ESTABLISH, stated so a clean line is not read as more than it
is. It cannot verify that a declared session ID is real, that it belongs to the
run that produced the record, or that the context was in fact separate. It
reads what the record DECLARES. Independence is a different question, answered
by `tools/independence.py`, and a `DECLARED_VALUE` here is not an answer to it.

THE STANDING RULE IT OBEYS. A verdict needs something to have been read.
No root, a named root that contributed no file, a file that will not decode,
or a population of nothing but indexes is `UNVERIFIED` with exit 2 -- never a
pass.

    python3 -I tools/review_provenance_declared.py <path> [<path> ...]

Exit 0 clean, 1 at least one NO_PROVENANCE, 2 UNVERIFIED.
"""
import os
import pathlib
import re
import sys

DECLARED_VALUE = 'DECLARED_VALUE'
DECLARED_PLACEHOLDER = 'DECLARED_PLACEHOLDER'
DECLARED_UNKNOWN = 'DECLARED_UNKNOWN'
CONTEXT_ONLY = 'CONTEXT_ONLY'
NO_PROVENANCE = 'NO_PROVENANCE'
INDEX_NOT_A_RECORD = 'INDEX_NOT_A_RECORD'

# DECLARED_PLACEHOLDER ranks BELOW an honest DECLARED_UNKNOWN on purpose.
# `SESSION_ID=UNKNOWN` says plainly that no identifier is available, and
# section 1 permits it. A seat label, an unfilled template or `TBD` says
# nothing while LOOKING like an identifier, which is the weaker position of
# the two.
ORDER = (NO_PROVENANCE, CONTEXT_ONLY, DECLARED_PLACEHOLDER, DECLARED_UNKNOWN,
         DECLARED_VALUE, INDEX_NOT_A_RECORD)

INDEX_NAMES = ('readme.md', 'index.md')

# FIELD shape, not a mention. Name, optional markdown emphasis or backticks,
# a separator, then a non-empty value on the SAME line. `**SESSION_ID:**
# UNKNOWN` and `` `SESSION_ID=UNKNOWN` `` both match; a sentence containing the
# word SESSION_ID does not.
SESSION_FIELD = re.compile(
    r'(?:^|[\s`*_|(])(?:SESSION_ID|SESSION[ _]NAME)'
    r'[`*_]{0,2}[ \t]*[=:][`*_]{0,2}[ \t]*'
    r'(?P<value>[^\s`*|]+)',
    re.IGNORECASE,
)

CONTEXT_MARKER = re.compile(
    r'(?:^|[\s`*_|(])(?:SEPARATE_CONTEXT|CONTEXT[ _]CLASS)',
    re.IGNORECASE,
)

UNKNOWN_VALUES = ('unknown', 'n/a', 'none', 'unavailable', 'not_established',
                  'unestablished')

# MAAT's tool test of 2026-12-18 (MAAT_TOOLTEST_B_CLAIM_PROVENANCE): three
# values that carry no identity came out DECLARED_VALUE, indistinguishable from
# a real session id -- `SESSION_ID=MAAT` (the record's own seat label),
# `SESSION_ID=<id or UNKNOWN>` (template text never filled in) and
# `SESSION_ID: TBD`. Reproduced here before the fix was written: all three gave
# `DECLARED_VALUE`, 0 `DECLARED_UNKNOWN`. MAAT also measured the real
# population: 0 of 32 DECLARED_VALUE records on main hit this, so it was latent,
# not active. The remedy is MAAT's own suggestion, taken as given.
PLACEHOLDER_VALUES = ('tbd', 'tba', 'todo', 'xxx', 'fixme', 'placeholder',
                      'pending', '???')

# The record's own seat label. Same FIELD shape as SESSION_FIELD: a mention of
# the word in a sentence is not a field.
SEAT_FIELD = re.compile(
    r'(?:^|[\s`*_|(])SEAT_ID'
    r'[`*_]{0,2}[ \t]*[=:][`*_]{0,2}[ \t]*'
    r'(?P<value>[^\s`*|]+)',
    re.IGNORECASE,
)


def _is_placeholder(value, seats):
    """True when a value looks declared and carries no identity.

    Three shapes, each one MAAT measured:
      * equal to the record's own SEAT_ID -- a seat is not a session, and this
        house runs every seat under one account, so the label identifies no run;
      * opening with `<` -- template text. SESSION_FIELD stops at whitespace, so
        `<id or UNKNOWN>` arrives truncated to `<id`; the opening bracket is
        what survives either way;
      * a known placeholder word.
    """
    v = value.strip().strip('\\`*_"\'').strip('.,;:')
    if v.lower() in PLACEHOLDER_VALUES:
        return True
    if v.startswith('<'):
        return True
    return v.casefold() in seats


def classify(text, name):
    """Return (label, declared_values). `name` is the file's basename."""
    if name.lower() in INDEX_NAMES:
        return INDEX_NOT_A_RECORD, []

    seats = {m.group('value').strip().strip('\\`*_"\'').strip('.,;:').casefold()
             for m in SEAT_FIELD.finditer(text)}
    seats = {sv for sv in seats if sv and any(ch.isalnum() for ch in sv)}

    values = []
    for match in SESSION_FIELD.finditer(text):
        value = match.group('value').strip().strip('\\`*_"\'').strip('.,;:')
        # A lone backslash, bullet or separator is not an identifier. The real
        # population supplied `\\` before this line existed.
        if value and any(ch.isalnum() for ch in value):
            values.append(value)

    if values:
        named = [v for v in values if v.lower() not in UNKNOWN_VALUES]
        concrete = [v for v in named if not _is_placeholder(v, seats)]
        if concrete:
            # One real identifier is enough; a placeholder beside it does not
            # pull the record down.
            return DECLARED_VALUE, values
        if len(named) < len(values):
            # An honest UNKNOWN is present and is the better of the two.
            return DECLARED_UNKNOWN, values
        return DECLARED_PLACEHOLDER, values

    if CONTEXT_MARKER.search(text):
        return CONTEXT_ONLY, []

    return NO_PROVENANCE, []


def collect(roots):
    """Resolve roots to .md files. Returns (files, unverified_reasons)."""
    files, bad = [], []
    for root in roots:
        p = pathlib.Path(root)
        if not p.exists():
            bad.append('named root does not exist: %s' % root)
            continue
        if p.is_file():
            if p.suffix.lower() == '.md':
                files.append(p)
            else:
                bad.append('named root is not a .md file: %s' % root)
            continue
        found = sorted(q for q in p.rglob('*.md'))
        if not found:
            bad.append('named root contributed no .md file: %s' % root)
        files.extend(found)
    seen, uniq = set(), []
    for f in files:
        real = os.path.realpath(f)
        if real not in seen:
            seen.add(real)
            uniq.append(f)
    return uniq, bad


def main(argv):
    roots = argv[1:]
    if not roots:
        print('UNVERIFIED: no root given, so nothing was read.')
        print('usage: review_provenance_declared.py <path> [<path> ...]')
        return 2

    files, unverified = collect(roots)
    rows, unreadable = [], []
    for f in files:
        try:
            text = f.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError) as exc:
            unreadable.append('%s: unreadable (%s)' % (f, exc.__class__.__name__))
            continue
        label, values = classify(text, f.name)
        rows.append((f, label, values))

    if not files:
        unverified.append('zero .md files scanned')

    for f, label, values in sorted(rows, key=lambda r: str(r[0])):
        extra = ''
        if values:
            extra = ' declared=%s' % ','.join(v[:24] for v in values[:3])
        print('%-20s %s%s' % (label, f, extra))

    counts = {}
    for _, label, _ in rows:
        counts[label] = counts.get(label, 0) + 1

    records = sum(counts.get(k, 0) for k in ORDER if k != INDEX_NOT_A_RECORD)
    print()
    print('SCANNED %d file(s) over %d root(s); %d of them record(s)'
          % (len(rows), len(roots), records))
    for label in ORDER:
        print('  %-20s %d' % (label, counts.get(label, 0)))

    if rows and records == 0:
        unverified.append(
            'every file scanned is an index, so no record was read')

    if unverified or unreadable:
        print()
        print('RESULT=UNVERIFIED')
        for reason in unverified + unreadable:
            print('  %s' % reason)
        print('A population that was not fully read cannot be reported clean,')
        print('and a file that will not decode hides whatever it declared.')
        return 2

    bad = counts.get(NO_PROVENANCE, 0)
    print()
    print('RESULT=%s' % ('DEFECT' if bad else 'CLEAN'))
    if bad:
        print('  %d record(s) declare neither a session identity nor a context'
              % bad)
        print('  class, so a reader cannot establish which context produced')
        print('  them. AGENTS.md section 1 requires an actual session name and')
        print('  platform session ID, or UNKNOWN; a seat label is not either.')
    print('PROXY: DECLARED_UNKNOWN is compliant with section 1, which permits')
    print('  UNKNOWN by name. It establishes that the author faced the')
    print('  question, NOT that the context was separate or independent.')
    print('PROXY: DECLARED_VALUE is read from the record. This tool cannot')
    print('  verify that the identifier is real, that it belongs to the run')
    print('  that produced the record, or that the context was separate -- and')
    print('  it cannot tell a platform session ID from the generated naming')
    print('  code that section 1 says is NOT platform identity. Read the field.')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
