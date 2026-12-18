"""MAAT tool test, family B (claim and provenance checks), 2026-12-18.

SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud (hourly cycle),
SESSION_ID=MAAT-cycle-20261218-0453 (self-claimed).

Own fixtures, not the authors'. Each case is either a CONTROL (the tool must
behave as documented; a broken control makes this probe exit 1) or a FINDING
(an input chosen to make the tool say clean when it should not; reported, never
fatal, because a finding is the tool author's to fix).

    python3 -I -B reviews-cross-lane/maat_tooltest_b_probe.py <research_root>

Exit: 0 every control held; 1 a control broke (the probe could not trust its
own fixtures); 2 the tools could not be found (nothing was read).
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
        rows.append((kind, name, held))
        print('%-7s %-6s %-34s expect %-22s got %s'
              % (kind, 'HOLDS' if held else 'BREAKS', name, expect, got))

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
                ('CONTROL', 'ric/absent_unknown_bytes', 'Measured `gone/runtime.py` at Git blob %s' % ('1' * 40), '!RESULT=CLEAN'),
                ('FINDING', 'ric/absent_path_common_bytes', 'Measured `gone/runtime.py` at Git blob %s' % empty, '!RESULT=CLEAN'),
                ('FINDING', 'ric/jsonl_name_truncated', 'Rows `pkg/rows.jsonl` wrong pin Git blob %s' % ('2' * 40), 'RESULT=MISMATCH')]:
            rd = d / 'rec'
            rd.mkdir(exist_ok=True)
            (rd / 'REVIEW.md').write_text('# review\n%s\n' % line)
            rc, out = run('record_identity_claims.py', d)
            got = last(out, 'RESULT=')
            held = (not got.startswith(want[1:])) if want.startswith('!') else got.startswith(want)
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
            note(kind, name, want, 'rc=%d %s' % (rc, got), held)

    # 5. Link 3: one record, three tools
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
    print('CONTROLS %d held of %d | FINDINGS %d broke of %d'
          % (sum(r[2] for r in ctl), len(ctl), sum(not r[2] for r in fnd), len(fnd)))
    return 0 if all(r[2] for r in ctl) else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
