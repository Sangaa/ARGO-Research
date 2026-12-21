"""HERMUZ post-merge probe of ARGO receipt r8 tie fields (Research #730, merge 6a8a90d7).
SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle).
Usage: python3 -I probe_r8_tie.py <research_root> [extra_test_file]
Arms NOT in ARGO's validator (A11-A18): each removes ONE part of a tie computation inside
search_receipt() (located by ast), checks the file changed, and runs the 61-test suite in a fresh
copy exactly as validate_match_strength_arms.py does. M0 is a same-AST rewrite that must stay green."""
import ast, re, shutil, subprocess, sys, tempfile
from pathlib import Path
R = Path(sys.argv[1]).resolve()
EXTRA = [Path(a).resolve() for a in sys.argv[2:]]
N = 61 + len(EXTRA)
SRC = (R/'experience-r05-receipt-delta/library_search_receipt.py').read_text()
tree = ast.parse(SRC)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'search_receipt')
lines = SRC.splitlines(keepends=True)
start = sum(len(l) for l in lines[:fn.lineno-1]); end = sum(len(l) for l in lines[:fn.end_lineno])
BODY = SRC[start:end]
MUT = {
 'M0 neutral (same AST)': ('rows = rows[:LIMIT]', 'rows = (rows[:LIMIT])'),
 'M1 tied_with keeps the pick itself': ('if selected and r["id"] != selected["id"] and r["score"]', 'if selected and r["score"]'),
 'M2 window not trimmed': ('rows = rows[:LIMIT]', 'rows = rows'),
 'M3 cut_on_tie reads only first cut row': ('for r in cut_rows if edge_tie', 'for r in cut_rows[:1] if edge_tie'),
 'M4 cut_on_tie drops score clause': ('if edge_tie and r["score"] == rows[-1]["score"]]', 'if edge_tie]'),
 'M5 cut_on_tie drops edge_tie (doubled?)': ('if edge_tie and r["score"] == rows[-1]["score"]]', 'if r["score"] == rows[-1]["score"]]'),
 'M6 entered_on_tie drops edge_tie (doubled?)': ('bool(selected) and edge_tie and selected["score"]', 'bool(selected) and beyond is not None and selected["score"]'),
 'M7 beyond = last cut row': ('beyond = cut_rows[0] if', 'beyond = cut_rows[-1] if'),
 'M8 entered_on_tie drops bool(selected)': ('"selected_entered_on_tie":bool(selected) and edge_tie', '"selected_entered_on_tie":edge_tie'),
 'M9 next_score of last row = 0 not None': ('if i + 1 < len(rows) else None', 'if i + 1 < len(rows) else 0'),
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
    if name.startswith('M0'): assert same and rc == 0, 'neutral arm broke'
    print('%-44s same_ast=%s rc=%d ran=%d %s red=%s' % (name, same, rc, ran, st, red))
print('SURVIVORS=%d %s' % (len(surv), surv))
