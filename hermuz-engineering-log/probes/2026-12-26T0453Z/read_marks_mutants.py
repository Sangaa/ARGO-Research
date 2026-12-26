"""HERMUZ mutants on Research #891 head 54d0e843: two guard parts of read_marks, each removed alone, located by ast.
Expectation frozen before the run: each mutant changes the file and test_measure3.py exits non-zero with named FAIL lines.
usage: python3 -I -B read_marks_mutants.py <Research checkout at 54d0e843>   (works on a temp copy; the checkout is never edited)"""
import ast, pathlib, shutil, subprocess, sys, tempfile
src_dir = pathlib.Path(sys.argv[1]) / "experience-r05-e9"
tmp = pathlib.Path(tempfile.mkdtemp()); shutil.copytree(src_dir, tmp / "experience-r05-e9")
f = tmp / "experience-r05-e9/relevance-measure-3/measure3.py"; src = f.read_text("utf-8"); lines = src.splitlines(True)
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "read_marks")
loop = next(n for n in fn.body if isinstance(n, ast.For))
take = next(n for n in fn.body if isinstance(n, ast.FunctionDef) and n.name == "take").body[0]
base = subprocess.run(["python3", "-I", "-B", str(f.parent / "test_measure3.py")], capture_output=True, text=True)
print("control exit", base.returncode)
for name, node in (("drop_refusal_loop", loop), ("drop_take_registration", take)):
    new = lines[:node.lineno - 1] + [" " * node.col_offset + "pass\n"] + lines[node.end_lineno:]
    f.write_text("".join(new), "utf-8"); assert f.read_text("utf-8") != src, name
    r = subprocess.run(["python3", "-I", "-B", str(f.parent / "test_measure3.py")], capture_output=True, text=True)
    fails = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith("FAIL")]
    print("%s exit %d named_fails %d" % (name, r.returncode, len(fails)))
    for l in fails: print("   ", l[:160])
    f.write_text(src, "utf-8")
