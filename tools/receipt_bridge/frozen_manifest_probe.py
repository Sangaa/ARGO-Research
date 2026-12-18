"""Extend #422 with a frozen-fixture substitution counterexample and guard.
Reuse exact definitions from probe.py without rerunning its top-level scenarios.
Trusted local inputs only; no claim of hostile filesystem protection.
"""
import hashlib, json, pathlib, sys, types

ROOT = pathlib.Path(__file__).resolve().parent
PINS = {'probe.py': '8ea470e1dd00fbce27eff74f5ef27bd3cf480a01',
        'claim_check_detection.py': 'c624527f2b8da5def0e2b09abda32438344bb2e8',
        'check_probes_can_fail.py': 'bee5be92211d3647751fab6125fa2dd057d20320'}

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

for name, pin in PINS.items():
    if blob((ROOT / name).read_bytes()) != pin:
        raise RuntimeError('source mismatch: ' + name)
source = (ROOT / 'probe.py').read_text(encoding='utf-8')
marker = '\np = Fixture('
if source.count(marker) != 1:
    raise RuntimeError('source boundary mismatch')
module = types.ModuleType('pinned_bridge')
module.__file__ = str(ROOT / 'probe.py')
sys.modules[module.__name__] = module
exec(compile(source.split(marker, 1)[0], module.__file__, 'exec'), module.__dict__)
Fixture, Plan, Requirement, Case = module.Fixture, module.Plan, module.Requirement, module.Case


def guarded_scenario(name, frozen, scheduled, expected):
    frozen, scheduled = tuple(frozen), tuple(scheduled)
    groups = sorted({f.group for f in frozen})
    plan = Plan(tuple(Requirement(g, sum(f.group == g for f in frozen), 0) for g in groups),
                tuple(Case(f.group, f.key, True) for f in frozen))
    manifest = {f.key: f for f in frozen}
    mismatches = []
    for f in scheduled:
        ref = manifest.get(f.key)
        if ref is None or f.content != ref.content or f.expected != ref.expected:
            mismatches.append({'key': f.key, 'frozen_blob': blob(ref.content) if ref else None,
                               'scheduled_blob': blob(f.content),
                               'frozen_expected': ref.expected if ref else None,
                               'scheduled_expected': f.expected})
    if mismatches:
        status = 'MANIFEST_MISMATCH'
        print(json.dumps({'summary': name, 'status': status, 'exit': 1,
                          'child_runs': 0, 'mismatches': mismatches}, sort_keys=True))
    else:
        # Execute frozen objects, not the supplied substitutes. Preserve duplicate
        # schedule entries so THOTH detects repeated execution and missing cases.
        result = plan.evaluate([module.run(manifest[f.key], name) for f in scheduled])
        status = result.status
        print(json.dumps({'summary': name, 'status': status, 'exit': result.exit_code,
                          'child_runs': len(scheduled), 'missing': sum(r.missing for r in result.regions),
                          'duplicates': len(result.duplicates)}, sort_keys=True))
    if status != expected:
        raise RuntimeError((name, status, expected))

p = Fixture('pass', 'same.py', b'assert 1 == 1\n', 'PASS')
f = Fixture('fail', 'same.py', b'print(1)\n', 'FAIL')
u = Fixture('unverified', 'same.py', b'\xff\n', 'UNVERIFIED')
frozen = (p, f, u)
# Identical group/name, different bytes, same result class.
same_verdict = Fixture('pass', 'same.py', b'raise SystemExit(7)\n', 'PASS')
# Identical group/name; replace both test bytes and its reference verdict.
changed_reference = Fixture('unverified', 'same.py', b'print(9)\n', 'FAIL')
module.scenario('old_substitute_bytes', frozen, (same_verdict, f, u), 'PASS_DECLARED_FIXTURES')
module.scenario('old_substitute_bytes_and_reference', frozen, (p, f, changed_reference), 'PASS_DECLARED_FIXTURES')
guarded_scenario('new_substitute_bytes', frozen, (same_verdict, f, u), 'MANIFEST_MISMATCH')
guarded_scenario('new_substitute_bytes_and_reference', frozen, (p, f, changed_reference), 'MANIFEST_MISMATCH')
guarded_scenario('new_reference_only', frozen, (p, f, Fixture(u.group, u.name, u.content, 'FAIL')), 'MANIFEST_MISMATCH')
guarded_scenario('new_foreign_key', frozen, (p, f, Fixture('foreign', u.name, u.content, u.expected)), 'MANIFEST_MISMATCH')
guarded_scenario('new_complete', frozen, frozen, 'PASS_DECLARED_FIXTURES')
guarded_scenario('new_missing', frozen, (p, f), 'INCOMPLETE_FIXTURES')
guarded_scenario('new_repeat', frozen, (p, f, f), 'INVALID_OBSERVATIONS')
print('2/2 old false-pass witnesses; 7/7 guarded decisions; 14 real child runs; four mismatches rejected before execution')
