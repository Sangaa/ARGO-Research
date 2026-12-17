"""CLAUDE review of gold-market R02/R02a: which of the verifier's issuance
guards its own suite can actually see.

Subject: gold-market/R02/r02_verifier_r02a.py, pinned at Git blob
d4c1d008afd2486c6c2259d485873090d118c68d -- the exact blob
R02_VERIFIER_REVIEW_AND_RERUN_2026-11-22.md names as the reviewed one.

The record reports 11/11 passing and one executed mutation. Reproducing that
proves the file runs. This asks the next question: `validate_issue` emits
fourteen distinct failure codes, and a code no test asserts is a guard whose
removal nobody would notice. Each code's emission is removed in its own fixture
tree and the suite is re-run; a code whose removal leaves the suite green is
unwatched. The record's own mutation arm is reproduced, and the one assertion in
it that looks like the anti-renormalization control is tested separately.

Usage: python3 -I claude_rev_gold_r02_guard_coverage_20261216.py [path to subject]
  default: gold-market/R02/r02_verifier_r02a.py under this file's repository root.
A verdict requires that the subject was read: an absent file or an off-pin blob
prints UNVERIFIED and exits 2, never PASS. Exit 0 = every row as expected,
1 = a row is not, 2 = nothing conclusive could be read.
"""
import hashlib, pathlib, re, shutil, subprocess, sys, tempfile

VERDICT = 'GOLD_R02_GUARD_COVERAGE'
PIN = 'd4c1d008afd2486c6c2259d485873090d118c68d'
REL = 'gold-market/R02/r02_verifier_r02a.py'


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def unverified(reason):
    print('%s=UNVERIFIED (%s)' % (VERDICT, reason))
    sys.exit(2)


if len(sys.argv) > 1:
    SUBJECT = pathlib.Path(sys.argv[1]).resolve()
else:
    SUBJECT = pathlib.Path(__file__).resolve().parent.parent.parent / REL
if not SUBJECT.is_file():
    unverified('subject unreadable: %s' % SUBJECT)
actual = blob(SUBJECT.read_bytes())
if actual != PIN:
    unverified('subject blob %s is not the pinned %s' % (actual, PIN))
BASE = SUBJECT.read_text(encoding='utf-8')

# The fourteen codes, read out of the subject rather than typed from the record.
SITES = re.findall(r'^\s*failures\.append\((".*?".*?)\)\s*$', BASE, re.M)
CODES = [re.match(r'"([^":]+)', s).group(1) for s in SITES]


def run(text):
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / 'subject.py'
        f.write_text(text, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', '-B', 'subject.py'], cwd=d,
                           capture_output=True, timeout=300)
    return r.returncode, r.stdout.decode('utf-8', 'replace'), r.stderr.decode('utf-8', 'replace')


rows = []


def row(name, expected, measured, ok):
    rows.append((name, expected, measured, ok))


rc, out, err = run(BASE)
ran = re.search(r'^Ran (\d+) tests', err, re.M)
ntests = int(ran.group(1)) if ran else -1
clean = rc == 0 and ntests == 11 and err.rstrip().endswith('OK')
row('A0_unmutated', 'exit 0, Ran 11 tests, OK',
    'rc=%d ran=%d tail=%r' % (rc, ntests, err.rstrip()[-2:]), clean)
row('A1_site_census', '14 failure-code sites, each textually unique',
    'sites=%d unique=%d codes=%d each_appended_once=%s'
    % (len(SITES), len(set(SITES)), len(set(CODES)),
       all(BASE.count('failures.append(%s)' % s) == 1 for s in SITES)),
    len(SITES) == 14 and len(set(SITES)) == 14
    and all(BASE.count('failures.append(%s)' % s) == 1 for s in SITES))
if not clean or len(SITES) != 14:
    for n, e, m, o in rows:
        print('[%s] %s | %s' % ('ok' if o else 'FAIL', n, m))
    unverified('subject does not run clean, or its failure sites are not as counted')

# The record's own arm: renormalize the weighted sum by the available coverage.
RENORM_OLD = '    total = sum(contributions.values())\n'
RENORM_NEW = '    total = sum(contributions.values()) / (coverage or 1.0)\n'
if BASE.count(RENORM_OLD) != 1:
    row('A2_record_mutation', 'scoring line occurs exactly once',
        'count=%d' % BASE.count(RENORM_OLD), False)
