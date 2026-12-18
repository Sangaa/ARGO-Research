"""Replay actual archived R18 row inputs, no synthetic sign functions.

Run python3 -I tests/claim_check_detection_r18_published.py PATH_TO_ARCHIVED_SOURCE.
The source is #187, merged Git blob 291dd8ac1850f6b4304171736560e3812973ea09.
Use its three published t=1 positive-control rows and its four explicit sign-
control row inputs per t=21..40. The external source fixes the region set and
row identities; direct binomial equality over every admissible k freezes
labels before archived root() is called. This is retrospective fixture replay,
not independent scientific validation or a new Singmaster closure. In particular,
positive coverage at t=1 does not transfer to t=21..40.
"""
import ast
import hashlib
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from claim_check_detection import Case, Plan, Requirement

if len(sys.argv) != 2:
    # THOTH c1054, after CLAUDE's tool test F 1.1: a missing argument is a refusal
    # (exit 2), not a traceback with exit 1, which looks like a fixture failure.
    print('UNVERIFIED: usage: python3 -I tests/claim_check_detection_r18_published.py PATH_TO_ARCHIVED_SOURCE')
    sys.exit(2)
raw = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(raw).hexdigest() != '9577fc7bb094fbfa1ff1c89e30b0b30d480460d44395087996ab5112cf6253c7':
    raise SystemExit('SOURCE MISMATCH')
# Select the literal published control rows, not detector outputs.
rows = [(1, n) for n in (15, 104, 714)] + [
    (t, n) for t in range(21, 41)
    for n in (3*t+2, 3*t+3, 4*t+5, 10*t+7)]
assert len(rows) == len(set(rows)) == 83
refs = {(t, n): tuple(k for k in range(1, (n-3*t)//2+1)
                     if comb(n, k) == comb(n-t, k+t)) for t, n in rows}
assert [refs[1, n] for n in (15, 104, 714)] == [(5,), (39,), (272,)]
# These are negative-arm requests in target regions; direct enumeration, not
# the archived detector or an assumed universal nonexistence claim, checks them.
assert all(not refs[t, n] for t, n in rows if t != 1)
cases = tuple(Case(str(t), f'{t}:{n}', bool(refs[t, n])) for t, n in rows)
req = (Requirement('1', 3, 0),) + tuple(Requirement(str(t), 0, 4) for t in range(21, 41))
plan = Plan(req, cases)
# Same actual inputs and labels; intentionally impossible positive requirement
# at t=21 is a design-error control, not new research data.
impossible = Plan(tuple(Requirement('21', 1, 4) if r.region == '21' else r for r in req), cases)
ns = {'calls': 0}
for node in ast.parse(raw).body:
    if isinstance(node, ast.FunctionDef) and node.name in {'diff', 'root'}:
        exec(compile(ast.Module(body=[node], type_ignores=[]), '<archived-r18>', 'exec'), ns)
obs = []
wrong_root = 0
for t, n in rows:
    got = ns['root'](n, t)
    obs.append((f'{t}:{n}', got is not None))
    wrong_root += int((got is not None and got not in refs[t, n]) or len(refs[t, n]) > 1)
for name, result, expected in (
    ('completed', plan.evaluate(obs), 'PASS_DECLARED_FIXTURES'),
    ('incomplete', plan.evaluate(obs[:-1]), 'INCOMPLETE_FIXTURES'),
    ('impossible', impossible.evaluate(obs), 'UNSATISFIABLE_PLAN'),
):
    sums = [sum(getattr(r, k) for r in result.regions) for k in ('tp', 'tn', 'fp', 'fn', 'missing')]
    print(name, result.status, 'TP/TN/FP/FN/missing', *sums)
    assert result.status == expected and result.exit_code == int(name != 'completed')
print('rows', len(rows), 'regions', len(req), 'exact root mismatches', wrong_root)
assert wrong_root == 0
print('published witness replay PASS; target t=21..40 negative arms only')
