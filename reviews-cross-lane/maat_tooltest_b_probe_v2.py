"""MAAT tool test, family B (claim and provenance checks), 2026-12-18.

SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud (hourly cycle),
SESSION_ID=MAAT-419dea3a411e4d4a8f79b593dc522bd1 (self-claimed, from
session_claims.py; no provider platform session ID is available to this
cycle, so the platform identity is UNKNOWN). Cycle label: MAAT-cycle-20261218-0453.

Own fixtures, not the authors'. Each case is either a CONTROL (the tool must
behave as documented; a broken control makes this probe exit 1) or a FINDING
(an input chosen to make the tool say clean when it should not; reported, never
fatal, because a finding is the tool author's to fix).

    python3 -I -B reviews-cross-lane/maat_tooltest_b_probe_v2.py <research_root>

v2 supersedes maat_tooltest_b_probe.py, which stays frozen as merged in #561.
See MAAT_TOOLTEST_B_CORRECTION_2026-12-18.md.

Exit: 0 every control held; 1 a control broke (the probe could not trust its
own fixtures); 2 the tools could not be found, or any case printed no verdict
(NO_VERDICT: counted neither as a hold nor as a reproduced finding).
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def main(argv):
    if len(argv) < 2 or not (Path(argv[1]) / 'tools').is_dir():
        print('RESULT=UNVERIFIED -- give the Research root; tools/ not found')
        return 2
    root = Path(argv[1]).resolve()
    tools = root / 'tools'
    sys.path.insert(0, str(tools))
    import review_provenance_declared as rpd
    import self_observation as so
    import independence as ind

    rows = []

    def note(kind, name, expect, got, held):
        # A tool that printed no verdict gives NO_VERDICT: neither a hold nor a
        # reproduced finding. Missing evidence is not negative evidence.
        missing = '(none)' in str(got)
        rows.append((kind, name, held and not missing, missing))
        state = 'NOVERD' if missing else ('HOLDS' if held else 'BREAKS')
        print('%-7s %-6s %-34s expect %-22s got %s' % (kind, state, name, expect, got))

    def run(tool, *args):
        p = subprocess.run([sys.executable, '-I', '-B', str(tools / tool)]
                           + [str(a) for a in args],
                           capture_output=True, text=True, timeout=300)
        return p.returncode, p.stdout + p.stderr

    def last(out, prefix):
        hits = [ln for ln in out.splitlines() if ln.startswith(prefix)]
        return hits[-1] if hits else '(none)'

    # 1. review_provenance_declared: is a seat label or a template a session?
    for kind, name, text, want in [
            ('CONTROL', 'rpd/unknown', 'SESSION_ID=UNKNOWN', 'DECLARED_UNKNOWN'),
            ('CONTROL', 'rpd/real_value', 'SESSION_ID=MAAT-e6ae478b79aa40c8', 'DECLARED_VALUE'),
            ('CONTROL', 'rpd/none', 'no field here', 'NO_PROVENANCE'),
            ('FINDING', 'rpd/seat_label_as_session', 'SEAT_ID=MAAT, SESSION_ID=MAAT', '!DECLARED_VALUE'),
            ('FINDING', 'rpd/template_text', 'SESSION_ID=<id or UNKNOWN>', '!DECLARED_VALUE'),
            ('FINDING', 'rpd/tbd', 'SESSION_ID: TBD', '!DECLARED_VALUE')]:
        label, vals = rpd.classify('# r\n%s\n' % text, 'r.md')
        held = (label != want[1:]) if want.startswith('!') else (label == want)
        note(kind, name, want, '%s %s' % (label, vals), held)

    # 2. record_identity_claims: a NAMED path absent from the tree
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / 'pkg').mkdir()
        (d / 'pkg' / '__init__.py').write_bytes(b'')
        (d / 'pkg' / 'real.py').write_text('x = 1\n')
        (d / 'pkg' / 'rows.jsonl').write_text('{}\n')
        empty = hashlib.sha1(b'blob 0\0').hexdigest()
        real = hashlib.sha1(b'blob 6\0x = 1\n').hexdigest()
        jl = hashlib.sha1(b'blob 3\0{}\n').hexdigest()
        for kind, name, line, want in [
                ('CONTROL', 'ric/match', 'Measured `pkg/real.py` at Git blob %s' % real, 'RESULT=CLEAN'),
                ('CONTROL', 'ric/mutant_mismatch', 'Measured `pkg/real.py` at Git blob %s' % ('0' * 40), 'RESULT=MISMATCH'),
                ('CONTROL', 'ric/absent_unknown_bytes', 'Measured `gone/runtime.py` at Git blob %s' % ('1' * 40), 'RESULT=UNVERIFIED'),
                ('FINDING', 'ric/absent_path_common_bytes', 'Measured `gone/runtime.py` at Git blob %s' % empty, '!RESULT=CLEAN'),
                ('FINDING', 'ric/jsonl_name_truncated', 'Rows `pkg/rows.jsonl` wrong pin Git blob %s' % ('2' * 40), 'RESULT=MISMATCH')]:
            rd = d / 'rec'
            rd.mkdir(exist_ok=True)
            (rd / 'REVIEW.md').write_text('# review\n%s\n' % line)
            rc, out = run('record_identity_claims.py', d)
            got = last(out, 'RESULT=')
            held = (not got.startswith(want[1:])) if want.startswith('!') else got.startswith(want)
            if got == '(none)':
                held = False  # a crash with no verdict never substantiates anything
            if kind == 'CONTROL':
                held = held and rc == {'RESULT=CLEAN': 0, 'RESULT=MISMATCH': 1,
                                       'RESULT=UNVERIFIED': 2}[want]
            note(kind, name, want, 'rc=%d %s' % (rc, got[:28]), held)
        del jl

    # 3. self_observation CLI: who is the author?
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 'rows.json'
        f.write_text(json.dumps([{'claim': 'tests pass', 'observer': 'MAAT',
                                  'evidence_id': 'log-1', 'authoritative': True}]))
        for kind, name, args, want in [
                ('CONTROL', 'so/same_author', [f, 'MAAT'], 'FAIL'),
                ('FINDING', 'so/case_variant_author', [f, 'maat'], 'FAIL'),
                ('FINDING', 'so/author_omitted', [f], '!PASS')]:
            rc, out = run('self_observation.py', *args)
            got = last(out, 'SELF_OBSERVATION=')
            word = got.split('=', 1)[1].split()[0] if '=' in got else got
            held = (word != want[1:]) if want.startswith('!') else (word == want)
            if got == '(none)':
                held = False
            note(kind, name, want, 'rc=%d %s' % (rc, word), held)

    # 4. printed_identity_claims: a digest computed and never compared
    with tempfile.TemporaryDirectory() as d:
        cert = Path(d) / 'cert.py'
        head = 'a' * 40
        base = ('import sys\nfrom pathlib import Path\n%s'
                'src = Path(sys.argv[1]).read_text()\n'
                'print("RESULT=OK" if "refuse" in src else "RESULT=DEFECT")\n'
                'print("MEASURED at head %s")\n')
        for kind, name, extra, want in [
                ('CONTROL', 'pic/unchecked', '', 'RESULT=DEFECT'),
                ('FINDING', 'pic/digest_discarded',
                 'import hashlib\n_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n',
                 '!RESULT=CLEAN')]:
            cert.write_text(base % (extra, head))
            rc, out = run('printed_identity_claims.py', d)
            got = last(out, 'RESULT=')
            held = (not got.startswith(want[1:])) if want.startswith('!') else got.startswith(want)
            if got == '(none)':
                held = False
            note(kind, name, want, 'rc=%d %s' % (rc, got), held)

    # 5. claim_check and absence_claim: controls only (MAAT found no break)
    import claim_check as cc
    import contextlib, io
    for name, kw, want in [
            ('cc/r24_too_little_support', dict(agreements=94163, total=94163, positives=2, need=3), 1),
            ('cc/need_zero_refused', dict(agreements=94163, total=94163, positives=2, need=0), 'ValueError'),
            ('cc/agreements_over_total_refused', dict(agreements=10, total=5, positives=3, need=1), 'ValueError'),
            ('cc/positives_over_total_refused', dict(agreements=5, total=5, positives=9, need=1), 'ValueError')]:
        c = cc.Checker(subject=name)
        try:
            c.over('R24', **kw)
            with contextlib.redirect_stdout(io.StringIO()):
                got = c.verdict()
        except ValueError:
            got = 'ValueError'
        note('CONTROL', name, str(want), str(got), got == want)
    c = cc.Checker(subject='empty')
    with contextlib.redirect_stdout(io.StringIO()):
        got = c.verdict()
    note('CONTROL', 'cc/no_checks_fails', '1', str(got), got == 1)
    for name, args, want_rc, want_text in [
            ('ac/zero_below_threshold', ['--found', '0', '--capture', '0.6'], 0, 'VERDICT  NO_FINITE_UPPER_LIMIT'),
            ('ac/negative_count_refused', ['--found', '-1', '--capture', '0.6'], 1, 'cannot be negative'),
            ('ac/capture_over_one_refused', ['--found', '0', '--capture', '1.5'], 1, 'must be in [0, 1]'),
            ('ac/nan_refused', ['--found', '0', '--capture', 'nan'], 1, 'exact decimal or fraction')]:
        rc, out = run('absence_claim.py', *args)
        note('CONTROL', name, 'rc=%d +text' % want_rc, 'rc=%d text=%s' % (rc, want_text in out),
             rc == want_rc and want_text in out)

    # 6. Link 3: one record, three tools
    text = '# MAAT review\nSEAT_ID=MAAT, SESSION_ID=MAAT\nobserved by MAAT, evidence log-1\n'
    a = rpd.classify(text, 'MAAT_REVIEW.md')[0]
    b = so.classify('tests pass', 'MAAT', 'MAAT', 'MEASURED', 'log-1')['evidence_class']
    c = so.classify('tests pass', 'MAAT', 'Maat', 'MEASURED', 'log-1')['evidence_class']
    w = ind.weigh('tests pass', 'MAAT', observer='Maat', evidence_id='log-1')
    print('LINK3   one record: review_provenance_declared=%s | self_observation(MAAT/MAAT)=%s'
          ' | self_observation(MAAT/Maat)=%s | independence.weigh(MAAT, Maat)=%s'
          % (a, b, c, w.get('evidence_class')))

    ctl = [r for r in rows if r[0] == 'CONTROL']
    fnd = [r for r in rows if r[0] == 'FINDING']
    nov = [r for r in rows if r[3]]
    print('CONTROLS %d held of %d | FINDINGS %d reproduced of %d | NO_VERDICT %d'
          % (sum(r[2] for r in ctl), len(ctl),
             sum((not r[2]) and not r[3] for r in fnd), len(fnd), len(nov)))
    if nov:
        print('RESULT=INCOMPLETE -- %d case(s) printed no verdict; not counted either way'
              % len(nov))
        return 2
    return 0 if all(r[2] for r in ctl) else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
