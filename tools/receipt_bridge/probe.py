"""Bounded real-process bridge: CLAUDE checker -> scoped THOTH fixture plan."""
import hashlib, json, pathlib, re, subprocess, sys, tempfile
from dataclasses import dataclass

ROOT = pathlib.Path(__file__).resolve().parent
PINS = {'claim_check_detection.py': 'c624527f2b8da5def0e2b09abda32438344bb2e8',
        'check_probes_can_fail.py': 'bee5be92211d3647751fab6125fa2dd057d20320'}

def git_blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

for name, pin in PINS.items():
    if git_blob((ROOT / name).read_bytes()) != pin:
        raise RuntimeError('source mismatch: ' + name)
sys.path.insert(0, str(ROOT))
from claim_check_detection import Plan, Requirement, Case

@dataclass(frozen=True)
class Fixture:
    group: str
    name: str
    content: bytes
    expected: str
    @property
    def key(self):
        return json.dumps([self.group, self.name], ensure_ascii=True, separators=(',', ':'))


def classify(rc, stdout, stderr):
    # Exact single verdict line AND exact exit code; no substring acceptance.
    if stderr:
        return None
    lines = [l for l in stdout.splitlines() if l.startswith(b'PROBES_CAN_FAIL=')]
    if len(lines) != 1:
        return None
    line = lines[0]
    if rc == 0 and line == b'PROBES_CAN_FAIL=PASS':
        return 'PASS'
    if rc == 1 and re.fullmatch(rb'PROBES_CAN_FAIL=FAIL \([1-9][0-9]*\)', line):
        return 'FAIL'
    if rc == 2 and line == b'PROBES_CAN_FAIL=UNVERIFIED':
        return 'UNVERIFIED'
    return None


def run(f, scenario):
    with tempfile.TemporaryDirectory() as d:
        target = pathlib.Path(d) / f.name
        target.write_bytes(f.content)
        cmd = [sys.executable, '-I', '-B', str(ROOT / 'check_probes_can_fail.py'), f.name]
        r = subprocess.run(cmd, cwd=d, capture_output=True, timeout=5)
        if target.read_bytes() != f.content or git_blob((ROOT / 'check_probes_can_fail.py').read_bytes()) != PINS['check_probes_can_fail.py']:
            raise RuntimeError('source changed')
    observed = classify(r.returncode, r.stdout, r.stderr)
    print(json.dumps({'scenario':scenario, 'key':f.key, 'input_blob':git_blob(f.content),
        'expected':f.expected, 'rc':r.returncode, 'observed':observed,
        'stdout':r.stdout.decode('utf-8'), 'stderr':r.stderr.decode('utf-8')}, sort_keys=True))
    # Receipt is created only after the actual subprocess returns.
    return (f.key, observed == f.expected)


def scenario(name, frozen, executed, expected):
    groups = sorted({f.group for f in frozen})
    plan = Plan(tuple(Requirement(g, sum(f.group == g for f in frozen), 0) for g in groups),
                tuple(Case(f.group, f.key, True) for f in frozen))
    result = plan.evaluate([run(f, name) for f in executed])
    if result.status != expected:
        raise RuntimeError((name, result.status, expected))
    print(json.dumps({'summary': name, 'status': result.status, 'exit': result.exit_code,
        'missing':sum(r.missing for r in result.regions), 'duplicates':len(result.duplicates),
        'unexpected':len(result.unexpected), 'mismatch':sum(r.fn for r in result.regions)}, sort_keys=True))

p = Fixture('pass', 'same.py', b'assert 1 == 1\n', 'PASS')
f = Fixture('fail', 'same.py', b'print(1)\n', 'FAIL')
u = Fixture('unverified', 'same.py', b'\xff\n', 'UNVERIFIED')
all_cases = (p, f, u)
scenario('complete', all_cases, all_cases, 'PASS_DECLARED_FIXTURES')
scenario('missing_group', all_cases, (p, f), 'INCOMPLETE_FIXTURES')
scenario('repeat_wrong_group', all_cases, (p, f, f), 'INVALID_OBSERVATIONS')
# Incorrect reference frozen before run, not a changed receipt or a forged child output.
wrong = Fixture('unverified', 'same.py', b'\xff\n', 'FAIL')
scenario('wrong_reference', (p, f, wrong), (p, f, wrong), 'FAIL_FIXTURES')
# Parser-only negative controls are explicitly synthetic, not child receipts.
for rc, out, err in [(0,b'PROBES_CAN_FAIL=FAIL (1)\n',b''), (1,b'prefix PROBES_CAN_FAIL=FAIL (1)\n',b''),
                     (0,b'PROBES_CAN_FAIL=PASS\nPROBES_CAN_FAIL=UNVERIFIED\n',b''),
                     (0,b'PROBES_CAN_FAIL=PASS\n',b'error'), (2,b'PROBES_CAN_FAIL=FAIL (1)\n',b'')]:
    if classify(rc,out,err) is not None:
        raise RuntimeError('bad parser control accepted')
print('4/4 scenario decisions; 11 real child runs; 5/5 synthetic parser refusals')
