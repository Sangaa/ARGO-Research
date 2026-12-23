"""HERMUZ author-side mutants for experience-r05-t2-select (ast-located). usage: mut_t2.py <research root>"""
import ast, os, shutil, subprocess, sys, tempfile
R = sys.argv[1]
LAYERS = ["experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select", "experience-r05-t2-select"]
eng = os.path.join(R, "experience-r05-t2-select/library_search_receipt.py")
orig = open(eng).read()
tree = ast.parse(orig)
fn = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
seg = lambda n: ast.get_source_segment(orig, n)

def run(src):
    with tempfile.TemporaryDirectory() as t:
        for d in LAYERS:
            shutil.copytree(os.path.join(R, d), t, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        open(os.path.join(t, "library_search_receipt.py"), "w").write(src)
        p = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover"], cwd=t, capture_output=True, text=True)
        return p.returncode, p.stderr.strip().splitlines()[-1]

muts = []
calls = [n for n in ast.walk(fn["search_receipt"]) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "is_eligible"]
for c in calls:
    a = seg(c.args[0])
    muts.append(("call@%d -> status" % c.lineno, seg(c), '%s["status"] == ELIGIBLE_STATUS' % a, c))
ret = [n for n in ast.walk(fn["is_eligible"]) if isinstance(n, ast.Return)][0]
muts.append(("is_eligible ignores ids", seg(ret.value), 'row["status"] == ELIGIBLE_STATUS', ret.value))
ifn = [n for n in fn["eligible_ids"].body if isinstance(n, ast.If) and "frozenset" in seg(n)][0]
muts.append(("type check removed", seg(ifn), "pass", ifn))
muts.append(("type check: frozenset only", seg(ifn.test), "type(ids) is not frozenset", ifn.test))
muts.append(("type check: str ids only", seg(ifn.test), "not all(type(i) is str for i in ids)", ifn.test))
rule = [n for n in ast.walk(fn["search_receipt"]) if isinstance(n, ast.IfExp) and "T2_RULE" in seg(n)][0]
muts.append(("rule name always AUTO_RULE", seg(rule), "AUTO_RULE", rule))
binds = [n for n in ast.walk(fn["search_receipt"]) if isinstance(n, ast.Assign) and "eligible_ids_sha256" in seg(n)][0]
muts.append(("eligible_ids_sha256 dropped", seg(binds), "pass", binds))
flag = [n for n in ast.walk(fn["search_receipt"]) if isinstance(n, ast.For) and 'c["eligible"]' in seg(n)][0]
muts.append(("considered eligible flag dropped", seg(flag), "pass", flag))

print("baseline", run(orig))
for label, old, new, node in muts:
    lines = orig.splitlines(True)
    start = sum(len(l) for l in lines[:node.lineno - 1]) + node.col_offset
    end = sum(len(l) for l in lines[:node.end_lineno - 1]) + node.end_col_offset
    assert orig[start:end] == old
    src = orig[:start] + new + orig[end:]
    assert src != orig
    print("%-34s exit=%d %s" % (label, *run(src)))
