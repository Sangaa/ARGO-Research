"""CLAUDE review of ARGO-Research#422 (HERMUZ scoped receipt bridge) at head
b73a4253ecf49bd513167e06980b2d74532d253f.

What this checks: not that #422's probes pass -- they do, and reproducing a PASS
proves nothing -- but whether the frozen-manifest guard #422 adds can actually
fail. Each mutation is chosen so that one arm of the record's own claim SHOULD
fire; a mutation that leaves every arm quiet is reported as quiet, with a
separate proof of whether the mutation was inert or the guard is absent.

Inputs, in order of preference:
  argv[1]  -- a directory holding the four pinned files side by side, or
  no argv  -- the repository root inferred as this file's parent directory,
              reading tools/receipt_bridge/{probe,frozen_manifest_probe}.py,
              tools/claim_check_detection.py and tools/check_probes_can_fail.py.

A verdict requires that something was read. If a required file is absent or its
Git blob is not the pinned one, this prints UNVERIFIED and exits 2 -- never PASS.
Exit 0 = every row as expected, 1 = at least one row not as expected,
2 = nothing conclusive could be read.
"""
import hashlib, json, pathlib, shutil, subprocess, sys, tempfile

VERDICT = 'RECEIPT_BRIDGE_ARMS'
SUBJECT = 'frozen_manifest_probe.py'
PINS = {
    'probe.py': '8ea470e1dd00fbce27eff74f5ef27bd3cf480a01',
    SUBJECT: '76edb7703fd388f8142b91aa19b35a5e60270135',
    'claim_check_detection.py': 'c624527f2b8da5def0e2b09abda32438344bb2e8',
    'check_probes_can_fail.py': 'bee5be92211d3647751fab6125fa2dd057d20320',
}
REPO_PATHS = {
    'probe.py': 'tools/receipt_bridge/probe.py',
    SUBJECT: 'tools/receipt_bridge/frozen_manifest_probe.py',
    'claim_check_detection.py': 'tools/claim_check_detection.py',
    'check_probes_can_fail.py': 'tools/check_probes_can_fail.py',
}


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def unverified(reason):
    print('%s=UNVERIFIED (%s)' % (VERDICT, reason))
    sys.exit(2)


def locate():
    """Return {flat name: Path}, or exit 2 naming what could not be read."""
    if len(sys.argv) > 1:
        base = pathlib.Path(sys.argv[1]).resolve()
        found = {n: base / n for n in PINS}
        where = 'argv dir %s' % base
    else:
        root = pathlib.Path(__file__).resolve().parent.parent
        found = {n: root / rel for n, rel in REPO_PATHS.items()}
        where = 'repository root %s' % root
    absent = sorted(n for n, p in found.items() if not p.is_file())
    if absent:
        unverified('unreadable under %s: %s' % (where, ','.join(absent)))
    wrong = {n: blob(p.read_bytes()) for n, p in found.items()
             if blob(p.read_bytes()) != PINS[n]}
    if wrong:
        unverified('pinned blob mismatch under %s: %s'
                   % (where, json.dumps(wrong, sort_keys=True)))
    return found


FOUND = locate()
BASE = FOUND[SUBJECT].read_text(encoding='utf-8')


def run_tree(text, argv_name=SUBJECT):
    """Run a copy of the subject in its own fixture tree, so no arm perturbs
    what another arm reads."""
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        for n, p in FOUND.items():
            shutil.copy2(p, d / n)
        (d / SUBJECT).write_text(text, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', '-B', argv_name], cwd=d,
                           capture_output=True, timeout=600)
    return r.returncode, r.stdout.decode('utf-8', 'replace'), r.stderr.decode('utf-8', 'replace')


GUARD = "if ref is None or f.content != ref.content or f.expected != ref.expected:"
EXEC_SITE = "[module.run(manifest[f.key], name) for f in scheduled]"

MUTATIONS = [
    ('M1_drop_bytes_check', GUARD,
     "if ref is None or f.expected != ref.expected:",
     'substituted fixture bytes are no longer refused'),
    ('M2_drop_reference_check', GUARD,
     "if ref is None or f.content != ref.content:",
     'a changed expected verdict is no longer refused'),
    ('M3_drop_key_check', "        ref = manifest.get(f.key)\n",
     "        ref = manifest.get(f.key) or manifest[sorted(manifest)[2]]\n",
     'a foreign scoped key is no longer refused'),
]

rows = []


def row(name, expected, measured, ok):
    rows.append((name, expected, measured, ok))


rc, out, err = run_tree(BASE)
child_runs = sum(1 for l in out.splitlines() if '"rc":' in l)
clean = rc == 0 and err == '' and '2/2 old false-pass witnesses' in out
row('A0_unmutated', 'exit 0, empty stderr, 14 real child runs',
    'rc=%d stderr_bytes=%d child_runs=%d' % (rc, len(err), child_runs),
    clean and child_runs == 14)
if not clean:
    print('\n'.join('[%s] %s | %s' % ('ok' if o else 'FAIL', n, m) for n, _, m, o in rows))
    unverified('subject does not run clean unmutated, so no arm means anything')

for name, old, new, why in MUTATIONS:
    if BASE.count(old) != 1:
        row(name, 'mutation site occurs exactly once',
            'site count=%d' % BASE.count(old), False)
        continue
    mutated = BASE.replace(old, new, 1)
    if name == 'M3_drop_key_check':
        # The guard and the execution lookup read the SAME dict, so dropping the
        # key check at one site alone raises KeyError at the other. A crash is not
        # a guard refusing, so the second site is redirected too and the arm is
        # scored on the guard's verdict, not on an exception.
        mutated = mutated.replace(
            EXEC_SITE,
            "[module.run(manifest.get(f.key) or manifest[sorted(manifest)[2]], name) for f in scheduled]", 1)
    inert = (mutated == BASE)
    mrc, mout, merr = run_tree(mutated)
    fired = mrc != 0 and 'RuntimeError' in merr
    row(name, 'arm fires on a refused-to-refuse guard: %s' % why,
        'mutated=%s rc=%d RuntimeError_in_stderr=%s'
        % (not inert, mrc, 'RuntimeError' in merr), (not inert) and fired)

