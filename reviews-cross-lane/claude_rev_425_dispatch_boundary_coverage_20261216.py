"""CLAUDE review certificate: are #425's recovery guards covered by its own suite?

Subject: tools/cognitive_runtime_pilot/ at #425 head
b905cdaa4ce2de328d2169be573dfd46da8714ed (ARGO, DRAFT).

#425 reports 17/17 passing and asks review to challenge the dispatch-boundary
contract. Rerunning 17/17 proves only that it runs. What is measured here is
whether each guard the six stated rules rest on is LOAD-BEARING and whether the
suite NOTICES when it is removed. Those are two different questions and this
certificate keeps them apart:

  FIRES   a mutation that should break the rule makes some test fail.
  SILENT  no test fails -- which alone proves nothing, because the mutation may
          have been inert. Every silent arm is therefore followed by a
          differential probe that must show the pristine code REJECTING an input
          the mutant ACCEPTS. Only then is the arm a coverage gap rather than a
          dead mutation.

No count of fired arms is typed in. A suite that grows more coverage must not
turn this certificate red, so the verdict rests on the partition being complete
and on every guard proving load-bearing -- not on a constant.

The subject lives on a branch. Until #425 merges this script has nothing to read,
and a verdict needs something to have been read, so it exits 2 UNVERIFIED rather
than PASS. Point it at a checkout with --dir.

    python3 -I reviews-cross-lane/claude_rev_425_dispatch_boundary_coverage_20261216.py --dir <path>
"""
import argparse, hashlib, importlib.util, shutil, subprocess, sys, tempfile
from pathlib import Path

HEAD = 'b905cdaa4ce2de328d2169be573dfd46da8714ed'
PINS = {
    'runtime.py':                   '35b17306be7e865a9b95f44c9eef21c43ca20029',
    'test_recovery.py':             '6a7cf74706bfd2ce2120f902e33c66a30d5e9d45',
    'R02_EFFECT_RECONCILIATION.md': '9f89eeb660f7704f12fa5133b5209c060926996b',
}

# label, rule it belongs to, anchor in runtime.py, replacement
ARMS = (
 ('A1 identity/request-digest binding', 4,
  "if observation['effect_id'] != effect_id or observation['request_sha256'] != request_sha256:",
  "if False:"),
 ('A2 authoritative flag required', 4,
  "if type(observation['authoritative']) is not bool or observation['authoritative'] is not True:",
  "if False:"),
 ('A3 outcome<->proof_type binding', 4,
  "if outcome not in expected_proof or observation['proof_type'] != expected_proof[outcome]:",
  "if outcome not in expected_proof:"),
 ('A4 dispatch boundary: PREPARED-only pre-dispatch marker', 5,
  "if phase == 'PREPARED' and task_state == 'RECONCILE' and observation is None:",
  "if phase in ('PREPARED','DISPATCHING') and task_state == 'RECONCILE' and observation is None:"),
 ('A5 effect tasks cannot close through complete()', 6,
  "            if effect:\n                raise ValueError('effect task must close through reconcile_effect')",
  "            if False:\n                raise ValueError('effect task must close through reconcile_effect')"),
 ('A6 awaiting-reconciliation state guard', 4,
  "if task_state != 'RECONCILE' or phase not in ('DISPATCHING','UNKNOWN'):",
  "if False:"),
 ('A7 observation schema exact-key check', 4,
  "if type(observation) is not dict or set(observation) != required:",
  "if False:"),
 ('A8 phase gate before another dispatch', 2,
  "if phase not in ('PREPARED','NOT_APPLIED_FINAL'):",
  "if False:"),
 ('A9 re-prepare may not change effect_id/request digest', 1,
  "if old[0] != effect_id or old[1] != request_sha256:",
  "if False:"),
)

FAILS = []


def fail(msg):
    FAILS.append(msg)
    print('   [FAIL] ' + msg)


def blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def copy_subject(src: Path, old=None, new=None) -> Path:
    d = Path(tempfile.mkdtemp(prefix='rev425_')) / 'p'
    shutil.copytree(src, d)
    if old is not None:
        f = d / 'runtime.py'
        txt = f.read_text(encoding='utf-8')
        if txt.count(old) != 1:
            return None                      # anchor moved; caller reports it
        f.write_text(txt.replace(old, new), encoding='utf-8')
        if f.read_text(encoding='utf-8') == txt:
            return None                      # inert: nothing changed on disk
    return d


def run_suite(d: Path):
    p = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover'],
                       cwd=d, capture_output=True, text=True, timeout=300)
    return p.returncode, p.stderr


def load_runtime(d: Path, tag: str):
    spec = importlib.util.spec_from_file_location('rt_' + tag, d / 'runtime.py')
    m = importlib.util.module_from_spec(spec)
    sys.modules['rt_' + tag] = m
    spec.loader.exec_module(m)
    return m


