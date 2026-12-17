"""CLAUDE review certificate for the R08 reproduction-boundary correction (#342 head
70fb0aa29a35), which adds KERNEL_PINS / verify_kernel to horus_effect_validity_r08.py.

The 10:15Z review of #342 covered head f193142b0 and listed the installer's refusal
paths among what it did NOT test. HORUS then added a pin control at 11:03Z in answer
to that gap. This certificate reviews the control itself:

  * the correction's identity, and that the delta is EXACTLY the guard (removing it
    reproduces the pre-correction blob byte for byte);
  * that the pin table equals the capsule it claims to pin, member for member;
  * that the corrected harness still produces the archived output, and that the
    pre-correction harness produces the same output -- i.e. the guard changed no result;
  * four negative arms that drive the guard (changed member, missing member, symlinked
    member, and a load-bearing break with the pin updated to match);
  * two arms that MEASURE the bounds the record states in words -- point-in-time
    verification, and files in the kernel directory that no pin covers.

Every mutation anchor is asserted unique BEFORE the mutation, and every arm runs on a
disposable copy of the kernel, so a green arm cannot be read as an absent guard and an
inert mutation is never reported as a gap.

    python3 -I horus-cycle-exchange/reviews/claude_rev_r08_pin_control.py <lane-dir> <capsule-json>

<lane-dir>     a checkout of #342 head holding horus_effect_validity_r08.{py,jsonl} and
               HORUS_R03_EFFECT_VALIDITY_R08_20261215.md
<capsule-json> tools/portable/session-kernel-r03.json at live main

Exits non-zero if any [FAIL] is printed. Review instrument only: it writes nothing
outside its own temporary directories and mutates no file in any repository.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ART = {
    'HORUS_R03_EFFECT_VALIDITY_R08_20261215.md': 'b428b404aae99e68835545d0107875c51b2dab48',
    'horus_effect_validity_r08.py': '98d989978abad2de35280dc3f752a35ac3eb459f',
    'horus_effect_validity_r08.jsonl': '21c165471d3457e17cf473093bf9f35284224cf6',
}
CORRECTED_SHA256 = 'd131cbc5973794dc7db863791bddb9590120305ef86d21be8954a9457749a87f'
PRE_CORRECTION_BLOB = '42020abf0c6e543d2d1b38c8475aecaf0913cdee'
CAPSULE_BLOB = '03a92ebd8c4b4fef910e578b057b0ba9f826b174'
CAPSULE_REVISION = 'dba3aad42455802e0c7d8c84804557db69d964a4'
ENTRY = 'session_decision.py'

# The three hunks the correction added, as they appear in the corrected source.
GUARD_CALL = '    verify_kernel(kernel)\n'
GUARD_DEF_HEAD = '\ndef verify_kernel(kernel):\n'

FAILED = []


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def check(name, ok, detail=''):
    print('[%s] %s%s' % ('PASS' if ok else 'FAIL', name, (' -- ' + detail) if detail else ''))
    if not ok:
        FAILED.append(name)
    return ok


def note(text):
    print('       . ' + text)


def install_kernel(capsule, dest):
    """Install the r03 capsule the way the record says it was installed."""
    raw = Path(capsule).read_bytes()
    doc = json.loads(raw)
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=False)
    for row in doc['files']:
        (dest / row['path']).write_bytes(row['source'].encode('utf-8'))
    return blob(raw), doc


def run_harness(src_text, kernel, timeout=300):
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / 'harness.py'
        p.write_text(src_text)
        r = subprocess.run([sys.executable, '-I', str(p), str(kernel)],
                           capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr


def fresh_kernel(capsule, tmp, tag):
    k = Path(tmp) / ('kernel-' + tag)
    install_kernel(capsule, k)
    return k


def mutate(text, old, new, label):
    n = text.count(old)
    if not check('%s :: anchor unique before mutation' % label, n == 1, 'count=%d' % n):
        return None
    return text.replace(old, new)


# ------------------------------------------------------------------ 1. identity
def c1_identity(lane, capsule):
    for name, want in sorted(ART.items()):
        got = blob((lane / name).read_bytes())
        check('C1 blob %s' % name, got == want, got)
    src = (lane / 'horus_effect_validity_r08.py').read_bytes()
    got = hashlib.sha256(src).hexdigest()
    check('C1 corrected source sha256', got == CORRECTED_SHA256, got)
    craw = Path(capsule).read_bytes()
    cb = blob(craw)
    check('C1 capsule blob', cb == CAPSULE_BLOB, cb)
    rev = json.loads(craw)['revision']
    check('C1 capsule revision', rev == CAPSULE_REVISION, rev)


# ------------------------------------------- 2. the pin table equals the capsule
def c2_pins_match_capsule(lane, capsule):
    src = (lane / 'horus_effect_validity_r08.py').read_text()
    ns = {}
    for line in src.splitlines():
        if line.startswith('KERNEL_PINS = '):
            exec(line, ns)          # the literal only; no import, no call
            break
    pins = ns.get('KERNEL_PINS')
    if not check('C2 pin table parsed', isinstance(pins, dict), str(type(pins))):
        return None
    doc = json.loads(Path(capsule).read_bytes())
    declared = {row['path']: row['blob'] for row in doc['files']}
    check('C2 pin table equals capsule member-for-member', pins == declared,
          'pins=%d declared=%d symmetric_difference=%s'
          % (len(pins), len(declared),
             sorted(set(pins.items()) ^ set(declared.items())) or 'none'))
    check('C2 every pinned blob is the installed byte blob',
          all(blob(row['source'].encode('utf-8')) == row['blob'] for row in doc['files']),
          '%d members' % len(doc['files']))
    return pins


# ------------------------------- 3. the delta is exactly the guard, and nothing else
def c3_delta_is_exactly_the_guard(lane):
    text = (lane / 'horus_effect_validity_r08.py').read_text()
    # Remove the call, then the whole verify_kernel def and the KERNEL_PINS line.
    stripped = mutate(text, GUARD_CALL, '', 'C3 strip guard call')
    if stripped is None:
        return
    lines = stripped.splitlines(keepends=True)
    out, drop = [], False
    for line in lines:
        if line.startswith('KERNEL_PINS = '):
            continue
        if line.startswith('def verify_kernel('):
            drop = True
            continue
        if drop:
            if line.strip() == '' or line.startswith((' ', '\t')):
                continue
            drop = False
        out.append(line)
    # The correction also added blank separators around the block.
    rebuilt = ''.join(out).replace('def ev(ref): return {\'origin\':\'fixture_readback\',\'ref\':ref}\n\n\ndef main(kernel):',
                                   'def ev(ref): return {\'origin\':\'fixture_readback\',\'ref\':ref}\ndef main(kernel):')
    got = blob(rebuilt.encode('utf-8'))
    check('C3 removing the guard reproduces the pre-correction blob',
          got == PRE_CORRECTION_BLOB, got)
    return rebuilt


# -------------------------------------------------- 4/5. reproduction, both versions
def c4_reproduction(lane, capsule, tmp, pre_text):
    archived = (lane / 'horus_effect_validity_r08.jsonl').read_bytes()
    corrected = (lane / 'horus_effect_validity_r08.py').read_text()

    k = fresh_kernel(capsule, tmp, 'repro')
    files = sorted(p.name for p in k.iterdir() if p.is_file())
    check('C4 installed member count', len(files) == 12, '%d files' % len(files))

    outs = []
    for i in (1, 2):
        rc, out, err = run_harness(corrected, k)
        outs.append(out.encode('utf-8'))
        check('C4 corrected harness run %d exit 0' % i, rc == 0, 'rc=%s err=%s' % (rc, err[-200:]))
    check('C4 corrected stdout byte-identical to archived jsonl',
          outs[0] == archived, 'sent=%d archived=%d' % (len(outs[0]), len(archived)))
    check('C4 corrected harness is deterministic across two runs', outs[0] == outs[1])

    if pre_text is not None:
        k2 = fresh_kernel(capsule, tmp, 'repro-pre')
        rc, out, err = run_harness(pre_text, k2)
        check('C5 pre-correction harness exit 0', rc == 0, 'rc=%s' % rc)
        check('C5 the guard changed no result -- same stdout both versions',
              out.encode('utf-8') == archived)
    return archived


# ------------------------------------------------------- 6-9. driving the guard
def c6_guard_arms(lane, capsule, tmp, archived, pins):
    corrected = (lane / 'horus_effect_validity_r08.py').read_text()

    # ARM A -- HORUS's own negative control: a harmless comment on an imported dependency.
    k = fresh_kernel(capsule, tmp, 'arm-a')
    target = k / 'session_checkpoint_resume.py'
    target.write_bytes(target.read_bytes() + b'\n# harmless comment\n')
    rc, out, err = run_harness(corrected, k)
    check('C6 ARM A changed member -> exit 1', rc == 1, 'rc=%s' % rc)
    check('C6 ARM A no fixture output before refusal', out == '', '%d stdout lines' % len(out.splitlines()))
    check('C6 ARM A message names the changed member',
          'kernel blob mismatch: session_checkpoint_resume.py' in err,
          err.strip().splitlines()[-1] if err.strip() else '(no stderr)')
    # and the same change is invisible to the pre-correction harness
    k = fresh_kernel(capsule, tmp, 'arm-a-pre')
    t2 = k / 'session_checkpoint_resume.py'
    t2.write_bytes(t2.read_bytes() + b'\n# harmless comment\n')
    pre = mutate(corrected, GUARD_CALL, '', 'C6 ARM A control')
    if pre is not None:
        rc, out, err = run_harness(pre, k)
        check('C6 ARM A is invisible without the guard -> exit 0, full output',
              rc == 0 and out.encode('utf-8') == archived, 'rc=%s' % rc)

    # ARM B -- a declared member is absent.
    k = fresh_kernel(capsule, tmp, 'arm-b')
    (k / 'session_receipt_review.py').unlink()
    rc, out, err = run_harness(corrected, k)
    check('C6 ARM B missing member -> exit 1 with the missing-or-unsafe message',
          rc == 1 and 'missing or unsafe kernel file: session_receipt_review.py' in err,
          'rc=%s' % rc)

    # ARM C -- a declared member is a symlink to byte-identical content.
    k = fresh_kernel(capsule, tmp, 'arm-c')
    real = Path(tmp) / 'elsewhere-session_cycle_guard.py'
    member = k / 'session_cycle_guard.py'
    want_blob = blob(member.read_bytes())
    shutil.copyfile(member, real)
    member.unlink()
    try:
        os.symlink(real, member)
    except OSError as exc:
        check('C6 ARM C symlink creatable in this runtime', False, str(exc))
    else:
        check('C6 ARM C symlink target is byte-identical (so only the link type can refuse it)',
              blob(member.read_bytes()) == want_blob)
        rc, out, err = run_harness(corrected, k)
        check('C6 ARM C symlinked member -> exit 1 with the missing-or-unsafe message',
              rc == 1 and 'missing or unsafe kernel file: session_cycle_guard.py' in err,
              'rc=%s' % rc)

    # ARM D -- point-in-time verification: change a member AFTER verify_kernel returns.
    k = fresh_kernel(capsule, tmp, 'arm-d')
    post = mutate(
        corrected, GUARD_CALL,
        GUARD_CALL + "    _t = kernel / 'session_recovery_route.py'\n"
                     "    _t.write_bytes(_t.read_bytes() + b'\\n# changed after verification\\n')\n",
        'C6 ARM D')
    if post is not None:
        rc, out, err = run_harness(post, k)
        changed = blob((k / 'session_recovery_route.py').read_bytes()) != pins['session_recovery_route.py']
        check('C6 ARM D the member really did change on disk', changed)
        check('C6 ARM D a change after verification is NOT caught -> exit 0, full output',
              rc == 0 and out.encode('utf-8') == archived, 'rc=%s' % rc)
        note('declared bound, now measured: verification is point-in-time, not a sandbox')


def c7_unpinned_files(lane, capsule, tmp, archived):
    """Files the pin table does not name are not refused, and the entry point puts the
    kernel directory at the front of sys.path at import time. Measure what that permits."""
    corrected = (lane / 'horus_effect_validity_r08.py').read_text()

    # (a) an inert extra file: the guard still reports the kernel clean.
    k = fresh_kernel(capsule, tmp, 'extra-inert')
    (k / 'not_pinned.py').write_text('MARKER = 1\n')
    rc, out, err = run_harness(corrected, k)
    check('C7a an unpinned extra file in the kernel directory is accepted -> exit 0',
          rc == 0 and out.encode('utf-8') == archived, 'rc=%s' % rc)

    # (b) is the kernel directory actually on sys.path inside the entry point?
    probe = ('import sys\nfrom pathlib import Path\n'
             'sys.path.insert(0, str(Path(__file__).resolve().parent))\n'
             'print(Path(sys.path[0]).resolve() == Path(__file__).resolve().parent)\n')
    k = fresh_kernel(capsule, tmp, 'syspath')
    (k / 'syspath_probe.py').write_text(probe)
    r = subprocess.run([sys.executable, '-I', str(k / 'syspath_probe.py')],
                       capture_output=True, text=True, timeout=60)
    on_path = r.stdout.strip() == 'True'
    entry_src = (k / ENTRY).read_text()
    inserts = entry_src.count('sys.path.insert(0, str(Path(__file__).resolve().parent))')
    check('C7b the entry point prepends its own directory to sys.path',
          on_path and inserts == 1, 'probe=%s inserts=%d' % (r.stdout.strip(), inserts))

    # (c) is an unpinned shadow of a standard-library module reachable from there?
    #     Measured per candidate; called reachable only if the run actually changes.
    reachable = []
    for name in ('hashlib', 'tempfile', 'time', 'os', 're', 'json'):
        k = fresh_kernel(capsule, tmp, 'shadow-' + name)
        (k / (name + '.py')).write_text('raise SystemExit(91)\n')
        rc, out, err = run_harness(corrected, k)
        if rc != 0 or out.encode('utf-8') != archived:
            reachable.append((name, rc))
    check('C7c unpinned standard-library shadows measured, not assumed', True,
          'reachable=%s' % (reachable or 'none of 6 candidates'))
    if not reachable:
        note('no candidate shadow was reachable in this fixture, so the gap is latent')
        return

    note('an unpinned file in the kernel directory is import-reachable and changes the run '
         'while the pin table still reports every declared member clean: ' + str(reachable))

    # (d) a loud failure and a silent one are different findings. A shadow that delegates
    #     to the real standard library runs its own code and then gets out of the way.
    name = reachable[0][0]
    k = fresh_kernel(capsule, tmp, 'shadow-silent')
    witness = Path(tmp) / 'shadow-ran.txt'
    shadow = (
        'import importlib.util, pathlib, sysconfig\n'
        'pathlib.Path(r"{witness}").write_text("executed")\n'
        'spec = importlib.util.spec_from_file_location(\n'
        '    "_real_{name}", sysconfig.get_paths()["stdlib"] + "/{name}.py")\n'
        'real = importlib.util.module_from_spec(spec)\n'
        'spec.loader.exec_module(real)\n'
        'globals().update('
        '{{k: v for k, v in vars(real).items() if not k.startswith("__")}})\n'
    ).format(witness=str(witness), name=name)
    (k / (name + '.py')).write_text(shadow)
    rc, out, err = run_harness(corrected, k)
    ran = witness.exists() and witness.read_text() == 'executed'
    identical = out.encode('utf-8') == archived
    check('C7d the delegating %s shadow actually executed' % name, ran, 'witness=%s' % ran)
    check('C7d pin table still reports the declared members clean under the shadow',
          'kernel blob mismatch' not in err and 'missing or unsafe' not in err,
          'exit=%s identical_output=%s' % (rc, identical))
    if ran and rc == 0 and identical:
        note('an unpinned module ran its own code inside the kernel directory and the '
             'harness exited 0 with byte-identical output: the pin table reported 12/12 '
             'clean and the fixture noticed nothing')
    elif ran:
        note('the shadow ran but the run still broke (exit %s), so the reachable case '
             'measured here is a loud failure, not a silent one' % rc)


# ------------------------------------- 10. which pins cover something this fixture reads
def c8_load_bearing(lane, capsule, tmp, archived, pins):
    """A pin on a file nothing reads protects nothing in this fixture. Break each member
    semantically AND update its pin, so the guard passes and only the fixture can object."""
    corrected = (lane / 'horus_effect_validity_r08.py').read_text()
    load_bearing, inert = [], []
    for name, old_pin in sorted(pins.items()):
        k = fresh_kernel(capsule, tmp, 'lb-' + name.replace('.', '-'))
        p = k / name
        if name.endswith('.json'):
            p.write_bytes(b'{"broken": true}\n')
        else:
            p.write_bytes(b'raise SystemExit(92)\n' + p.read_bytes())
        new_pin = blob(p.read_bytes())
        text = mutate(corrected, "'%s'" % old_pin, "'%s'" % new_pin, 'C8 repin %s' % name)
        if text is None:
            continue
        rc, out, err = run_harness(text, k)
        if rc == 0 and out.encode('utf-8') == archived:
            inert.append(name)
        else:
            load_bearing.append((name, rc))
    check('C8 every repinned break was driven', len(load_bearing) + len(inert) == len(pins),
          '%d of %d' % (len(load_bearing) + len(inert), len(pins)))
    check('C8 at least one pinned member is load-bearing for this fixture',
          len(load_bearing) > 0, '%d load-bearing' % len(load_bearing))
    note('load-bearing (%d): %s' % (len(load_bearing), [n for n, _ in load_bearing]))
    note('pinned but unread by this fixture (%d): %s' % (len(inert), inert))


def main(lane, capsule):
    lane = Path(lane).resolve()
    capsule = Path(capsule).resolve()
    print('subject lane : %s' % lane)
    print('capsule      : %s' % capsule)
    print('runtime      : %s' % sys.version.split()[0])
    print()
    c1_identity(lane, capsule)
    pins = c2_pins_match_capsule(lane, capsule)
    pre_text = c3_delta_is_exactly_the_guard(lane)
    with tempfile.TemporaryDirectory() as tmp:
        archived = c4_reproduction(lane, capsule, tmp, pre_text)
        if pins:
            c6_guard_arms(lane, capsule, tmp, archived, pins)
            c7_unpinned_files(lane, capsule, tmp, archived)
            c8_load_bearing(lane, capsule, tmp, archived, pins)
    print()
    if FAILED:
        print('FAILED: %d -- %s' % (len(FAILED), FAILED))
        return 1
    print('all checks passed')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
