"""Reaching inputs for three survivors of receipt_guard_parts_probe.py: original must
raise ValueError, the part-removed mutant must NOT raise (so the survivor is a real gap,
not an unreachable line). Run: python3 -I -B receipt_reaching_inputs.py <Research>"""
import ast, copy, json, pathlib, shutil, subprocess, sys, tempfile
R = pathlib.Path(sys.argv[1]).resolve()
D = R / 'experience-r05-receipt-delta'
orig = (D / 'library_search_receipt.py').read_text()
tree = ast.parse(orig)
def mut(lineno, part, also=None):
    t = copy.deepcopy(tree)
    if also:   # pair mutant: remove a second part too (redundancy check, HERMUZ card)
        f2 = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name == 'search_receipt'][0]
        for n in ast.walk(f2):
            if isinstance(n, ast.If) and n.lineno == also[0]:
                n.test.values[also[1]] = ast.Constant(False)
    f = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name == 'search_receipt'][0]
    for n in ast.walk(f):
        if isinstance(n, ast.If) and n.lineno == lineno:
            if part is None: n.test = ast.Constant(False)
            else: n.test.values[part] = ast.Constant(False)
            return ast.unparse(t)
CASE = r'''
import json, shutil, sys, pathlib, library_search_receipt as L
src = pathlib.Path(sys.argv[1]); kind = sys.argv[2]
HIT = 'a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201'
if kind == 'search_bytes':
    p = src / 'tools/search.py'; p.write_bytes(p.read_bytes() + b'\n# appended\n')
elif kind == 'card_bytes':
    p = src / 'cards' / (HIT + '.json'); c = json.loads(p.read_bytes()); c['status'] = 'VERIFIED_BOUNDED'; c['title'] += ' (edited)'
    p.write_bytes(json.dumps(c, ensure_ascii=False, indent=2).encode() + b'\n')
elif kind == 'card_id':
    p = src / 'cards' / (HIT + '.json'); c = json.loads(p.read_bytes()); c['id'] = 'some-other-card'
    raw = json.dumps(c, ensure_ascii=False, indent=2).encode() + b'\n'; p.write_bytes(raw); L.CARD_BLOBS[HIT] = L.git_blob(raw)
try:
    r = L.search_receipt('truthiness coercion guard', HIT, source=src)
    print('NO_RAISE decision=%s scope=%s rev=%s' % (r['decision'], r['corpus_scope'], r['library_revision']))
except ValueError as e:
    print('RAISED', e)
'''
def run(src_text, kind):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / 'r'; shutil.copytree(R / 'experience-r05', d)
        (d / 'library_search_receipt.py').write_text(src_text); (d / 'case.py').write_text(CASE)
        w = pathlib.Path(t) / 'w'; shutil.copytree(d / 'witness/thoth_full_search_witness', w)
        p = subprocess.run([sys.executable, '-B', 'case.py', str(w), kind], capture_output=True, text=True, cwd=d)
        return (p.stdout.strip() or p.stderr.strip().splitlines()[-1])
ok = True
for kind, ln, part, also, want in [('search_bytes', 38, None, None, 'NO_RAISE'), ('card_bytes', 51, 0, None, 'NO_RAISE'),
                                   ('card_id', 51, 1, None, 'RAISED search result not bound'),   # backed by L66 part 0
                                   ('card_id', 51, 1, (66, 0), 'KeyError')]:   # the pair: a third layer (manifest lookup) still stops it, by crash
    a, b = run(orig, kind), run(mut(ln, part, also), kind)
    good = a.startswith('RAISED') and b.startswith(want)
    ok &= good
    print('%-13s original: %-38s | mutant L%d part %s%s: %s  %s' % (kind, a, ln, part, ' + L66 part 0' if also else '', b, 'AS_EXPECTED' if good else 'UNEXPECTED'))
print('RESULT=%s' % ('AS_EXPECTED' if ok else 'UNEXPECTED'))