def reconciling(mod, db: Path):
    """A task genuinely in RECONCILE with its effect in DISPATCHING.

    The first draft of the A3 and A7 probes omitted the lease expiry, so both
    were refused by the awaiting-reconciliation guard BEFORE reaching the check
    under test, and both looked like dead mutations. That was the probe's defect,
    not the subject's. Recorded here because the shape recurs.
    """
    r = mod.Runtime(db)
    r.enqueue('t', 'builder', 'external', {'a': 1})
    r.claim('builder', 100, ttl=5)
    dg = r.prepare_effect('t', 'fx', {'a': 1})
    r.mark_effect_dispatching('t')
    r.close()
    r = mod.Runtime(db)
    r.claim('builder', 200)                  # lease expires -> RECONCILE
    assert r.status('t') == 'RECONCILE', r.status('t')
    assert r.inspect_effect('fx')['phase'] == 'DISPATCHING'
    return r, dg


def obs(effect_id, dg, outcome, proof, ev='e1', **extra):
    o = {'effect_id': effect_id, 'request_sha256': dg, 'outcome': outcome,
         'proof_type': proof, 'evidence_id': ev, 'authoritative': True}
    o.update(extra)
    return o


# Differential scenario per silent-capable arm: each must be REJECTED by the
# pristine subject and ACCEPTED by the mutant, or the arm proves nothing.
def sc_A3(mod, d, n):
    r, dg = reconciling(mod, d / ('a3_%s.sqlite' % n))
    out = r.reconcile_effect('fx', obs('fx', dg, 'APPLIED', 'FINAL_NON_ACCEPTANCE'))
    st = r.status('t'); r.close()
    return 'APPLIED carrying proof_type=FINAL_NON_ACCEPTANCE -> %s/%s' % (out, st)


def sc_A4(mod, d, n):
    db = d / ('a4_%s.sqlite' % n)
    r = mod.Runtime(db)
    r.enqueue('t', 'builder', 'external', {'amount': 17})
    r.claim('builder', 100, ttl=5)
    r.prepare_effect('t', 'fx', {'amount': 17})
    r.mark_effect_dispatching('t')           # the external call MAY have happened
    r.close()
    r = mod.Runtime(db)
    r.claim('builder', 200)
    assert r.inspect_effect('fx')['phase'] == 'DISPATCHING'
    out = r.reconcile_effect('fx', None)     # no adapter evidence of any kind
    st, ph = r.status('t'), r.inspect_effect('fx')['phase']
    r.close()
    return 'DISPATCHING released with NO observation -> %s/%s/phase=%s' % (out, st, ph)


def sc_A6(mod, d, n):
    r, dg = reconciling(mod, d / ('a6_%s.sqlite' % n))
    r.reconcile_effect('fx', obs('fx', dg, 'APPLIED', 'EFFECT_RECEIPT'))     # -> DONE
    out = r.reconcile_effect('fx', obs('fx', dg, 'NOT_APPLIED_FINAL',
                                       'FINAL_NON_ACCEPTANCE', 'e2'))
    st = r.status('t'); r.close()
    return 'a DONE effect re-opened to %s/%s by a later contradicting observation' % (out, st)


def sc_A7(mod, d, n):
    r, dg = reconciling(mod, d / ('a7_%s.sqlite' % n))
    out = r.reconcile_effect('fx', obs('fx', dg, 'APPLIED', 'EFFECT_RECEIPT',
                                       injected='extra'))
    st = r.status('t'); r.close()
    return 'observation with an undeclared extra key -> %s/%s' % (out, st)


def sc_A8(mod, d, n):
    r = mod.Runtime(d / ('a8_%s.sqlite' % n))
    r.enqueue('t', 'builder', 'external', {'a': 1})
    r.claim('builder', 100, ttl=5)
    r.prepare_effect('t', 'fx', {'a': 1})
    first = r.mark_effect_dispatching('t')
    second = r.mark_effect_dispatching('t')  # dispatch twice over one effect
    r.close()
    return 'second dispatch allowed while DISPATCHING: attempt %s -> %s' % (first[2], second[2])


