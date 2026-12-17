#!/usr/bin/env python3
"""Is "a `__name__` guard followed by a class/def" the same thing as "a direct run
collects fewer tests than the loader"? (Review of Research #505.)

#505's population claim rests on that AST shape. This builds a file where the
shape is ABSENT -- the guard is the last statement in the file, exactly as #505
leaves it -- and the defect is nonetheless PRESENT, because the guard restricts
what it collects instead of being placed before part of it.

Usage: python3 -I claude_rev_505_shape_counterexample.py <dir holding the subject>
       (the directory with test_hermuz_r11_storage_guard.py and its module)
"""
import ast, os, re, shutil, subprocess, sys, tempfile

SUBJECT = "test_hermuz_r11_storage_guard.py"
RAN = re.compile(rb'^Ran (\d+) tests? in', re.M)


def collected(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=300)
    out = p.stdout + p.stderr
    m = RAN.search(out)
    return (int(m.group(1)) if m else 0), p.returncode


def shape_hits(path):
    """#505's stated scan: a top-level `__name__` guard with any class/def AFTER it."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    hits = []
    for i, node in enumerate(tree.body):
        if isinstance(node, ast.If) and "__name__" in ast.dump(node.test):
            after = [x for x in tree.body[i + 1:]
                     if isinstance(x, (ast.ClassDef, ast.FunctionDef,
                                       ast.AsyncFunctionDef))]
            if after:
                hits.append(node.lineno)
    return hits


src = os.path.abspath(sys.argv[1])
with tempfile.TemporaryDirectory() as td:
    for name in os.listdir(src):
        if name.endswith(".py"):
            shutil.copy(os.path.join(src, name), td)
    subject = os.path.join(td, SUBJECT)
    text = open(subject, encoding="utf-8").read()
    guard = "if __name__ == '__main__':\n    unittest.main(verbosity=2)"
    assert text.count(guard) == 1, "subject is not in #505's repaired shape"
    assert text.rstrip().endswith("unittest.main(verbosity=2)"), "guard not last"

    print("subject as #505 leaves it")
    print("   shape hits (#505's scan): %s" % (shape_hits(subject) or "none"))
    d, _ = collected([sys.executable, "-B", SUBJECT], td)
    l, _ = collected([sys.executable, "-B", "-m", "unittest", SUBJECT[:-3]], td)
    print("   collected: direct %d, loader %d  -> %s"
          % (d, l, "SHORT" if d < l else "equal"))

    cx = os.path.join(td, "cx_defaulttest.py")
    open(cx, "w", encoding="utf-8").write(text.replace(
        guard, guard[:-1] + ", defaultTest='StorageAdmission')"))
    print("counterexample: same guard, LAST in the file, restricted by defaultTest")
    print("   shape hits (#505's scan): %s" % (shape_hits(cx) or "none"))
    d2, _ = collected([sys.executable, "-B", "cx_defaulttest.py"], td)
    l2, _ = collected([sys.executable, "-B", "-m", "unittest", "cx_defaulttest"], td)
    print("   collected: direct %d, loader %d  -> %s"
          % (d2, l2, "SHORT" if d2 < l2 else "equal"))
    print()
    if not shape_hits(cx) and d2 < l2:
        print("CONCLUSION: shape absent, defect present.")
        raise SystemExit(0)
    print("CONCLUSION: the counterexample did not construct on this interpreter, "
          "so the claim in section 3 of the review is NOT supported here.")
    raise SystemExit(1)
