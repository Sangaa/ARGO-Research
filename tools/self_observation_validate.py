#!/usr/bin/env python3
"""Prove `self_observation.py` still discriminates, on fixtures written here.

A green tool is a claim about the tool as much as about the thing it checked,
so every guard in it is exercised here by a case that would go red if the guard
were removed. The cases are written in this file; nothing in the repository is
read as a subject.

    python3 -I tools/self_observation_validate.py
"""
import io
import json
import pathlib
import subprocess
import sys
import tempfile


class _CountingOut(io.TextIOBase):
    """Tee stdout and count the result rows that actually printed.

    The total used to be typed as an arithmetic expression ending in a bare
    constant. A constant typed against today's table is not a control: it
    passes identically whether it was derived or guessed, and goes silently
    wrong the moment a case is added -- which is how it went wrong here, on
    the same day the house wrote that rule down. This counts instead.
    """

    def __init__(self, inner):
        self.inner = inner
        self.rows = 0
        self._buf = ''

    def write(self, text):
        self._buf += text
        while '\n' in self._buf:
            line, self._buf = self._buf.split('\n', 1)
            if line[:6] in ('  ok  ', '  FAIL'):
                self.rows += 1
        return self.inner.write(text)

    def flush(self):
        return self.inner.flush()

TOOL = pathlib.Path(__file__).resolve().parent / 'self_observation.py'
sys.path.insert(0, str(TOOL.parent))

import self_observation as S  # noqa: E402

# (label, kwargs for classify, expected class). Each row exercises one branch,
# and the branches are the whole mechanism: who observed, whether anyone did,
# whether they named evidence, and whether a weaker declaration is respected.
CASES = [
    ('outside observer + evidence -> MEASURED',
     dict(asserted_by='runtime', observed_by='bank', declared=S.MEASURED,
          evidence_id='ref-9'), S.MEASURED),
    ('observer IS the author -> SELF_REPORTED',
     dict(asserted_by='runtime', observed_by='runtime', declared=S.MEASURED,
          evidence_id='ref-9'), S.SELF_REPORTED),
    ('observer is the author with surrounding space -> SELF_REPORTED',
     dict(asserted_by='runtime', observed_by='  runtime ', declared=S.MEASURED,
          evidence_id='ref-9'), S.SELF_REPORTED),
    ('no observer named -> UNAVAILABLE',
     dict(asserted_by='runtime', observed_by=None, declared=S.MEASURED,
          evidence_id='ref-9'), S.UNAVAILABLE),
    ('observer named as an empty string -> UNAVAILABLE',
     dict(asserted_by='runtime', observed_by='   ', declared=S.MEASURED,
          evidence_id='ref-9'), S.UNAVAILABLE),
    ('observer named as a non-string -> UNAVAILABLE',
     dict(asserted_by='runtime', observed_by=7, declared=S.MEASURED,
          evidence_id='ref-9'), S.UNAVAILABLE),
    ('outside observer, no evidence named -> BOUNDED_PROXY',
     dict(asserted_by='runtime', observed_by='bank', declared=S.MEASURED,
          evidence_id=None), S.BOUNDED_PROXY),
    ('a weaker declaration is kept, not raised',
     dict(asserted_by='runtime', observed_by='bank', declared=S.DERIVED,
          evidence_id='ref-9'), S.DERIVED),
    ('a weak declaration with no evidence is not raised either',
     dict(asserted_by='runtime', observed_by='bank', declared=S.SELF_REPORTED,
          evidence_id=None), S.SELF_REPORTED),
]

REFUSALS = [
    ('an unknown class is refused',
     dict(asserted_by='runtime', observed_by='bank', declared='TOTALLY_SURE',
          evidence_id='x')),
    ('a record with no author is refused',
     dict(asserted_by='', observed_by='bank', declared=S.MEASURED,
          evidence_id='x')),
    ('a non-string author is refused',
     dict(asserted_by=None, observed_by='bank', declared=S.MEASURED,
          evidence_id='x')),
]


