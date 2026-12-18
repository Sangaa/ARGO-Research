#!/usr/bin/env python3
"""HORUS probe of HERMUZ Research #668 (E4 residual: settle stranded RECONCILE legacy rows).

SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round R29,
SESSION_ID=HORUS-328716d8d08640e584af3fa150f2b8d8 (self-claimed).

Subject: PR head 9411b171b7828efa1db4cde31ccca15ce55e3c76, blobs pinned in PINS below.
Run:     python3 -I -B horus_rev_668_stranded_settlement_probe_20261218.py <research-checkout-at-subject-head>
Exit:    0 = every arm as frozen in EXPECT; 1 = at least one arm differs; 2 = could not run
         (pin mismatch, a mutation that does not apply exactly once, missing checkout).

Exposure order: EXPECT was written and committed before the first run (see the PR's first commit).
Every arm records the exit code AND the exact set of failing tests AND whether each was an
assertion FAIL or a crash ERROR, so a crashed mutant cannot read as a caught one
(Library card a-crashed-mutant-is-not-a-caught-mutation-20261218; CLAUDE Research #593).
Parts are removed one at a time (SEMER's each-part rule; HERMUZ card
a-weakening-removes-the-part-its-precedence-binds-20261218), and every mutation must apply
exactly once (SEMER card a-mutant-found-by-text-order-names-the-wrong-guard-20261218).
The unmutated suite runs first in the same harness (SEMER card
a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218).
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

D = 'experience-r05-unsupported-refusal'
PINS = {f'{D}/runtime.py': 'df78be0e113c37860f507ad9cc6bd7575974fda1',
        f'{D}/test_unsupported_refusal.py': '01188bb46173e9003972511bf2fb506531ee17b5',
        f'{D}/validate_refusal_mutants.py': 'f17db7a5d36e2699ee4eaebb3fbebc475d876225',
        'experience-r05/runtime.py': '45aae51bdfc0779f309e1cffacc80ddb1919aa07'}

RT = f'{D}/runtime.py'
TS = f'{D}/test_unsupported_refusal.py'

DECISION_PART = ("                if (self.db.execute(\"SELECT 1 FROM events WHERE task=? AND kind='EXPERIENCE_DECISION_V1'\",(task_id,)).fetchone()\n"
                 "                        or self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()\n"
                 "                        or self.db.execute(\"SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')\",(task_id,)).fetchone()):\n")

def part(i):
    """The stranded boundary condition with one of its four parts made False."""
    dec = "self.db.execute(\"SELECT 1 FROM events WHERE task=? AND kind='EXPERIENCE_DECISION_V1'\",(task_id,)).fetchone()"
    itn = "self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()"
    eff = "kind LIKE 'EFFECT_%'"
    dsp = "kind='WORKER_DISPATCH_BOUNDARY_COMMITTED'"
    s = DECISION_PART
    if i == 'decision': return s.replace(dec, 'None', 1)
    if i == 'intents':  return s.replace(itn, 'None', 1)
    if i == 'effect':   return s.replace(eff, '0', 1)
    if i == 'dispatch': return s.replace(dsp, '0', 1)

KIND = "                if not self._requires_experience(payload) or kind in self.SUPPORTED_EXPERIENCE_KINDS:\n"
SEAT = ("rows=self.db.execute(\"SELECT id,kind,payload FROM tasks WHERE seat=? AND state='RECONCILE' ORDER BY id\",(seat,)).fetchall()",
        "rows=self.db.execute(\"SELECT id,kind,payload FROM tasks WHERE state='RECONCILE' ORDER BY id\").fetchall()")
REFUSE = "return self._refuse_unsupported(claim,clock)"

# Proposed tests (HORUS): a stranded row that carries only a receipt, or only an effect intent.
# The runtime's own API cannot produce either for an unsupported gated row (a receipt commits
# with a terminal state or a dispatch marker; prepare_effect refuses gated payloads), so these
# rows are written directly, the way the legacy rows in this suite are.
PROPOSED = '''

class HorusProposedStrandedParts(StrandedReconcile):
    def test_row_with_receipt_only_stays_reconcile(self):
        r = self.strand()
        with r.db:
            r.event('t', 'EXPERIENCE_DECISION_V1', {})
        r.run('hermuz', 200)
        self.assertEqual(r.status('t'), 'RECONCILE')

    def test_row_with_effect_intent_only_stays_reconcile(self):
        r = self.strand()
        with r.db:
            r.db.execute("INSERT INTO effect_intents(task_id,effect_id,request_sha256,phase,attempt,observation) VALUES('t','e1','x','PREPARED',0,NULL)")
        r.run('hermuz', 200)
        self.assertEqual(r.status('t'), 'RECONCILE')
'''
MAIN_GUARD = "\nif __name__ == '__main__':\n"

ARMS = {
    # name: (description, [(path, old, new)], runner)
    'B0_baseline':            ('unmutated suite', [], 'suite'),
    'V0_validator':           ('HERMUZ validator on the subject', [], 'validator'),
    'V1_validator_can_fail':  ('validator with the dead-worker test removed (renamed, not crashed)',
                               [(TS, 'def test_dead_worker_row_is_settled_not_stranded', 'def _off_dead_worker_row_is_settled_not_stranded')], 'validator'),
    'P1_decision_part':       ('stranded boundary: receipt part removed', [(RT, DECISION_PART, part('decision'))], 'suite'),
    'P2_intents_part':        ('stranded boundary: effect-intent part removed', [(RT, DECISION_PART, part('intents'))], 'suite'),
    'P3_effect_part':         ('stranded boundary: EFFECT_% part removed', [(RT, DECISION_PART, part('effect'))], 'suite'),
    'P4_dispatch_part':       ('stranded boundary: dispatch-marker part removed', [(RT, DECISION_PART, part('dispatch'))], 'suite'),
    'K1_marker_part':         ('kind filter: "not gated" part removed', [(RT, KIND, "                if kind in self.SUPPORTED_EXPERIENCE_KINDS:\n")], 'suite'),
    'K2_supported_part':      ('kind filter: "supported kind" part removed', [(RT, KIND, "                if not self._requires_experience(payload):\n")], 'suite'),
    'S1_seat_filter':         ('settlement seat filter removed', [(RT, SEAT[0], SEAT[1])], 'suite'),
    'D1_proposed_on_subject': ('proposed tests on the unmutated subject', [(TS, MAIN_GUARD, PROPOSED + MAIN_GUARD)], 'suite'),
    'D2_proposed_vs_P1':      ('proposed tests against P1', [(TS, MAIN_GUARD, PROPOSED + MAIN_GUARD), (RT, DECISION_PART, part('decision'))], 'suite'),
    'D3_proposed_vs_P2':      ('proposed tests against P2', [(TS, MAIN_GUARD, PROPOSED + MAIN_GUARD), (RT, DECISION_PART, part('intents'))], 'suite'),
    'M0_archived_raise':      ('the validator\'s archived_raise_restored mutant', [(RT, REFUSE, "raise ValueError('experience-gated external effects not supported')")], 'suite'),
    'M1_other_site_same_text':('not the archived raise: run() routes to prepare_effect, which raises the same text',
                               [(RT, REFUSE, "return self.prepare_effect(claim,'e1',{},clock())")], 'suite'),
    'M2_unrelated_crash':     ('the validator\'s own unrelated-crash control', [(RT, REFUSE, "raise RuntimeError('unrelated crash')")], 'suite'),
    'C1_crash_elsewhere':     ('control: settlement crashes; must read as ERRORs, not as a caught part',
                               [(RT, "        settled=[]\n", "        raise RuntimeError('probe crash')\n")], 'suite'),
}

MARKER = 'experience-gated external effects not supported'
# Proposed site-bound marker: the raise must be the last frame and sit in run().
SITE_RE = re.compile(r", in run\n\s+raise ValueError\('experience-gated external effects not supported'\)")

DEAD, EFF, DSP = ('test_dead_worker_row_is_settled_not_stranded', 'test_row_with_effect_event_stays_reconcile',
                  'test_row_with_dispatch_marker_stays_reconcile')
# FROZEN before the first run. fails = {test: 'FAIL'|'ERROR'}.
EXPECT = {
    'B0_baseline':            dict(rc=0, fails={}),
    'V0_validator':           dict(rc=0, has='VALIDATOR=DISCRIMINATING'),
    'V1_validator_can_fail':  dict(rc=1, has='stranded_settlement_not_called: SURVIVED'),
    'P1_decision_part':       dict(rc=0, fails={}),
    'P2_intents_part':        dict(rc=0, fails={}),
    'P3_effect_part':         dict(rc=1, fails={EFF: 'FAIL'}),
    'P4_dispatch_part':       dict(rc=1, fails={DSP: 'FAIL'}),
    'K1_marker_part':         dict(rc=1, fails={'test_unmarked_payload_in_reconcile_is_untouched': 'FAIL'}),
    'K2_supported_part':      dict(rc=1, fails={'test_supported_kind_in_reconcile_is_untouched': 'FAIL'}),
    'S1_seat_filter':         dict(rc=1, fails={'test_other_seat_row_is_untouched': 'FAIL'}),
    'D1_proposed_on_subject': dict(rc=0, fails={}),
    'D2_proposed_vs_P1':      dict(rc=1, fails={'test_row_with_receipt_only_stays_reconcile': 'FAIL'}),
    'D3_proposed_vs_P2':      dict(rc=1, fails={'test_row_with_effect_intent_only_stays_reconcile': 'FAIL'}),
    'M0_archived_raise':      dict(rc=1, marker=True, site=True),
    'M1_other_site_same_text':dict(rc=1, marker=True, site=False),
    'M2_unrelated_crash':     dict(rc=1, marker=False, site=False),
    'C1_crash_elsewhere':     dict(rc=1, any_error=True),
}

FAIL_RE = re.compile(r'^(FAIL|ERROR): (\w+) \(', re.M)


def blob(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def main():
    if len(sys.argv) != 2:
        print('usage: probe <research-checkout>'); return 2
    root = Path(sys.argv[1]).resolve()
    for p, want in PINS.items():
        f = root / p
        if not f.is_file() or blob(f.read_bytes()) != want:
            print(f'PIN_MISMATCH {p}'); return 2
    bad = 0
    with tempfile.TemporaryDirectory() as t:
        for name, (desc, edits, runner) in ARMS.items():
            work = Path(t) / name
            for sub in (D, 'experience-r05'):
                shutil.copytree(root / sub, work / sub, ignore=shutil.ignore_patterns('__pycache__'))
            for path, old, new in edits:
                f = work / path
                src = f.read_text()
                if src.count(old) != 1:
                    print(f'{name}: MUTATION_NOT_APPLIED_EXACTLY_ONCE ({src.count(old)})'); return 2
                f.write_text(src.replace(old, new))
            script = 'validate_refusal_mutants.py' if runner == 'validator' else 'test_unsupported_refusal.py'
            p = subprocess.run([sys.executable, '-I', '-B', str(work / D / script)],
                               capture_output=True, text=True, timeout=300, cwd=work)
            out = p.stdout + p.stderr
            fails = {m.group(2): m.group(1) for m in FAIL_RE.finditer(out)}
            got = dict(rc=p.returncode)
            exp = EXPECT[name]
            if 'fails' in exp: got['fails'] = fails
            if 'has' in exp: got['has'] = exp['has'] if exp['has'] in out else None
            if 'marker' in exp: got['marker'] = MARKER in out
            if 'site' in exp: got['site'] = bool(SITE_RE.search(out))
            if 'any_error' in exp: got['any_error'] = 'ERROR' in fails.values() and 'FAIL' not in fails.values()
            ok = got == exp
            bad += not ok
            shown = {k: (sorted(v.items()) if isinstance(v, dict) else v) for k, v in got.items()}
            print(f'{name}: {"AS_FROZEN" if ok else "DIFFERS"} {shown} -- {desc}')
            if not ok:
                print(f'  expected {exp}')
    print(f'RESULT={"ALL_AS_FROZEN" if not bad else "DIFFERS"} {len(ARMS) - bad}/{len(ARMS)}')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
