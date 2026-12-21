"""HERMUZ post-merge probe of ARGO receipt r7 tie fields (Research #717, merge e2d2db0c).
SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle).
Usage: python3 -I probe_r7_tie.py <research_root> [extra_test_file]
Each mutant removes ONE part of a tie-field computation inside search_receipt() (located by ast),
checks the file actually changed, and runs the 57-test suite in a fresh copy like ARGO's validator."""
import ast, re, shutil, subprocess, sys, tempfile
from pathlib import Path
R = Path(sys.argv[1]).resolve()
EXTRA = [Path(a).resolve() for a in sys.argv[2:]]
N = 57 + (2 if EXTRA else 0)
SRC = (R/'experience-r05-receipt-delta/library_search_receipt.py').read_text()
tree = ast.parse(SRC)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'search_receipt')
lines = SRC.splitlines(keepends=True)
start = sum(len(l) for l in lines[:fn.lineno-1]); end = sum(len(l) for l in lines[:fn.end_lineno])
BODY = SRC[start:end]
MUT = {
 'M0 neutral (same AST)': ('rows = rows[:LIMIT]', 'rows = (rows[:LIMIT])'),
 'M1 next_score = own score': ('r["next_score"] = rows[i+1]["score"] if', 'r["next_score"] = r["score"] if'),
 'M2 edge_tie compares rows[0]': ('rows[-1]["score"] == beyond["score"]', 'rows[0]["score"] == beyond["score"]'),
 'M3 entered_on_tie drops score==beyond': ('edge_tie and selected["score"] == beyond["score"]', 'edge_tie'),
 'M4 entered_on_tie drops edge_tie': ('bool(selected) and edge_tie and selected["score"]', 'bool(selected) and beyond is not None and selected["score"]'),
 'M5 cut_on_tie drops edge_tie': ('"requested_cut_on_tie":edge_tie and beyond["id"] == requested', '"requested_cut_on_tie":beyond is not None and beyond["id"] == requested'),
 'M6 cut_on_tie drops id check': ('"requested_cut_on_tie":edge_tie and beyond["id"] == requested', '"requested_cut_on_tie":edge_tie'),
 'M7 tied_with keeps self': ('r["id"] != selected["id"] and ', ''),
 'M8 tied_with drops score==': ('and r["score"] == selected["score"])', ')'),
 'M9 window not trimmed': ('rows = rows[:LIMIT]', 'rows = rows'),
}
def run(body):
    mut = SRC[:start] + body + SRC[end:]
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)/'r'; shutil.copytree(R/'experience-r05', w)
        shutil.copy(R/'experience-r05-receipt-delta/test_receipt_contract.py', w)
        (w/'library_search_receipt.py').write_text(mut)
        for e in EXTRA: shutil.copy(e, w)
        p = subprocess.run([sys.executable,'-I','-B','-m','unittest','discover'],cwd=w,capture_output=True,text=True)
    ran = re.findall(r'^Ran (\d+) tests? in ', p.stderr, re.M)
    return p.returncode, int(ran[-1]) if ran else 0, sorted(set(re.findall(r'^(?:FAIL|ERROR): (\w+)', p.stderr, re.M)))
rc, ran, red = run(BODY); print('B0 baseline rc=%d ran=%d red=%s' % (rc, ran, red))
assert rc == 0 and ran == N, 'baseline not green with %d' % N
surv = []
for name, (a, b) in MUT.items():
    assert BODY.count(a) == 1, 'target not once in search_receipt: ' + name
    body = BODY.replace(a, b); assert body != BODY
    same = ast.dump(ast.parse(SRC[:start]+body+SRC[end:])) == ast.dump(tree)
    rc, ran, red = run(body)
    st = 'CAUGHT' if rc else 'SURVIVED'
    if rc == 0 and not name.startswith('M0'): surv.append(name)
    print('%-40s same_ast=%s rc=%d ran=%d %s red=%s' % (name, same, rc, ran, st, red))
print('SURVIVORS=%d %s' % (len(surv), surv))