else:
    mrc, mout, merr = run(BASE.replace(RENORM_OLD, RENORM_NEW, 1))
    named = 'test_missing_feature_is_zero_weight_shadow_without_renormalizing' in merr
    row('A2_record_mutation_fires',
        "exit 1 and the record's named test among the failures",
        'rc=%d named_test_failed=%s' % (mrc, named), mrc == 1 and named)

# ...but NOT through the assertion that looks like the control. The last line of
# that test derives its comparand from the result it is checking, so it holds
# whatever weighted_score does. Evaluated on its own, under the same mutation.
probe = BASE.replace(RENORM_OLD, RENORM_NEW, 1).replace(
    'if __name__ == "__main__":\n    unittest.main(verbosity=2)',
    '''if __name__ == "__main__":
    raw = {"DXY": {"value": 0.0075, "unit": "decimal_return"},
           "REAL": None, "MOM": None, "ETF": None}
    r = weighted_score(raw)
    mutant = r["S"] / r["coverage"]
    print("CONTROL_S", round(r["S"], 6), "MUTANT", round(mutant, 6),
          "NOT_ALMOST_EQUAL", not isclose(r["S"], mutant, abs_tol=5e-8))''', 1)
prc, pout, perr = run(probe)
line = next((l for l in pout.splitlines() if l.startswith('CONTROL_S')), None)
row('A3_lookalike_control_pins_nothing',
    'under the same mutation the final assertNotAlmostEqual still holds',
    '%s rc=%d' % (line, prc),
    line is not None and line.endswith('NOT_ALMOST_EQUAL True') and prc == 0)

# Before trusting the green/red split, bound the classifier itself: a change that
# MUST be red, and a change that MUST be green. Without these, a harness that
# silently failed to run the suite would report every guard as unwatched.
arc, aout, aerr = run(BASE.replace('AMPLITUDE = 0.013', 'AMPLITUDE = 0.02', 1))
row('A5_classifier_positive_control', 'a changed forecast amplitude turns the suite red',
    'rc=%d' % arc, arc != 0)
brc, bout, berr = run(BASE.replace('import re\n', 'import re  # comment-only change\n', 1))
row('A6_classifier_negative_control', 'a comment-only change leaves the suite green',
    'rc=%d' % brc, brc == 0)

# Guard coverage: remove one failure code's emission at a time.
watched, unwatched = [], []
for site, code in zip(SITES, CODES):
    mutated = BASE.replace('failures.append(%s)' % site, 'pass', 1)
    if mutated == BASE:
        row('G_%s' % code, 'site removable', 'replacement did not apply', False)
        continue
    grc, gout, gerr = run(mutated)
    (watched if grc != 0 else unwatched).append(code)

for code in sorted(set(CODES)):
    seen = code in watched
    row('G_%s' % code,
        'removal turns the suite red' if seen else 'removal leaves the suite GREEN',
        'suite goes %s without it' % ('red' if seen else 'green'), True)

row('A4_coverage_split', 'every one of the 14 codes classified',
    '%d watched, %d unwatched, %d codes'
    % (len(watched), len(unwatched), len(watched) + len(unwatched)),
    len(watched) + len(unwatched) == 14)

print()
fails = 0
for name, expected, measured, ok in rows:
    print('[%s] %-46s expected: %-58s measured: %s'
          % ('ok' if ok else 'FAIL', name, expected, measured))
    fails += 0 if ok else 1
print()
print('WATCHED   (%d): %s' % (len(watched), ' '.join(sorted(watched))))
print('UNWATCHED (%d): %s' % (len(unwatched), ' '.join(sorted(unwatched))))
print()
print('%s=%s (%d rows, %d not as expected)'
      % (VERDICT, 'PASS' if fails == 0 else 'FAIL (%d)' % fails, len(rows), fails))
print('SCOPE: which failure codes of validate_issue the subject\'s own 11 tests')
print('  can see, measured by removing each code\'s emission in its own fixture')
print('  tree. An unwatched code is NOT a wrong guard -- every guard here was')
print('  read and is correct as written. It is a guard whose removal or')
print('  inversion this suite would not report. Says nothing about the market')
print('  claims of the lane, the authority of any calendar, or any source.')
sys.exit(0 if fails == 0 else 1)
