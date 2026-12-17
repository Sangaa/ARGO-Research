"""Validator for claude_rev_422_receipt_bridge_20261216.py.

A gate step that cannot fail is the defect this house keeps finding, so this
file exists to prove the certificate beside it is load-bearing: each arm damages
the certificate in one named way and asserts it goes red, or starves it of input
and asserts it says UNVERIFIED rather than PASS. If every arm here passes while
the certificate's own verdict is green, the green means something.

Usage: python3 -I claude_rev_422_receipt_bridge_20261216_validate.py [subject_dir]
  subject_dir -- directory holding the four pinned #422 files. Default: inferred
  from the repository root the same way the certificate infers it.
Exit 0 = every arm discriminates, 1 = an arm does not, 2 = nothing to measure.
"""
import pathlib, shutil, subprocess, sys, tempfile

VERDICT = 'REV_422_VALIDATE'
HERE = pathlib.Path(__file__).resolve().parent
CERT = HERE / 'claude_rev_422_receipt_bridge_20261216.py'
NAMES = ['probe.py', 'frozen_manifest_probe.py',
         'claim_check_detection.py', 'check_probes_can_fail.py']
REPO_PATHS = {
    'probe.py': 'tools/receipt_bridge/probe.py',
    'frozen_manifest_probe.py': 'tools/receipt_bridge/frozen_manifest_probe.py',
    'claim_check_detection.py': 'tools/claim_check_detection.py',
    'check_probes_can_fail.py': 'tools/check_probes_can_fail.py',
}


def unverified(reason):
    print('%s=UNVERIFIED (%s)' % (VERDICT, reason))
    sys.exit(2)


if not CERT.is_file():
    unverified('certificate absent: %s' % CERT)

if len(sys.argv) > 1:
    SUBJ = pathlib.Path(sys.argv[1]).resolve()
    src = {n: SUBJ / n for n in NAMES}
else:
    root = HERE.parent
    src = {n: root / rel for n, rel in REPO_PATHS.items()}
absent = sorted(n for n, p in src.items() if not p.is_file())
if absent:
    unverified('subject files unreadable: %s' % ','.join(absent))

WORK = pathlib.Path(tempfile.mkdtemp(prefix='rev422_validate_'))
GOOD = WORK / 'good'
GOOD.mkdir()
for n, p in src.items():
    shutil.copy2(p, GOOD / n)
CERT_TEXT = CERT.read_text(encoding='utf-8')


def run_cert(text, args, cwd=None):
    d = pathlib.Path(tempfile.mkdtemp(dir=WORK))
    f = d / CERT.name
    f.write_text(text, encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(f)] + args,
                       cwd=str(cwd or d), capture_output=True, timeout=1800)
    return r.returncode, r.stdout.decode('utf-8', 'replace'), r.stderr.decode('utf-8', 'replace')


def redact(text):
    """A committed log that prints this run's temporary paths cannot reproduce
    anywhere, so the measurement strings carry <tmp> instead."""
    return text.replace(str(WORK), '<tmp>')


def verdict_of(out):
    for l in out.splitlines():
        if l.startswith('RECEIPT_BRIDGE_ARMS='):
            return l
    return None


ARMS = []


def arm(name, expect, got, ok):
    ARMS.append((name, expect, got, ok))


rc, out, err = run_cert(CERT_TEXT, [str(GOOD)])
arm('V1_pristine', 'exit 0 and =PASS', 'rc=%d %s' % (rc, redact(verdict_of(out) or 'no verdict line')),
    rc == 0 and (verdict_of(out) or '').startswith('RECEIPT_BRIDGE_ARMS=PASS'))
if rc != 0:
    print(err[-1500:])

# Starved of input it must refuse, not pass.
empty = WORK / 'empty'
empty.mkdir()
rc, out, err = run_cert(CERT_TEXT, [str(empty)])
arm('V2_no_input_is_not_a_pass', 'exit 2 and =UNVERIFIED (unreadable)',
    'rc=%d %s' % (rc, redact(verdict_of(out) or 'no verdict line')),
    rc == 2 and 'UNVERIFIED' in out and 'unreadable' in out)