SCEN = {'A1': None, 'A2': None, 'A5': None, 'A9': None,
        'A3': sc_A3, 'A4': sc_A4, 'A6': sc_A6, 'A7': sc_A7, 'A8': sc_A8}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', help='checkout of tools/cognitive_runtime_pilot at #425 head')
    args = ap.parse_args()

    if not args.dir:
        print('UNVERIFIED: --dir not given, so nothing was read. The subject is on')
        print('  branch argo/cognitive-runtime-local-pilot-20261216-r01 at %s.' % HEAD[:12])
        print('REV_425_COVERAGE=UNVERIFIED')
        return 2
    src = Path(args.dir).resolve()
    missing = [n for n in PINS if not (src / n).exists()]
    if missing:
        print('UNVERIFIED: named directory is missing %s' % ', '.join(sorted(missing)))
        print('REV_425_COVERAGE=UNVERIFIED')
        return 2

    print('1. SOURCE IDENTITY -- declared blobs against the bytes on disk')
    for name, pin in sorted(PINS.items()):
        got = blob_sha1(src / name)
        print('   %-30s %s' % (name, got))
        if got != pin:
            fail('%s is %s, #425 declares %s' % (name, got, pin))
    print()

    print('2. BASELINE -- the subject must be green before any arm is believed')
    base = copy_subject(src)
    rc, err = run_suite(base)
    ran = next((l for l in err.splitlines() if l.startswith('Ran ')), '?')
    print('   exit %d  %s' % (rc, ran))
    if rc != 0:
        fail('baseline is not green; no arm below can be interpreted')
        print('\nREV_425_COVERAGE=UNVERIFIED')
        return 2
    print()

    print('3. ARMS -- each on its own fixture tree, nothing in the subject touched')
    fired, silent = [], []
    for label, rule, old, new in ARMS:
        tag = label.split()[0]
        d = copy_subject(src, old, new)
        if d is None:
            fail('%s: anchor absent or mutation inert -- arm not applied' % tag)
            continue
        rc, err = run_suite(d)
        if rc != 0:
            names = sorted({l.split()[1] for l in err.splitlines()
                            if l.startswith(('FAIL:', 'ERROR:')) and len(l.split()) > 1})
            print('   %-52s rule %d  FIRES   (%s)' % (label, rule, ', '.join(names) or 'see stderr'))
            fired.append((tag, label, rule))
        else:
            print('   %-52s rule %d  SILENT' % (label, rule))
            silent.append((tag, label, rule, old, new))
    print()

    print('4. SILENT ARMS -- inertness ruled out before any is called a gap')
    gaps = []
    for tag, label, rule, old, new in silent:
        scen = SCEN.get(tag)
        if scen is None:
            fail('%s: silent and no differential probe defined for it' % tag)
            continue
        pris = copy_subject(src)
        mut = copy_subject(src, old, new)
        pm, mm = load_runtime(pris, tag + 'p'), load_runtime(mut, tag + 'm')
        try:
            got = scen(pm, pris, tag + 'p')
            fail('%s: the PRISTINE subject already accepts this input (%s) -- '
                 'the guard is not doing what the record claims' % (tag, got))
            continue
        except Exception as e:
            rejected = '%s: %s' % (type(e).__name__, e)
        try:
            accepted = scen(mm, mut, tag + 'm')
        except Exception as e:
            print('   %-6s mutation is INERT or unreachable: mutant also refuses '
                  '(%s: %s)' % (tag, type(e).__name__, e))
            continue
        print('   %-6s pristine REJECTS (%s)' % (tag, rejected))
        print('          mutant  ACCEPTS: %s' % accepted)
        print('          -> guard load-bearing, NOT inert, and no test covers it')
        gaps.append((tag, label, rule))
    print()

    covered = len(fired)
    total = len(ARMS)
    accounted = len(fired) + len(silent)
    if accounted != total:
        fail('partition incomplete: %d fired + %d silent != %d arms' %
             (len(fired), len(silent), total))
    if len(gaps) != len(silent):
        fail('%d of %d silent arms were not established as real gaps' %
             (len(silent) - len(gaps), len(silent)))

    print('RESULT -- derived, not typed')
    print('   guards probed:            %d' % total)
    print('   covered by the suite:     %d  (%s)' % (covered, ', '.join(t for t, _, _ in fired)))
    print('   load-bearing but untested:%d  (%s)' % (len(gaps), ', '.join(t for t, _, _ in gaps)))
    print('   rules left without cover: %s' % ', '.join(
        str(r) for r in sorted({r for _, _, r in gaps})))
    print()
    print('SCOPE: this bounds whether #425\'s own 17 tests would NOTICE each guard')
    print('  being removed. It does NOT claim any guard is wrong, does not measure')
    print('  the fake adapter against a real provider, does not authenticate the')
    print('  adapter, and says nothing about finality semantics or exactly-once.')
    print('LIMIT: the nine arms are the guards reachable by a single-line anchor in')
    print('  runtime.py. Guards expressed across several statements, and anything in')
    print('  the SQL schema, are outside this instrument.')
    if FAILS:
        print('REV_425_COVERAGE=FAIL (%d)' % len(FAILS))
        return 1
    print('REV_425_COVERAGE=PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
