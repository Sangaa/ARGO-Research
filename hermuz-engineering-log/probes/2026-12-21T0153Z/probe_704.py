"""HERMUZ probe of ARGO's receipt r6 (Research #704, head 61a359cb). Mutations are located by AST inside
matched_query_words(), each confirmed to change the AST. Then semantic queries on the r6 fixture card."""
import ast, json, shutil, subprocess, sys, tempfile, re
from pathlib import Path
SUBJ = Path(sys.argv[1]).resolve()
SRC = (SUBJ/'experience-r05-receipt-delta/library_search_receipt.py').read_text()
FN = 'matched_query_words'
def fn_segment(src):
    t = ast.parse(src)
    f = [n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == FN]
    assert len(f) == 1
    lines = src.splitlines(keepends=True)
    s, e = f[0].lineno-1, f[0].end_lineno
    return ''.join(lines[:s]), ''.join(lines[s:e]), ''.join(lines[e:])
def mutate(a, b):
    pre, seg, post = fn_segment(SRC)
    assert seg.count(a) == 1, (a, seg.count(a))
    out = pre + seg.replace(a, b) + post
    assert ast.dump(ast.parse(out)) != ast.dump(ast.parse(SRC)), 'mutation did not change AST'
    return out
ARMS = {
 'M0 baseline': None,
 'M1 surface = all layers (expand query first)': ('surface = [l for l in layers if l not in ("article", "alias")]', 'surface = list(layers)'),
 'M2 forms without & hit': ('forms = tokens(word, layers) & hit', 'forms = tokens(word, layers)'),
 'M3 no skip of unmatched word': ('if not forms:\n            continue', 'if False:\n            continue'),
 'M4 merge words but not forms': ('merged[1] |= g[1]', 'pass'),
 'M5 representative max not min': ('min(g[0])', 'max(g[0])'),
 'M6 no folding (A8 equivalent)': ('joined = [g for g in groups if g[1] & forms]', 'joined = []'),
}
def run(src):
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)/'r'; shutil.copytree(SUBJ/'experience-r05', w)
        shutil.copy(SUBJ/'experience-r05-receipt-delta/test_receipt_contract.py', w)
        (w/'library_search_receipt.py').write_text(src)
        p = subprocess.run([sys.executable,'-I','-B','-m','unittest','discover'], cwd=w, capture_output=True, text=True)
        out = p.stdout + p.stderr
        ran = re.search(r'Ran (\d+) test', out); ran = int(ran.group(1)) if ran else None
        red = sorted(set(re.findall(r'^(?:FAIL|ERROR): (\w+)', out, re.M)))
        return p.returncode, ran, red
res = {}
for name, pair in ARMS.items():
    src = SRC if pair is None else mutate(*pair)
    rc, ran, red = run(src)
    res[name] = dict(rc=rc, ran=ran, red=red, verdict=('GREEN' if rc == 0 else 'KILLED'))
    print(json.dumps({name: res[name]}, ensure_ascii=False), flush=True)
