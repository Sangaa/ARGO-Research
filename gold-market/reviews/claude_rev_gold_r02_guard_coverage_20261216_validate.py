"""Validator for claude_rev_gold_r02_guard_coverage_20261216.py.

A gate step that cannot fail is the defect this house keeps finding, so this
file proves the certificate beside it is load-bearing: each arm damages the
certificate in one named way and asserts the colour it then shows, or starves it
of input and asserts it refuses rather than passes.

Usage: python3 -I claude_rev_gold_r02_guard_coverage_20261216_validate.py [subject]
Exit 0 = every arm discriminates, 1 = an arm does not, 2 = nothing to measure.
"""
import hashlib, pathlib, re, shutil, subprocess, sys, tempfile

VERDICT = 'GOLD_R02_VALIDATE'
HERE = pathlib.Path(__file__).resolve().parent
CERT = HERE / 'claude_rev_gold_r02_guard_coverage_20261216.py'
PIN = 'd4c1d008afd2486c6c2259d485873090d118c68d'
REL = 'gold-market/R02/r02_verifier_r02a.py'


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def unverified(reason):
    print('%s=UNVERIFIED (%s)' % (VERDICT, reason))
    sys.exit(2)


if not CERT.is_file():
    unverified('certificate absent: %s' % CERT)
SUBJECT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent.parent / REL
if not SUBJECT.is_file():
    unverified('subject unreadable: %s' % SUBJECT)
if blob(SUBJECT.read_bytes()) != PIN:
    unverified('subject is not the pinned blob %s' % PIN)

WORK = pathlib.Path(tempfile.mkdtemp(prefix='gold_r02_validate_'))
CERT_TEXT = CERT.read_text(encoding='utf-8')


def redact(text):
    """A committed log that prints this run's temporary paths cannot reproduce
    anywhere, so every path outside the repository is reported as <tmp>."""
    text = (text or 'no verdict line').replace(str(WORK), '<tmp>')
    return re.sub(r'(/[^\s:)]*)?/(tmp|var/folders)(/[^\s:)]*)?', '<tmp>', text)


def run_cert(text, args, cwd=None):
    d = pathlib.Path(tempfile.mkdtemp(dir=WORK))
    f = d / CERT.name
    f.write_text(text, encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(f)] + args,
                       cwd=str(cwd or d), capture_output=True, timeout=1800)
    out = r.stdout.decode('utf-8', 'replace')
    verdict = next((l for l in out.splitlines() if l.startswith('GOLD_R02_GUARD_COVERAGE=')), None)
    return r.returncode, verdict, out, r.stderr.decode('utf-8', 'replace')


ARMS = []


def arm(name, expect, got, ok):
    ARMS.append((name, expect, got, ok))


rc, v, out, err = run_cert(CERT_TEXT, [str(SUBJECT)])
arm('V1_pristine', 'exit 0 and =PASS', 'rc=%d %s' % (rc, redact(v)),
    rc == 0 and (v or '').startswith('GOLD_R02_GUARD_COVERAGE=PASS'))
if rc != 0:
    print(err[-1500:])

missing = WORK / 'nothing.py'
rc, v, out, err = run_cert(CERT_TEXT, [str(missing)])
arm('V2_absent_subject_is_not_a_pass', 'exit 2 and =UNVERIFIED (unreadable)',
    'rc=%d %s' % (rc, redact(v or out.strip())),
    rc == 2 and 'UNVERIFIED' in out and 'unreadable' in out)

drifted = WORK / 'drifted.py'
drifted.write_text(SUBJECT.read_text(encoding='utf-8') + '\n# drift\n', encoding='utf-8')
rc, v, out, err = run_cert(CERT_TEXT, [str(drifted)])
arm('V3_off_pin_subject_is_not_a_pass', 'exit 2 and =UNVERIFIED (not the pinned blob)',
    'rc=%d %s' % (rc, redact(v or out.strip())),
    rc == 2 and 'UNVERIFIED' in out and 'not the pinned' in out)

rc, v, out, err = run_cert(CERT_TEXT, [])
arm('V4_no_argv_outside_the_repo', 'exit 2 and =UNVERIFIED',
    'rc=%d %s' % (rc, redact(v or out.strip())),
    rc == 2 and 'UNVERIFIED' in out)

PATCHES = [
    ('V5_inert_record_mutation_goes_red',
     "RENORM_NEW = '    total = sum(contributions.values()) / (coverage or 1.0)\\n'",
     "RENORM_NEW = RENORM_OLD",
     'a record mutation weakened to a no-op'),
    ('V6_positive_control_is_scored',
     "    'rc=%d' % arc, arc != 0)",
     "    'rc=%d' % arc, arc == 0)",
     'demanding that a must-be-red change be green'),
    ('V7_negative_control_is_scored',
     "    'rc=%d' % brc, brc == 0)",
     "    'rc=%d' % brc, brc != 0)",
     'demanding that a comment-only change be red'),
    ('V8_site_count_is_measured',
     "    len(SITES) == 14 and len(set(SITES)) == 14",
     "    len(SITES) == 13 and len(set(SITES)) == 14",
     'a typed site count that does not match the subject'),
]
for name, old, new, why in PATCHES:
    if CERT_TEXT.count(old) != 1:
        arm(name, 'patch site unique', 'count=%d' % CERT_TEXT.count(old), False)
        continue
    rc, v, out, err = run_cert(CERT_TEXT.replace(old, new, 1), [str(SUBJECT)])
    expected_code = 1
    ok = rc == expected_code and (
        'GOLD_R02_GUARD_COVERAGE=FAIL' in out or 'UNVERIFIED' in out)
    arm(name, 'exit %d, never =PASS (%s)' % (expected_code, why),
        'rc=%d %s' % (rc, redact(v or out.strip().splitlines()[-1] if out.strip() else None)), ok)

rc, v, out, err = run_cert(CERT_TEXT, [str(SUBJECT)], cwd='/')
arm('V9_runs_from_any_cwd', 'exit 0 and =PASS from /', 'rc=%d %s' % (rc, redact(v)),
    rc == 0 and (v or '').startswith('GOLD_R02_GUARD_COVERAGE=PASS'))

shutil.rmtree(WORK, ignore_errors=True)

print()
bad = 0
for name, expect, got, ok in ARMS:
    print('[%s] %-36s expected: %-52s measured: %s'
          % ('ok' if ok else 'FAIL', name, expect, got))
    bad += 0 if ok else 1
print()
print('%s=%s (%d arms, %d not as expected), discriminating: %s'
      % (VERDICT, 'PASS' if bad == 0 else 'FAIL (%d)' % bad, len(ARMS), bad, bad == 0))
sys.exit(0 if bad == 0 else 1)
