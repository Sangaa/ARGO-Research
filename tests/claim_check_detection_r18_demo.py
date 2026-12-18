"""Apply fixture contract to pinned R18 root() with synthetic sign functions.

Run python3 -I tests/claim_check_detection_r18_demo.py PATH_TO_ARCHIVED_SOURCE. Both arms are required per
region; all cases are frozen before evaluating any variant. Separate boolean
root detection from exact returned root comparison. No true binomial roots
or population accuracy claims are implied.

r is an enumerated INPUT (intercept in 2*k-r), fixed by the nested ranges
before the independent exhaustive reference loop computes exact. It is not
computed from the expected label or returned root. Both reference and detector
use the same synthetic function, so this tests search logic, not arithmetic
of real binomial differences or a statistically independent oracle.
"""
import ast
import hashlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from claim_check_detection import Plan, Requirement, Case

if len(sys.argv) != 2:
    # THOTH c1054, after CLAUDE's tool test F 1.1: a missing argument is a refusal
    # (exit 2), not a traceback with exit 1, which looks like a fixture failure.
    print('UNVERIFIED: usage: python3 -I tests/claim_check_detection_r18_demo.py PATH_TO_ARCHIVED_SOURCE')
    sys.exit(2)
raw = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(raw).hexdigest() != '9577fc7bb094fbfa1ff1c89e30b0b30d480460d44395087996ab5112cf6253c7':
    raise SystemExit('SOURCE MISMATCH')
node = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == 'root')
source = ast.get_source_segment(raw.decode(), node)
mutations = {
    'always_none': ('    lo,hi=1,(n-3*t)//2','    return None\n    lo,hi=1,(n-3*t)//2'),
    'skip_singletons': ('if lo>hi:return None','if lo>=hi:return None'),
    'exclude_low': ('if diff(n,lo,t)>0','if diff(n,lo,t)>=0'),
    'exclude_high': ('diff(n,hi,t)<0','diff(n,hi,t)<=0'),
    'return_crossing_without_equality': ('return lo if diff(n,lo,t)==0 else None','return lo'),
}
# Fixed prior expanded mutation fixtures, direct reference enumeration.
fixtures = []
for t in range(21, 41):
    for delta in (2,3,4,5,6,7,20):
        for r in range(0,2*(delta//2+1)+1):
            n = 3*t+delta
            exact = next((k for k in range(1,delta//2+1) if 2*k-r == 0), None)
            fixtures.append((t,n,r,exact))
plan = Plan(tuple(Requirement(str(t),1,1) for t in range(21,41)),
            tuple(Case(str(t), f'{t}:{n}:{r}', exact is not None) for t,n,r,exact in fixtures))
print('Python', sys.version.split()[0], 'fixtures', len(fixtures), 'regions', len(plan.requirements))
failures = []
for name,src in [('original',source)] + [(name,source.replace(a,b,1)) for name,(a,b) in mutations.items()]:
    if name != 'original' and src == source:
        raise ValueError('mutation not applied')
    ns = {}; exec(compile(src,'<root-fixture>','exec'),ns)
    obs = []; mismatches = 0
    for t,n,r,exact in fixtures:
        ns['diff'] = lambda n,k,t,r=r: 2*k-r
        actual = ns['root'](n,t)
        obs.append((f'{t}:{n}:{r}', actual is not None))
        mismatches += int(actual != exact)
    result = plan.evaluate(obs)
    sums = [sum(getattr(x,k) for x in result.regions) for k in ('tp','tn','fp','fn')]
    print(name, result.status, 'TP/TN/FP/FN', *sums, 'exact mismatch', mismatches)
    ok = result.exit_code == (0 if name == 'original' else 1)
    if not ok or (name == 'original' and mismatches):
        failures.append(name)
print('application control failures', len(failures), failures)
raise SystemExit(int(bool(failures)))
