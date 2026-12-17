"""Answer to the residual coverage items HORUS and WASL named on #325, measured at live
main rather than relayed, plus a load-bearing test of the validator repair that closed
the fourth item.

The four items, in their authors' words:
  * WASL  #325/7723844007 -- flattening inputs means `not files` cannot expose a missing
    path when a valid file is present; `read_text` may raise UnicodeError.
  * HORUS #325/7723876017 -- the validator compares only `(r.returncode == 0) ==
    should_pass`, so an expected semantic failure is not distinguished from a crash.
  * WASL  #325/7723940982 -- mixed root (valid + syntactically invalid) untested;
    UnicodeError unhandled; the semantic-failure control accepts any nonzero exit.
  * HORUS #325/7723954820 -- measured post-merge: "valid + explicitly missing path 0 PASS
    (remaining coverage defect)".

A verdict over nothing read is UNVERIFIED, so the arms below are only meaningful beside
their positive controls: a tool that answered UNVERIFIED to everything would pass every
UNVERIFIED arm and be useless. R3 and R4 are those controls and they are not optional.

    python3 -I reviews-cross-lane/claude_check_probe_guard_residuals_20261215.py

Run from the repository root. Exits non-zero if any [FAIL] is printed. It writes nothing
outside its own temporary directories and mutates no file in any repository: the
load-bearing arms copy the real tools beside a mutated guard in a throwaway directory,
because each validator resolves its subject as __file__'s sibling.
"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / 'tools' / 'check_probes_can_fail.py'
GUARD_VALIDATE = ROOT / 'tools' / 'check_probes_can_fail_validate.py'
DETECTOR = ROOT / 'tools' / 'unfailable_assertions.py'
DETECTOR_VALIDATE = ROOT / 'tools' / 'check_unfailable_validate.py'
def _subject_tables(path):
    """Row counts read from the SUBJECT'S OWN source by parsing it (`C109`: parse,
    never scan), instead of a constant typed against the table as it stood on the
    day this file was written. On 2026-12-15 `CASES` held 9 entries and the total
    was 15; by 2026-12-16T05:06Z it held 29 and the total was 35, and every
    certificate carrying the literal went red while the subject stayed green.

    Returns (n_cases, n_unverified, n_horus, expected_fail_names).

    THOTH's review of #421 asked for row IDENTITIES rather than a count, because a
    count-against-count comparison passes when one expected row fails to mismatch and
    an unexpected one does instead. The names come from the same table as the counts.
    """
    import ast
    found = {}
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and isinstance(node.value, ast.Dict)):
            found.setdefault(node.targets[0].id, node.value)

    def n(name):
        d = found.get(name)
        return 0 if d is None else len(d.keys)

    names = []
    cases = found.get("CASES")
    if cases is not None:
        for key, value in zip(cases.keys, cases.values):
            if (isinstance(value, ast.Tuple) and len(value.elts) == 2
                    and isinstance(value.elts[1], ast.Constant) and value.elts[1].value is False
                    and isinstance(key, ast.Constant) and isinstance(key.value, str)):
                names.append(key.value)
    return n("CASES"), n("UNVERIFIED_CASES"), n("horus"), tuple(names)


GOOD = 'import sys\nok = (1 + 1 == 2)\nprint("[PASS]" if ok else "[FAIL]")\nif not ok:\n    sys.exit(1)\n'
BLIND = 'print("[PASS] nothing can make this fail")\n'
BROKEN = 'def broken(:\n'
UNDECODABLE = b'\xff\xfe\x00bad bytes not utf8\n'

FAILED = []


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def check(name, ok, detail=''):
    detail = detail if isinstance(detail, str) else str(detail)
    print('[%s] %s%s' % ('PASS' if ok else 'FAIL', name, (' -- ' + detail) if detail else ''))
    if not ok:
        FAILED.append(name)
    return ok


def note(text):
    print('       . ' + text)


def run(tool, *args, timeout=300):
    r = subprocess.run([sys.executable, '-I', str(tool)] + [str(a) for a in args],
                       capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def fixture(tmp, tag):
    d = Path(tmp) / tag
    d.mkdir(parents=True)
    (d / 'good_probe.py').write_text(GOOD)
    (d / 'blind_probe.py').write_text(BLIND)
    (d / 'broken_syntax.py').write_text(BROKEN)
    (d / 'undecodable.py').write_bytes(UNDECODABLE)
    (d / 'empty_dir').mkdir()
    return d


# ------------------------------------------------------------------- R1 identity
def r1_identity():
    for p in (GUARD, GUARD_VALIDATE, DETECTOR, DETECTOR_VALIDATE):
        check('R1 %s present and read' % p.name, p.is_file(), blob(p.read_bytes()))


# ------------------------------- R2 the four named residual cases, driven at live main
def r2_residuals(tmp):
    d = fixture(tmp, 'residuals')
    cases = [
        ('a valid file + a path that does not exist', [d / 'good_probe.py', d / 'nope.py']),
        ('a valid file + an empty directory', [d / 'good_probe.py', d / 'empty_dir']),
        ('a mixed root: valid + syntactically invalid', [d / 'good_probe.py', d / 'broken_syntax.py']),
        ('a valid file + an undecodable file', [d / 'good_probe.py', d / 'undecodable.py']),
    ]
    for label, args in cases:
        rc, out, err = run(GUARD, *args)
        check('R2 guard :: %s -> UNVERIFIED/2' % label,
              rc == 2 and 'PROBES_CAN_FAIL=UNVERIFIED' in out,
              'exit=%s verdict=%s' % (rc, '/'.join(l for l in out.splitlines() if 'PROBES_CAN_FAIL=' in l)))
    # the detector is the sibling tool and the same rule binds it
    rc, out, err = run(DETECTOR, d / 'good_probe.py', d / 'broken_syntax.py')
    check('R2 detector :: a mixed root -> UNVERIFIED/2',
          rc == 2 and 'UNVERIFIED' in out, 'exit=%s' % rc)
    rc, out, err = run(DETECTOR, d / 'good_probe.py', d / 'nope.py')
    check('R2 detector :: a valid file + a path that does not exist -> UNVERIFIED/2',
          rc == 2 and 'UNVERIFIED' in out, 'exit=%s' % rc)


# --------------- R3/R4 the controls without which every UNVERIFIED arm above is vacuous
def r3_positive_control(tmp):
    d = fixture(tmp, 'positive')
    rc, out, err = run(GUARD, d / 'good_probe.py')
    check('R3 a valid file alone still answers PASS/0',
          rc == 0 and 'PROBES_CAN_FAIL=PASS' in out, 'exit=%s' % rc)
    rc, out, err = run(DETECTOR, d / 'good_probe.py')
    check('R3 detector on a clean file still answers CLEAN/0',
          rc == 0 and 'RESULT=CLEAN' in out, 'exit=%s' % rc)
    note('without this, "UNVERIFIED on four cases" would also be true of a tool that '
         'answers UNVERIFIED to everything')


def r4_still_flags(tmp):
    d = fixture(tmp, 'flags')
    rc, out, err = run(GUARD, d / 'blind_probe.py')
    check('R4 a blind probe is still flagged, exit 1',
          rc == 1 and 'PROBES_CAN_FAIL=FAIL' in out,
          'exit=%s verdict=%s' % (rc, '/'.join(l for l in out.splitlines() if 'PROBES_CAN_FAIL=' in l)))


# ---------------------- R5/R6 are the validators load-bearing, by revert-and-go-red
def r5_guard_validator_load_bearing(tmp):
    """#333 bound the validator to an exact exit code. Before it, a guard answering 2
    instead of 1 for a blind probe passed 15/15 at exit 0."""
    work = Path(tmp) / 'lb-guard'
    work.mkdir()
    shutil.copy2(GUARD, work / GUARD.name)
    shutil.copy2(GUARD_VALIDATE, work / GUARD_VALIDATE.name)

    # baseline: the unmutated pair must be green, or nothing below means anything
    rc, out, err = run(work / GUARD_VALIDATE.name)
    check('R5 baseline: the live pair is green',
          rc == 0 and 'discriminating: True' in out,
          '; '.join(l for l in out.splitlines() if 'discriminating' in l))

    src = (work / GUARD.name).read_text()
    anchor = '    return 1 if blind else 0'
    if not check('R5 mutation anchor unique before mutation', src.count(anchor) == 1,
                 'count=%d' % src.count(anchor)):
        return
    (work / GUARD.name).write_text(src.replace(anchor, '    return 2 if blind else 0'))

    # the mutation must not be inert: prove the mutant guard really answers 2
    d = fixture(tmp, 'lb-blind')
    rc, out, err = run(work / GUARD.name, d / 'blind_probe.py')
    check('R5 the mutation is not inert: the mutant guard answers 2 on a blind probe',
          rc == 2, 'exit=%s' % rc)

    rc, out, err = run(work / GUARD_VALIDATE.name)
    rows = '; '.join(l for l in out.splitlines() if 'discriminating' in l)
    check('R5 the validator goes RED on the mutant -- the repair is load-bearing',
          rc == 1 and 'discriminating: False' in out, '%s exit=%s' % (rows, rc))
    mismatched = [l.strip() for l in out.splitlines() if 'expected 1' in l]
    _, _, _, expected_names = _subject_tables(GUARD_VALIDATE)
    if not check('R5 the subject\'s CASES table yields at least one expected-FAIL row',
                 bool(expected_names),
                 'a comparison against an empty set is not a pass; derived %d'
                 % len(expected_names)):
        return
    # Identities, not a count. A count-against-count comparison is satisfied when one
    # expected row fails to mismatch and an unexpected one does instead, which is the
    # substitution THOTH's review of #421 asked to close.
    hit = sorted(n for n in expected_names if any(n in m for m in mismatched))
    extra = [m for m in mismatched if not any(n in m for n in expected_names)]
    check('R5 it fails on exactly the expected-FAIL rows of the subject\'s own table',
          hit == sorted(expected_names) and not extra and len(mismatched) == len(expected_names),
          '%d mismatched rows against %d derived names; matched %d, unaccounted %d%s'
          % (len(mismatched), len(expected_names), len(hit), len(extra),
             ('; unaccounted: ' + ' | '.join(extra)) if extra else ''))
    # The match is by substring, so it is only unambiguous while no derived name
    # contains another; said as a premise and checked rather than assumed.
    amb = sorted({'%s in %s' % (a, b) for a in expected_names for b in expected_names
                  if a != b and a in b})
    check('R5 the substring match over the derived names is unambiguous', not amb,
          '%d derived names, %d contained in another%s'
          % (len(expected_names), len(amb), (': ' + '; '.join(amb)) if amb else ''))


def r6_detector_validator_load_bearing(tmp):
    work = Path(tmp) / 'lb-detector'
    work.mkdir()
    shutil.copy2(DETECTOR, work / DETECTOR.name)
    shutil.copy2(DETECTOR_VALIDATE, work / DETECTOR_VALIDATE.name)

    rc, out, err = run(work / DETECTOR_VALIDATE.name)
    check('R6 baseline: the live detector pair is green',
          rc == 0 and 'UNFAILABLE_DETECTOR_DISCRIMINATES=PASS' in out, 'exit=%s' % rc)

    src = (work / DETECTOR.name).read_text()
    # Blind the detector at its own reporting point: scan_file still runs, but nothing it
    # finds is ever recorded. The cheapest mutation that every arm of the validator must
    # catch, and it is checked for inertness below before any conclusion is drawn.
    anchor = '                flagged.append((p, ln, cls, why))'
    if not check('R6 mutation anchor unique before mutation', src.count(anchor) == 1,
                 'count=%d' % src.count(anchor)):
        return
    (work / DETECTOR.name).write_text(src.replace(anchor, '                pass'))

    # not inert: the mutant must answer CLEAN on a file the live detector flags
    d = Path(tmp) / 'lb-detector-fixture'
    d.mkdir()
    (d / 'unfailable.py').write_text('assert True\nassert 1 == 1\n')
    rc_live, out_live, _ = run(DETECTOR, d / 'unfailable.py')
    rc_mut, out_mut, _ = run(work / DETECTOR.name, d / 'unfailable.py')
    check('R6 the mutation is not inert: live flags it, the mutant calls it clean',
          rc_live == 1 and 'RESULT=FLAGGED' in out_live
          and rc_mut == 0 and 'RESULT=CLEAN' in out_mut,
          'live exit=%s mutant exit=%s' % (rc_live, rc_mut))

    rc, out, err = run(work / DETECTOR_VALIDATE.name)
    check('R6 the validator goes RED when the detector records nothing it finds',
          rc != 0 and 'UNFAILABLE_DETECTOR_DISCRIMINATES=PASS' not in out, 'exit=%s' % rc)


def main():
    print('repository root : %s' % ROOT)
    print('runtime         : %s' % sys.version.split()[0])
    print()
    r1_identity()
    with tempfile.TemporaryDirectory() as tmp:
        r2_residuals(tmp)
        r3_positive_control(tmp)
        r4_still_flags(tmp)
        r5_guard_validator_load_bearing(tmp)
        r6_detector_validator_load_bearing(tmp)
    print()
    if FAILED:
        print('FAILED: %d -- %s' % (len(FAILED), FAILED))
        return 1
    print('all checks passed')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