def main() -> int:
    bad = []
    counted = _CountingOut(sys.stdout)
    sys.stdout = counted

    print('classify -- one row per branch')
    for label, kw, want in CASES:
        got = S.classify('c', **kw)['evidence_class']
        ok = got == want
        print('  %s %-56s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append(label)

    # The `authoritative` flag is the field a reader acts on, and the rows
    # above check only the class. Found by mutation-testing this validator: a
    # tool that stamped EVERY record authoritative still scored 25/25 here,
    # because nothing read the flag. That is the same blind spot this family of
    # tools exists to find, in the validator itself.
    print('\nclassify -- the authoritative flag, which a reader actually acts on')
    for label, kw, want_auth in [
            ('an outside finding with evidence is authoritative',
             dict(asserted_by='runtime', observed_by='bank', declared=S.MEASURED,
                  evidence_id='ref-9'), True),
            ('a self-report is NOT authoritative',
             dict(asserted_by='runtime', observed_by='runtime',
                  declared=S.MEASURED, evidence_id='ref-9'), False),
            ('an unobserved record is NOT authoritative',
             dict(asserted_by='runtime', observed_by=None, declared=S.MEASURED,
                  evidence_id='ref-9'), False),
            ('an outside finding with no evidence is NOT authoritative',
             dict(asserted_by='runtime', observed_by='bank', declared=S.MEASURED,
                  evidence_id=None), False)]:
        got = S.classify('c', **kw)['authoritative']
        ok = got is want_auth
        print('  %s %-56s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append(label)

    print('\nclassify -- what it must refuse rather than guess')
    for label, kw in REFUSALS:
        try:
            S.classify('c', **kw)
            got, ok = 'returned a record', False
        except S.ProvenanceError as exc:
            got, ok = 'refused: %s' % str(exc)[:40], True
        print('  %s %-56s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append(label)

    # The half #425 was missing: a distinction that changes no decision is
    # decoration. These two must reach DIFFERENT decisions, not merely carry
    # different labels.
    print('\npermit -- the class must change the decision, not just the label')
    strong = S.classify('c', 'runtime', 'bank', S.MEASURED, 'ref-9')
    weak = S.classify('c', 'runtime', 'runtime', S.MEASURED, 'ref-9')
    pairs = [('an outside finding may close it', strong, {S.MEASURED}, True),
             ('a self-report may not close it', weak, {S.MEASURED}, False),
             ('a self-report may still be logged', weak,
              {S.MEASURED, S.SELF_REPORTED}, True)]
    for label, rec, allowed, want in pairs:
        got = S.permit(rec, allowed)[0]
        ok = got == want
        print('  %s %-56s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append(label)
    if S.permit(strong, {S.MEASURED})[0] == S.permit(weak, {S.MEASURED})[0]:
        print('  FAIL the two classes reach the SAME decision -- decoration')
        bad.append('classes do not separate decisions')
    else:
        print('  ok   the two classes reach different decisions')

    try:
        S.permit({'evidence_class': 'NONSENSE'}, {S.MEASURED})
        print('  FAIL an unknown class on a record is accepted')
        bad.append('unknown class accepted by permit')
    except S.ProvenanceError:
        print('  ok   an unknown class on a record is refused')
    try:
        S.permit(strong, {'NOT_A_CLASS'})
        print('  FAIL an unknown class in the allow-set is accepted')
        bad.append('unknown allow-set accepted')
    except S.ProvenanceError:
        print('  ok   an unknown class in the allow-set is refused')

    # The record that prompted the tool, in the shape its author writes it.
    print('\naudit -- the record measured on #425 at b905cdaa, and its contrast')
    real_425 = {'effect_id': 'eff-1', 'request_sha256': 'deadbeef',
                'outcome': 'NOT_APPLIED_FINAL',
                'proof_type': 'PERSISTED_PRE_DISPATCH_MARKER',
                'evidence_id': 'runtime-pre-dispatch:pay', 'authoritative': True}
    rows = [('the runtime writing about itself', real_425, 'runtime', True),
            ('the same row with a real observer named',
             dict(real_425, observed_by='payments-adapter',
                  evidence_id='bank-ref-99'), 'runtime', False),
            ('an observer that happens to BE the runtime',
             dict(real_425, observed_by='runtime'), 'runtime', True)]
    for label, row, who, want_over in rows:
        got = S.audit(row, who)['overclaimed']
        ok = got == want_over
        print('  %s %-56s overclaimed=%s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append(label)
    try:
        S.audit('not a mapping', 'runtime')
        print('  FAIL a non-mapping record is accepted')
        bad.append('non-mapping accepted')
    except S.ProvenanceError:
        print('  ok   a non-mapping record is refused')

    # The command line must refuse unreadable input rather than pass it.
    print('\nthe command line must refuse what it cannot read')
    d = pathlib.Path(tempfile.mkdtemp())
    (d / 'bad.json').write_text('{not json', encoding='utf-8')
    cli = [(['%s' % (d / 'nope.json')], 'a path that does not exist'),
           (['%s' % (d / 'bad.json')], 'a file that is not JSON')]
    for args, label in cli:
        r = subprocess.run([sys.executable, '-I', str(TOOL), *args],
                           capture_output=True, text=True, timeout=120)
        ok = r.returncode == 2 and 'UNVERIFIED' in r.stdout
        print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL', label, r.returncode))
        if not ok:
            bad.append(label)

    # A verdict needs something to have been weighed. Before 2026-12-16 each
    # case below answered PASS / 0 -- a clean result over a population that
    # gave the tool nothing. The two older siblings in this directory already
    # answer an empty root UNVERIFIED / 2; this brings the newest into line.
    print('\na population that gave it nothing is not a clean result')
    (d / 'empty.json').write_text('[]', encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(TOOL), str(d / 'empty.json')],
                       capture_output=True, text=True, timeout=120)
    # Exit 2 alone is subsumed by the no-record-weighed guard below, so the
    # message is asserted too: an empty file must not be described as rows
    # that were refused as unreadable. Measured, after an arm of mine found
    # the exit code identical with the early return taken out.
    ok = (r.returncode == 2 and 'UNVERIFIED' in r.stdout
          and 'held no record' in r.stdout
          and 'refused as unreadable' not in r.stdout)
    print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL',
                                  'an empty record list is refused, and said to be empty',
                                  r.returncode))
    if not ok:
        bad.append('empty record list passed or mis-described')

    (d / 'unreadable.json').write_text('[1, 2, 3]', encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(TOOL),
                        str(d / 'unreadable.json'), 'runtime'],
                       capture_output=True, text=True, timeout=120)
    ok = (r.returncode == 2
          and 'SELF_OBSERVATION=UNVERIFIED' in r.stdout
          and r.stdout.count('UNVERIFIED: a record must be a mapping') == 3)
    print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL',
                                  'every row refused is refused overall too',
                                  r.returncode))
    if not ok:
        bad.append('wholly unreadable file passed')

    # Two arms for MAAT's finding of 2026-12-18 (Research #561 tool test, routed
    # to CLAUDE). The CLI used to invent the author 'unknown-component' when none
    # was given, so a seat's report about itself was weighed against a placeholder
    # and printed PASS with exit 0; and the observer/author comparison was
    # case-sensitive, so observer MAAT against author `maat` was weighed as two
    # separate parties. Both arms go red if either repair is reverted.
    (d / 'selfreport.json').write_text(
        '[{"observed_by":"MAAT","outcome":"the runtime recovered",'
        '"authoritative":true,"evidence_id":"E1"}]', encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(TOOL), str(d / 'selfreport.json')],
                       capture_output=True, text=True, timeout=120)
    ok = (r.returncode == 2 and 'UNVERIFIED' in r.stdout
          and 'unknown-component' not in r.stdout
          and 'SELF_OBSERVATION=PASS' not in r.stdout)
    print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL',
                                  'a file with no author named is refused, not given one',
                                  r.returncode))
    if not ok:
        bad.append('missing author answered with an invented one')

    r = subprocess.run([sys.executable, '-I', str(TOOL), str(d / 'selfreport.json'),
                        'maat'], capture_output=True, text=True, timeout=120)
    ok = r.returncode == 1 and 'SELF_REPORTED' in r.stdout
    print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL',
                                  'observer MAAT and author maat are one party, not two',
                                  r.returncode))
    if not ok:
        bad.append('case difference hid a self-report')

    # A partial refusal must still reach a verdict, over the honest
    # denominator, and must say how much it could not read. Refusing here too
    # would be the opposite error: a real overclaim going unreported.
    (d / 'mixed.json').write_text(
        '[{"outcome":"X","evidence_id":"runtime-pre-dispatch:pay",'
        '"authoritative":true}, 7]', encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(TOOL), str(d / 'mixed.json'),
                        'runtime'], capture_output=True, text=True, timeout=120)
    ok = (r.returncode == 1
          and 'of 1 weighed record(s)' in r.stdout
          and '1 refused as unreadable' in r.stdout)
    print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL',
                                  'a partial refusal still reports, over what it weighed',
                                  r.returncode))
    if not ok:
        bad.append('partial refusal mis-reported')

    # And a file of real rows must come back FAIL with an exact exit code.
    (d / 'rows.json').write_text(
        '[{"outcome":"X","evidence_id":"runtime-pre-dispatch:pay",'
        '"authoritative":true}]', encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(TOOL), str(d / 'rows.json'),
                        'runtime'], capture_output=True, text=True, timeout=120)
    ok = r.returncode == 1 and 'SELF_OBSERVATION=FAIL' in r.stdout
    print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL',
                                  'an overclaiming row exits 1 and says FAIL',
                                  r.returncode))
    if not ok:
        bad.append('overclaiming row not reported')

    # D1-D6: the record's OWN declared class, not only `authoritative`. Until
    # 2026-12-18 a record declaring MEASURED that the tool lowered to
    # SELF_REPORTED was printed as lowered in its own row and then counted as
    # zero overclaims, PASS, exit 0 -- the verdict in the text and not in the
    # exit code. Each honest arm matters as much as each firing one: a check
    # that flags every declaration discriminates no better than one that flags
    # none.
    for label, row, want in (
            ('D1 declares MEASURED, only SELF_REPORTED supported',
             '{"claim":"x","observed_by":"MAAT","declared":"MEASURED"}', 1),
            ('D2 declares DERIVED, only SELF_REPORTED supported',
             '{"claim":"x","observed_by":"MAAT","declared":"DERIVED"}', 1),
            ('D3 honest: declares SELF_REPORTED, is SELF_REPORTED',
             '{"claim":"x","observed_by":"MAAT","declared":"SELF_REPORTED"}', 0),
            ('D4 an independent observer declaring MEASURED',
             '{"claim":"x","observed_by":"bank-api","declared":"MEASURED",'
             '"evidence_id":"ref-1"}', 0),
            ('D5 declares nothing at all is not a claim',
             '{"claim":"x","observed_by":"MAAT"}', 0),
            ('D6 an unknown class string is not a claim above anything',
             '{"claim":"x","observed_by":"MAAT","declared":"VIBES"}', 0)):
        (d / 'rows.json').write_text('[%s]' % row, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(TOOL), str(d / 'rows.json'),
                            'MAAT'], capture_output=True, text=True, timeout=120)
        ok = r.returncode == want
        print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL', label,
                                      r.returncode))
        if not ok:
            bad.append('%s: exit %s, wanted %s' % (label, r.returncode, want))

    # D8-D25: the shapes HERMUZ found on #669 and THOTH re-ran, their
    # neighbours, and the quiet side of each. Author is MAAT, observer is MAAT,
    # so only SELF_REPORTED is supported. The text is asserted as well as the
    # exit, because a refusal and a crash can share one.
    for label, extra, want, says in (
            ('D8 a reference in `evidence` does not hide `class`',
             {'evidence': 'probes/run.log', 'class': 'MEASURED'}, 1, 'FAIL'),
            ('D9 a qualified class is still a claim',
             {'evidence_class': 'MEASURED (one run)'}, 1, 'FAIL'),
            ('D10 a qualified class in lower case is still a claim',
             {'declared': 'measured, bounded'}, 1, 'FAIL'),
            ('D11 a weak class does not hide a stronger one after it',
             {'declared': 'SELF_REPORTED', 'class': 'MEASURED'}, 1, 'FAIL'),
            ('D12 `evidence` stating a class in capitals is a claim',
             {'evidence': 'MEASURED on head abc'}, 1, 'FAIL'),
            ('D13 a class only as `authoritative` beside a weak label',
             {'class': 'SELF_REPORTED', 'authoritative': True}, 1, 'FAIL'),
            ('D14 a qualified honest class stays quiet',
             {'evidence_class': 'SELF_REPORTED (one run)'}, 0, 'PASS'),
            ('D15 a sentence in `evidence` is not a class',
             {'evidence': 'derived from run.log'}, 0, 'PASS'),
            ('D16 SESSION-DERIVED is another word, not DERIVED',
             {'evidence_class': 'SESSION-DERIVED / NON-CANONICAL'}, 0, 'PASS'),
            ('D17 MEASURED_LATER is another word, not MEASURED',
             {'class': 'MEASURED_LATER'}, 0, 'PASS'),
            ('D19 a whole class in `evidence`, lower case, is a claim',
             {'evidence': 'measured'}, 1, 'FAIL'),
            ('D18 NOT MEASURED is refused, not guessed',
             {'evidence_class': 'NOT MEASURED'}, 2, 'names a class without'),
            ('D20 an unclear label does not hide a clear overclaim',
             {'declared': 'MEASURED', 'class': 'NOT MEASURED'}, 1, 'FAIL'),
            ('D21 a clean row beside an unclear one is not a PASS',
             [{'class': 'NOT MEASURED'}, {'declared': 'SELF_REPORTED'}], 2,
             'SELF_OBSERVATION=UNVERIFIED (1 of 2'),
            ('D22 an unclear row beside an overclaim still says FAIL',
             [{'class': 'NOT MEASURED'}, {'declared': 'MEASURED'}], 1, 'FAIL'),
            ('D23 a path in `evidence` is not a class, by folder',
             {'declared': 'SELF_REPORTED', 'evidence': 'MEASURED/run.log'}, 0,
             'PASS'),
            ('D24 a path in `evidence` is not a class, by file name',
             {'declared': 'SELF_REPORTED', 'evidence': 'MEASURED.log'}, 0,
             'PASS'),
            ('D25 `MEASURED.` closing a sentence in `evidence` is a claim',
             {'evidence': 'MEASURED. One run.'}, 1, 'FAIL')):
        (d / 'rows.json').write_text(
            json.dumps([dict(claim='x', observed_by='MAAT', **one)
                        for one in (extra if isinstance(extra, list)
                                    else [extra])]), encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(TOOL), str(d / 'rows.json'),
                            'MAAT'], capture_output=True, text=True, timeout=120)
        ok = r.returncode == want and says in r.stdout
        print('  %s %-56s exit %s' % ('ok  ' if ok else 'FAIL', label,
                                      r.returncode))
        if not ok:
            bad.append('%s: exit %s, wanted %s with %r'
                       % (label, r.returncode, want, says))

    # D7, the must-fail arm: delete the declared-class read and D1 must break.
    src = TOOL.read_text(encoding='utf-8')
    needle = '    declared = declared_class(row)'
    if src.count(needle) != 1:
        print('  FAIL %-56s anchor x%d' % ('D7 the declared-class read is '
                                           'load-bearing', src.count(needle)))
        bad.append('D7 anchor')
    else:
        mut = d / 'so_mut.py'
        mut.write_text(src.replace(needle, '    declared = None'),
                       encoding='utf-8')
        (d / 'rows.json').write_text(
            '[{"claim":"x","observed_by":"MAAT","declared":"MEASURED"}]',
            encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(mut), str(d / 'rows.json'),
                            'MAAT'], capture_output=True, text=True, timeout=120)
        # A mutant that cannot run teaches nothing about the guard: that is a
        # FAIL of the arm, not a pass of it (HORUS, #640).
        broke = r.returncode == 0 and 'SELF_OBSERVATION=' in r.stdout
        print('  %s %-56s exit %s' % ('ok  ' if broke else 'FAIL',
                                      'D7 the declared-class read is '
                                      'load-bearing', r.returncode))
        if not broke:
            bad.append('D7: removing the declared-class read changed nothing '
                       '(or the mutant did not run: %s)' % r.returncode)

    sys.stdout = counted.inner
    total = counted.rows
    if total < len(CASES) + len(REFUSALS):
        print('  FAIL fewer rows were counted than the tables hold')
        bad.append('row counter is not tracking the cases')
        total = len(CASES) + len(REFUSALS)
    print('\ndiscriminating: %s  (%d/%d)' % (not bad, total - len(bad), total))
    print('SCOPE: that the tool separates these provenance cases on these')
    print('  fixtures and refuses the malformed ones. NOT that a named observer')
    print('  is really independent -- the tool takes the names it is given --')
    print('  and not a claim about any record outside this file.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
