"""SEMER mutation probe for tools/merge_execution_witness.py (located by enclosing function via ast)."""
import ast, os, shutil, subprocess, sys, tempfile
SRC_DIR = sys.argv[1]
TOOL = os.path.join(SRC_DIR, "tools", "merge_execution_witness.py")
src = open(TOOL).read()
tree = ast.parse(src)
funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
lines = src.splitlines(keepends=True)

def seg(node):
    return "".join(lines[node.lineno-1:node.end_lineno])

def find(fn, pred):
    hits = [n for n in ast.walk(funcs[fn]) if pred(n)]
    assert len(hits) == 1, (fn, len(hits))
    return hits[0]

def if_test_contains(text):
    return lambda n: isinstance(n, ast.If) and text in ast.unparse(n.test)

def replace_stmt(node, new):
    ind = lines[node.lineno-1][:len(lines[node.lineno-1]) - len(lines[node.lineno-1].lstrip())]
    out = lines[:node.lineno-1] + [ind + new + "\n"] + lines[node.end_lineno:]
    return "".join(out)

muts = {}
muts["M01_parent_binding"] = replace_stmt(find("assess", if_test_contains("parents != [before, head]")), "pass")
muts["M02_first_parent"] = replace_stmt(find("assess", if_test_contains("not first_parent")), "pass")
muts["M03_already_present"] = replace_stmt(find("assess", lambda n: isinstance(n, ast.If) and ast.unparse(n.test) == "already_present"), "pass")
muts["M04_ref_moved"] = replace_stmt(find("assess", if_test_contains("show-ref")), "pass")
muts["M05_shallow"] = replace_stmt(find("assess", if_test_contains("is-shallow-repository")), "pass")
muts["M06_ref_prefix"] = replace_stmt(find("assess", if_test_contains("startswith")), "pass")
muts["M07_check_ref_format"] = replace_stmt(find("assess", lambda n: isinstance(n, ast.Expr) and "check-ref-format" in ast.unparse(n)), "pass")
muts["M08_tree_match"] = replace_stmt(find("assess", lambda n: isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "matches"), "matches = True")
muts["M09_oid_regex"] = replace_stmt(find("commit", if_test_contains("OID.fullmatch")), "pass")
muts["M10_object_type"] = replace_stmt(find("commit", if_test_contains("cat-file")), "pass")
muts["M11_parent_order"] = replace_stmt(find("assess", if_test_contains("parents != [before, head]")),
    "if sorted(parents) != sorted([before, head]):\n" + " "*8 + "    problems.append('PARENT_BINDING_MISMATCH')")
fpnode = find("assess", lambda n: isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "first_parent")
muts["M12_any_ancestry"] = replace_stmt(fpnode, "first_parent = merged in git(repo, 'rev-list', tip).splitlines()")
muts["M13_ancestor_err"] = replace_stmt(find("ancestor", lambda n: isinstance(n, ast.If) and "returncode" in ast.unparse(n.test)), "return False")

def run(d):
    p = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests", "-p", "test_merge_execution_witness.py"], cwd=d, capture_output=True, text=True)
    return p.returncode, p.stderr.strip().splitlines()[-1] if p.stderr.strip() else ""

rc, last = run(SRC_DIR)
print("BASELINE", rc, last)
if rc != 0:
    sys.exit("baseline red; stop")
for name, msrc in muts.items():
    assert msrc != src, name
    compile(msrc, name, "exec")
    d = tempfile.mkdtemp()
    shutil.copytree(SRC_DIR, d, dirs_exist_ok=True)
    open(os.path.join(d, "tools", "merge_execution_witness.py"), "w").write(msrc)
    assert open(os.path.join(d, "tools", "merge_execution_witness.py")).read() == msrc
    rc, last = run(d)
    print(name, "KILLED" if rc != 0 else "SURVIVED", "|", last)
