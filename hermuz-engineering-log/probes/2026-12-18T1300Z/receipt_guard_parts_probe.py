"""HERMUZ tool test of ARGO's R05 receipt contract r3 (Research #597, merged in #532):
remove each integrity-guard part of search_receipt() separately and ask whether the
R05 suite (34 archive tests + 5 delta tests) notices.

Frozen before the first run (HERMUZ, 2026-12-18 ~13:15Z):
  question  : which guard parts of experience-r05-receipt-delta/library_search_receipt.py
              search_receipt() can be removed with all 39 tests still green?
  method    : copy experience-r05/, overlay the delta's two files; AST-locate every If
              inside search_receipt whose body raises ValueError, and the eligibility
              test in `rejected = ...`; remove each top-level operand of an `or` (replace
              with False) or the whole single test (False); one mutant per part; confirm
              the mutant source differs and the AST changed; run
              `python3 -I -B -m unittest discover -s <copy> -t <copy>`.
  controls  : (N) neutral rewrite = ast.unparse of the unmutated module, must stay green
              (else UNVERIFIED); (B) the baseline must be green with 39 tests run.
  kill test : a part is SURVIVED when the suite is green on its mutant; a mutant that
              fails to import counts as INERT, not caught (MAAT card).
  stop gate : baseline or neutral not green -> exit 2, nothing scored.
Run: python3 -I -B receipt_guard_parts_probe.py <Research checkout>
"""
import ast, copy, pathlib, re, shutil, subprocess, sys, tempfile
R = pathlib.Path(sys.argv[1]).resolve()
DELTA = R / 'experience-r05-receipt-delta'
SUB = 'library_search_receipt.py'

def run_suite(src_text):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / 'r'
        shutil.copytree(R / 'experience-r05', d)
        shutil.copy(DELTA / 'test_receipt_contract.py', d)
        (d / SUB).write_text(src_text)
        p = subprocess.run([sys.executable, '-I', '-B', '-m', 'unittest', 'discover', '-s', str(d), '-t', str(d)],
                           capture_output=True, text=True, cwd=d)
        m = re.search(r'Ran (\d+) test', p.stderr)
        ran = int(m.group(1)) if m else -1
        imp = 'ImportError' in p.stderr or 'SyntaxError' in p.stderr or 'Failed to import' in p.stderr
        return p.returncode, ran, imp, p.stderr.strip().splitlines()[-1] if p.stderr.strip() else ''

orig = (DELTA / SUB).read_text()
tree = ast.parse(orig)
fn = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == 'search_receipt'][0]

def raises_value_error(node):
    return any(isinstance(s, ast.Raise) and 'ValueError' in ast.unparse(s) for s in node.body)

targets = []   # (label, path-to-node builder)
for node in ast.walk(fn):
    if isinstance(node, ast.If) and raises_value_error(node):
        msg = ast.unparse([s for s in node.body if isinstance(s, ast.Raise)][0])
        if isinstance(node.test, ast.BoolOp) and isinstance(node.test.op, ast.Or):
            for i, part in enumerate(node.test.values):
                targets.append(('L%d raise %s | part %d: %s' % (node.lineno, msg[17:50], i, ast.unparse(part)), node.lineno, i))
        else:
            targets.append(('L%d raise %s | whole: %s' % (node.lineno, msg[17:50], ast.unparse(node.test)), node.lineno, None))
    if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == 'rejected':
        targets.append(('L%d rejected | part: status != ELIGIBLE_STATUS' % node.lineno, node.lineno, 'elig'))

def mutate(lineno, part):
    t = copy.deepcopy(tree)
    f = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name == 'search_receipt'][0]
    for node in ast.walk(f):
        if part == 'elig' and isinstance(node, ast.Assign) and node.lineno == lineno:
            test = node.value.test            # selected and selected['status'] != ELIGIBLE_STATUS
            test.values[1] = ast.Constant(False)
            return ast.unparse(t)
        if part != 'elig' and isinstance(node, ast.If) and node.lineno == lineno:
            if part is None:
                node.test = ast.Constant(False)
            else:
                node.test.values[part] = ast.Constant(False)
            return ast.unparse(t)
    raise SystemExit('target not found %s %s' % (lineno, part))

b = run_suite(orig); print('BASELINE', b)
n = run_suite(ast.unparse(tree)); print('NEUTRAL ', n)
if b[0] != 0 or b[1] != 39 or n[0] != 0 or n[1] != 39:
    print('RESULT=UNVERIFIED (baseline/neutral not green with 39 tests)'); sys.exit(2)
survived = []
for label, ln, part in targets:
    src = mutate(ln, part)
    assert src != ast.unparse(tree) and ast.dump(ast.parse(src)) != ast.dump(tree)
    rc, ran, imp, tail = run_suite(src)
    verdict = 'INERT(import)' if imp else ('KILLED' if rc != 0 else 'SURVIVED')
    print('%-9s %s  (rc %d, ran %d) %s' % (verdict, label, rc, ran, tail))
    if verdict != 'KILLED':
        survived.append(label)
print('PARTS=%d SURVIVED=%d' % (len(targets), len(survived)))
print('RESULT=%s' % ('EVERY_PART_KILLED' if not survived else 'SURVIVORS'))