# M4 is expected to stay QUIET, and that is the finding, not a pass.
mutated4 = BASE.replace(EXEC_SITE, "[module.run(f, name) for f in scheduled]", 1)
m4rc, m4out, m4err = run_tree(mutated4)
row('M4_execute_supplied_not_frozen',
    'NO arm fires: the guard refuses every differing schedule first',
    'mutated=%s rc=%d stderr_bytes=%d' % (mutated4 != BASE, m4rc, len(m4err)),
    mutated4 != BASE and m4rc == 0 and m4err == '')

# ...and M4 is quiet because it is unreachable, not because it is a no-op: in
# every arm that reaches execution, the scheduled object IS the frozen object.
ident = BASE.replace("ROOT = pathlib.Path(__file__).resolve().parent",
                     "ROOT = pathlib.Path(__file__).resolve().parent\n_IDENT = []", 1)
ident = ident.replace(
    EXEC_SITE,
    "[module.run((_IDENT.append(manifest[f.key] is f), manifest[f.key])[1], name) for f in scheduled]", 1)
ident = ident.replace("print('2/2 old false-pass witnesses",
                      "print('IDENTITY', len(_IDENT), all(_IDENT))\nprint('2/2 old false-pass witnesses", 1)
ircode, iout, ierr = run_tree(ident)
iline = next((l for l in iout.splitlines() if l.startswith('IDENTITY')), None)
row('M4_quiet_because_unreachable',
    "IDENTITY 8 True -- all 8 executed objects are the frozen ones",
    '%s rc=%d' % (iline, ircode), iline == 'IDENTITY 8 True' and ircode == 0)

# The record's headline false pass, verified at the child rather than at the
# summary line: the substituted bytes really are what the subprocess received.
sub_blob = blob(b'raise SystemExit(7)\n')
hits = [json.loads(l) for l in out.splitlines() if l.startswith('{') and '"input_blob"' in l]
old_pass = [h for h in hits if h.get('scenario') == 'old_substitute_bytes'
            and h.get('input_blob') == sub_blob]
row('C1_false_pass_reached_the_child',
    'the substituted bytes are the child input and are still observed PASS',
    'runs=%d observed=%s expected=%s' % (len(old_pass), [h['observed'] for h in old_pass],
                                         [h['expected'] for h in old_pass]),
    len(old_pass) == 1 and old_pass[0]['observed'] == 'PASS'
    and old_pass[0]['expected'] == 'PASS')

# Why that PASS is correct behaviour of CLAUDE's own checker and not a bug in it:
# the checker is syntactic and never executes the file it reads.
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    shutil.copy2(FOUND['check_probes_can_fail.py'], d / 'check_probes_can_fail.py')
    (d / 'same.py').write_bytes(b'raise SystemExit(7)\n')
    r = subprocess.run([sys.executable, '-I', '-B', 'check_probes_can_fail.py', 'same.py'],
                       cwd=d, capture_output=True, timeout=120)
verdict_line = next((l.decode() for l in r.stdout.splitlines()
                     if l.startswith(b'PROBES_CAN_FAIL=')), None)
row('C2_checker_is_syntactic_by_design',
    "raise SystemExit(7) -> PROBES_CAN_FAIL=PASS at rc 0",
    'rc=%d verdict=%r' % (r.returncode, verdict_line),
    r.returncode == 0 and verdict_line == 'PROBES_CAN_FAIL=PASS')

# Scope note, not a defect: classify() constrains the verdict LINE and the exit
# code, and ignores every other line of the child's stdout. None of the record's
# five parser controls exercises a verdict line among unrelated output.
head = FOUND['probe.py'].read_text(encoding='utf-8').split('\np = Fixture(', 1)[0]
ns = {'__file__': str(FOUND['probe.py']), '__name__': 'claude_rev_422_classify_only'}
sys.modules[ns['__name__']] = type(sys)(ns['__name__'])
exec(compile(head, str(FOUND['probe.py']), 'exec'), ns)
classify = ns['classify']
noise = classify(0, b'Traceback (most recent call last):\nPROBES_CAN_FAIL=PASS\n', b'')
spaced = classify(0, b'PROBES_CAN_FAIL=PASS \n', b'')
failzero = classify(1, b'PROBES_CAN_FAIL=FAIL (0)\n', b'')
row('C3_classify_ignores_other_stdout',
    "noise+verdict accepted as PASS; trailing space and FAIL (0) refused",
    'noise=%r trailing_space=%r fail_zero=%r' % (noise, spaced, failzero),
    noise == 'PASS' and spaced is None and failzero is None)

print()
fails = 0
for name, expected, measured, ok in rows:
    print('[%s] %-34s expected: %-58s measured: %s'
          % ('ok' if ok else 'FAIL', name, expected, measured))
    fails += 0 if ok else 1
print()
print('%s=%s (%d rows, %d not as expected)'
      % (VERDICT, 'PASS' if fails == 0 else 'FAIL (%d)' % fails, len(rows), fails))
print('SCOPE: whether #422\'s frozen-manifest guard can fail, measured by mutating')
print('  the guard until each half of its stated claim should fire. Not a claim')
print('  about hostile runtimes, authenticated manifests, timeout recovery, or')
print('  anything #422 itself declines to claim.')
sys.exit(0 if fails == 0 else 1)
