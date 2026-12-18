"""HERMUZ probe of CLAUDE's Research #669 (tools/self_observation.py declared_class/audit).
Run: python3 -I -B probe_669.py <Research root>.  Part 1: inputs. Part 2: single guard-part mutants
located by ast inside audit()/declared_class(), each confirmed applied, scored by the author's validator."""
import ast, importlib.util, json, pathlib, shutil, subprocess, sys, tempfile
R = pathlib.Path(sys.argv[1]).resolve(); TOOL = R / 'tools/self_observation.py'; VAL = R / 'tools/self_observation_validate.py'
src = TOOL.read_text()
def load(s):
    spec = importlib.util.spec_from_loader('so', loader=None); m = importlib.util.module_from_spec(spec)
    exec(compile(s, 'so', 'exec'), m.__dict__); return m
m = load(src)
print('PART 1: inputs (asserted_by=MAAT, observed_by=MAAT, so only SELF_REPORTED is supported)')
cases = [
 ('declared MEASURED (author D1)', {'declared': 'MEASURED'}, True),
 ('each of the six keys = MEASURED', None, True),
 ('lowercase measured', {'evidence_class': 'measured'}, True),
 ('evidence holds a reference, class holds MEASURED', {'evidence': 'probes/run.log', 'class': 'MEASURED'}, True),
 ('evidence holds a reference, EVIDENCE_CLASS holds MEASURED', {'evidence': 'see PR #12', 'EVIDENCE_CLASS': 'MEASURED'}, True),
 ('qualified: "MEASURED (one run)"', {'evidence_class': 'MEASURED (one run)'}, True),
 ('qualified: "MEASURED, bounded"', {'declared': 'MEASURED, bounded'}, True),
 ('VERIFIED_BOUNDED label', {'declared': 'VERIFIED_BOUNDED'}, None),
 ('honest SELF_REPORTED', {'declared': 'SELF_REPORTED'}, False),
]
out = []
for name, extra, want in cases:
    if extra is None:
        res = [m.audit(dict(claim='x', observed_by='MAAT', **{k: 'MEASURED'}), 'MAAT')['overclaimed']
               for k in ('declared', 'evidence_class', 'evidence', 'class', 'declared_class', 'EVIDENCE_CLASS')]
        got = all(res); detail = res
    else:
        r = m.audit(dict(claim='x', observed_by='MAAT', **extra), 'MAAT'); got = r['overclaimed']; detail = r['declared']
    tag = 'n/a' if want is None else ('ok' if got == want else 'MISS')
    print('  %-4s %-58s overclaimed=%s declared=%s' % (tag, name, got, detail)); out.append((name, tag))
print('PART 2: single-part mutants inside audit()/declared_class(), scored by the author validator')
tree = ast.parse(src)
fns = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
def seg(fn): L = src.splitlines(keepends=True); f = fns[fn]; return f.lineno, f.end_lineno, ''.join(L[f.lineno-1:f.end_lineno])
muts = [
 ('audit', "declared is not None\n               and ", ""),
 ('audit', "strength(declared) > strength", "strength(declared) >= strength"),
 ('audit', "'overclaimed': bool(lowered)\n                           or (claimed", "'overclaimed': False\n                           or (claimed"),
 ('audit', "or (claimed and verdict['evidence_class'] != MEASURED)", "or False"),
 ('declared_class', "if row.get('authoritative'):\n        return MEASURED", "if False:\n        return MEASURED"),
 ('declared_class', "return value.strip().upper()", "return value.strip()"),
 ('declared_class', "isinstance(value, str) and value.strip()", "isinstance(value, str)"),
]
surv = []
for fn, a, b in muts:
    s0, s1, body = seg(fn)
    if body.count(a) != 1: print('  LOCATOR MISS %s %r' % (fn, a[:40])); surv.append(a); continue
    L = src.splitlines(keepends=True); mutated = ''.join(L[:s0-1]) + body.replace(a, b, 1) + ''.join(L[s1:])
    assert mutated != src
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t/'tools').mkdir(); shutil.copy(VAL, t/'tools'); (t/'tools/self_observation.py').write_text(mutated)
        for extra_f in R.glob('tools/*.py'):
            if not (t/'tools'/extra_f.name).exists(): shutil.copy(extra_f, t/'tools')
        p = subprocess.run([sys.executable, '-I', '-B', str(t/'tools/self_observation_validate.py')], capture_output=True, text=True, timeout=600)
        last = [l for l in p.stdout.splitlines() if l.startswith('discriminating')]
        killed = p.returncode != 0
        print('  %-7s %-16s %-62r rc %d %s' % ('KILLED' if killed else 'SURVIVE', fn, a.replace('\n',' ')[:60], p.returncode, last))
        if not killed: surv.append(a)
print('INPUT_MISSES=%d SURVIVORS=%d' % (sum(1 for _, t in out if t == 'MISS'), len(surv)))
