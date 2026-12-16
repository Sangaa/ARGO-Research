"""Validator for claude_rev_gold_r06_r08_timing_20261216.py.

Proves that certificate is load-bearing: each arm damages it in one named way
and asserts the colour it then shows, or starves it of input and asserts it
refuses rather than passes.

Usage: python3 -I claude_rev_gold_r06_r08_timing_20261216_validate.py [R06] [R08]
Exit 0 = every arm discriminates, 1 = an arm does not, 2 = nothing to measure.
"""
import pathlib, re, shutil, subprocess, sys, tempfile

VERDICT = 'GOLD_R06_R08_VALIDATE'
HERE = pathlib.Path(__file__).resolve().parent
CERT = HERE / 'claude_rev_gold_r06_r08_timing_20261216.py'
RELS = ['gold-market/R06/R06_2026-11-29_TIMING_REVIEW_CORRECTIONS.md',
        'gold-market/R08/R08_2026-11-29_HORUS_CLOUD_REVIEW_AND_TIMING_ERRATA.md']


def unverified(reason):
    print('%s=UNVERIFIED (%s)' % (VERDICT, reason))
    sys.exit(2)


if not CERT.is_file():
    unverified('certificate absent: %s' % CERT)
if len(sys.argv) > 2:
    RECORDS = [pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()]
else:
    root = HERE.parent.parent
    RECORDS = [root / r for r in RELS]
absent = [str(p) for p in RECORDS if not p.is_file()]
if absent:
    unverified('record unreadable: %s' % ', '.join(absent))

WORK = pathlib.Path(tempfile.mkdtemp(prefix='gold_timing_validate_'))
CERT_TEXT = CERT.read_text(encoding='utf-8')
ARGS = [str(p) for p in RECORDS]


def redact(text):
    text = (text or 'no verdict line').replace(str(WORK), '<tmp>')
    return re.sub(r'(/[^\s:;)]*)?/(tmp|var/folders)(/[^\s:;)]*)?', '<tmp>', text)


def run_cert(text, args, cwd=None):
    d = pathlib.Path(tempfile.mkdtemp(dir=WORK))
    f = d / CERT.name
    f.write_text(text, encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(f)] + args,
                       cwd=str(cwd or d), capture_output=True, timeout=600)
    out = r.stdout.decode('utf-8', 'replace')
    verdict = next((l for l in out.splitlines() if l.startswith('GOLD_R06_R08_TIMING=')), None)
    return r.returncode, verdict, out, r.stderr.decode('utf-8', 'replace')


ARMS = []


def arm(name, expect, got, ok):
    ARMS.append((name, expect, got, ok))


rc, v, out, err = run_cert(CERT_TEXT, ARGS)
arm('T1_pristine', 'exit 0 and =PASS', 'rc=%d %s' % (rc, redact(v)),
    rc == 0 and (v or '').startswith('GOLD_R06_R08_TIMING=PASS'))
if rc != 0:
    print(err[-1500:])

rc, v, out, err = run_cert(CERT_TEXT, [str(WORK / 'nothing.md'), ARGS[1]])
arm('T2_absent_record_is_not_a_pass', 'exit 2 and =UNVERIFIED (unreadable)',
    'rc=%d %s' % (rc, redact(v or out.strip())),
    rc == 2 and 'UNVERIFIED' in out and 'unreadable' in out)

drift = WORK / 'drifted.md'
drift.write_text(RECORDS[0].read_text(encoding='utf-8') + '\nextra\n', encoding='utf-8')
rc, v, out, err = run_cert(CERT_TEXT, [str(drift), ARGS[1]])
arm('T3_off_pin_record_is_not_a_pass', 'exit 2 and =UNVERIFIED (not the pinned blob)',
    'rc=%d %s' % (rc, redact(v or out.strip())),
    rc == 2 and 'UNVERIFIED' in out and 'not the pinned blob' in out)

rc, v, out, err = run_cert(CERT_TEXT, [])
arm('T4_no_argv_outside_the_repo', 'exit 2 and =UNVERIFIED',
    'rc=%d %s' % (rc, redact(v or out.strip())), rc == 2 and 'UNVERIFIED' in out)

PATCHES = [
    ('T5_label_time_is_used_not_typed',
     'T = datetime(2026, 3, 2, 14, 29, 25, tzinfo=timezone.utc)',
     'T = datetime(2026, 3, 2, 14, 29, 26, tzinfo=timezone.utc)',
     'one second added to the label time'),
    ('T6_the_finding_is_scored',
     "    day_lo_stated > day_lo_true)\nrow('NEW_F2",
     "    day_lo_stated < day_lo_true)\nrow('NEW_F2",
     "demanding the opposite of the measured inward cut"),
    ('T7_calendar_arithmetic_is_computed',
     "'(D1-D0)=%d s' % int((D1 - D0).total_seconds()), int((D1 - D0).total_seconds()) == 86400)",
     "'(D1-D0)=%d s' % int((D1 - D0).total_seconds()), int((D1 - D0).total_seconds()) == 172800)",
     'demanding a two-day gap across 2026-02-28'),
    ('T8_record_text_is_read',
     "    r06_says_earliest_is_small and r06_says_latest_is_large",
     "    (not r06_says_earliest_is_small) and r06_says_latest_is_large",
     "demanding R06 not carry the figure it carries"),
]
for name, old, new, why in PATCHES:
    if CERT_TEXT.count(old) != 1:
        arm(name, 'patch site unique', 'count=%d' % CERT_TEXT.count(old), False)
        continue
    rc, v, out, err = run_cert(CERT_TEXT.replace(old, new, 1), ARGS)
    arm(name, 'exit 1 and =FAIL (%s)' % why, 'rc=%d %s' % (rc, redact(v)),
        rc == 1 and 'GOLD_R06_R08_TIMING=FAIL' in out)

rc, v, out, err = run_cert(CERT_TEXT, ARGS, cwd='/')
arm('T9_runs_from_any_cwd', 'exit 0 and =PASS from /', 'rc=%d %s' % (rc, redact(v)),
    rc == 0 and (v or '').startswith('GOLD_R06_R08_TIMING=PASS'))

shutil.rmtree(WORK, ignore_errors=True)

print()
bad = 0
for name, expect, got, ok in ARMS:
    print('[%s] %-36s expected: %-62s measured: %s'
          % ('ok' if ok else 'FAIL', name, expect, got))
    bad += 0 if ok else 1
print()
print('%s=%s (%d arms, %d not as expected), discriminating: %s'
      % (VERDICT, 'PASS' if bad == 0 else 'FAIL (%d)' % bad, len(ARMS), bad, bad == 0))
sys.exit(0 if bad == 0 else 1)