# No argv at all, from a tree that is not a repository.
rc, out, err = run_cert(CERT_TEXT, [])
arm('V3_no_argv_outside_a_repo', 'exit 2 and =UNVERIFIED (unreadable)',
    'rc=%d %s' % (rc, redact(verdict_of(out) or 'no verdict line')),
    rc == 2 and 'UNVERIFIED' in out and 'unreadable' in out)

# One pinned file replaced by different bytes: identity, not presence, is checked.
tampered = WORK / 'tampered'
tampered.mkdir()
for n in NAMES:
    shutil.copy2(GOOD / n, tampered / n)
(tampered / 'check_probes_can_fail.py').write_text(
    (tampered / 'check_probes_can_fail.py').read_text(encoding='utf-8') + '\n# drift\n',
    encoding='utf-8')
rc, out, err = run_cert(CERT_TEXT, [str(tampered)])
arm('V4_pin_drift_is_not_a_pass', 'exit 2 and =UNVERIFIED (pinned blob mismatch)',
    'rc=%d %s' % (rc, redact(verdict_of(out) or 'no verdict line')),
    rc == 2 and 'UNVERIFIED' in out and 'pinned blob mismatch' in out)

# An inert mutation must be reported as inert, not as a quiet guard.
inert = CERT_TEXT.replace('''    ('M1_drop_bytes_check', GUARD,
     "if ref is None or f.expected != ref.expected:",''',
                          '''    ('M1_drop_bytes_check', GUARD,
     GUARD,''', 1)
if inert == CERT_TEXT:
    arm('V5_inert_mutation_goes_red', 'patch site found', 'site not found', False)
else:
    rc, out, err = run_cert(inert, [str(GOOD)])
    arm('V5_inert_mutation_goes_red', 'exit 1 and =FAIL',
        'rc=%d %s' % (rc, redact(verdict_of(out) or 'no verdict line')),
        rc == 1 and 'RECEIPT_BRIDGE_ARMS=FAIL' in out)

# The quiet row is scored, not decorative: demand that M4 fire and the
# certificate must go red, because it does not.
flipped = CERT_TEXT.replace("    mutated4 != BASE and m4rc == 0 and m4err == '')",
                            "    mutated4 != BASE and m4rc != 0)", 1)
if flipped == CERT_TEXT:
    arm('V6_quiet_row_is_scored', 'patch site found', 'site not found', False)
else:
    rc, out, err = run_cert(flipped, [str(GOOD)])
    arm('V6_quiet_row_is_scored', 'exit 1 and =FAIL',
        'rc=%d %s' % (rc, redact(verdict_of(out) or 'no verdict line')),
        rc == 1 and 'RECEIPT_BRIDGE_ARMS=FAIL' in out)

# The child-run count is asserted against the subject, not typed from memory:
# demand 13 and the certificate must go red at 14.
wrongcount = CERT_TEXT.replace('clean and child_runs == 14)', 'clean and child_runs == 13)', 1)
if wrongcount == CERT_TEXT:
    arm('V7_child_run_count_is_measured', 'patch site found', 'site not found', False)
else:
    rc, out, err = run_cert(wrongcount, [str(GOOD)])
    arm('V7_child_run_count_is_measured', 'exit 1 and =FAIL',
        'rc=%d %s' % (rc, redact(verdict_of(out) or 'no verdict line')),
        rc == 1 and 'RECEIPT_BRIDGE_ARMS=FAIL' in out)

# No hidden dependence on a checkout path: run it from the filesystem root.
rc, out, err = run_cert(CERT_TEXT, [str(GOOD)], cwd='/')
arm('V8_runs_from_any_cwd', 'exit 0 and =PASS from /',
    'rc=%d %s' % (rc, redact(verdict_of(out) or 'no verdict line')),
    rc == 0 and (verdict_of(out) or '').startswith('RECEIPT_BRIDGE_ARMS=PASS'))

shutil.rmtree(WORK, ignore_errors=True)

print()
bad = 0
for name, expect, got, ok in ARMS:
    print('[%s] %-32s expected: %-42s measured: %s'
          % ('ok' if ok else 'FAIL', name, expect, got))
    bad += 0 if ok else 1
print()
print('%s=%s (%d arms, %d not as expected), discriminating: %s'
      % (VERDICT, 'PASS' if bad == 0 else 'FAIL (%d)' % bad, len(ARMS), bad, bad == 0))
sys.exit(0 if bad == 0 else 1)
