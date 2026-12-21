"""SEMER re-verification of HORUS's four merge_execution_witness cases (Research #735 -> #773).

Per case, three things (card nonzero-exit-is-not-assertion-failure-20261215):
  control  - the case passes on the unmutated tool;
  intended - a mutant that turns that refusal into a false accept makes the case FAIL (not ERROR);
  unrelated- a mutant that keeps refusing but with a different refusal also makes the case FAIL,
             so another error is not counted as the case catching the false accept.
Mutants are located by enclosing function (ast); each is checked to differ from the source,
to compile, and to be the file actually run. Usage: python3 -I -B <this> <repo-root>
"""
import ast, os, re, shutil, subprocess, sys, tempfile
ROOT = sys.argv[1]
REL = os.path.join("tools", "merge_execution_witness.py")
src = open(os.path.join(ROOT, REL)).read()
lines = src.splitlines(keepends=True)
funcs = {n.name: n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}

def one(fn, pred):
    hits = [n for n in ast.walk(funcs[fn]) if pred(n)]
    assert len(hits) == 1, (fn, len(hits))
    return hits[0]

def if_has(text):
    return lambda n: isinstance(n, ast.If) and text in ast.unparse(n.test)

def replace(node, new):
    ind = re.match(r"\s*", lines[node.lineno - 1]).group(0)
    return "".join(lines[:node.lineno - 1] + [ind + new + "\n"] + lines[node.end_lineno:])

def str_in(fn, old, new):
    node = one(fn, lambda n: isinstance(n, ast.Constant) and n.value == old)
    ln = lines[node.lineno - 1]
    assert ln.count(repr(old)[1:-1]) == 1, (fn, old)
    out = list(lines)
    out[node.lineno - 1] = ln.replace(repr(old)[1:-1], new, 1)
    return "".join(out)

P = "parents != [before, head]"
CASES = {
    "test_tree_oid_as_tested_is_refused": (
        replace(one("commit", if_has("cat-file")), "pass"),
        str_in("commit", "object is not a commit: ", "not a commit object: ")),
    "test_tag_target_ref_is_refused": (
        replace(one("assess", if_has("startswith")), "pass"),
        str_in("assess", "explicit local branch or remote-tracking ref required", "branch ref required")),
    "test_swapped_parents_is_mismatch": (
        replace(one("assess", if_has(P)), "if sorted(parents) != sorted([before, head]):\n"
                + " " * 8 + "    problems.append('PARENT_BINDING_MISMATCH')"),
        str_in("assess", "PARENT_BINDING_MISMATCH", "PARENT_MISMATCH")),
    "test_shallow_clone_is_refused": (
        replace(one("assess", if_has("is-shallow-repository")), "pass"),
        str_in("assess", "shallow history is not sufficient", "history too shallow")),
}

def run(d):
    p = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-v", "-s", "tests",
                        "-p", "test_merge_execution_witness.py"],
                       cwd=d, capture_output=True, text=True)
    res = dict(re.findall(r"^(test_\w+) \(.*?\) \.\.\. (ok|FAIL|ERROR)$", p.stderr, re.M))
    return p.returncode, res

def sandbox(msrc):
    d = tempfile.mkdtemp()
    for sub in ("tools", "tests"):
        shutil.copytree(os.path.join(ROOT, sub), os.path.join(d, sub))
    if msrc is not None:
        open(os.path.join(d, REL), "w").write(msrc)
        assert open(os.path.join(d, REL)).read() == msrc
    return d

rc, base = run(sandbox(None))
print("CONTROL rc=%d tests=%d all_ok=%s" % (rc, len(base), all(v == "ok" for v in base.values())))
if rc != 0 or not base or any(v != "ok" for v in base.values()) or any(c not in base for c in CASES):
    sys.exit("baseline not green; stop")
bad = 0
for case, (intended, unrelated) in CASES.items():
    for arm, msrc in (("intended", intended), ("unrelated", unrelated)):
        assert msrc != src
        compile(msrc, arm, "exec")
        rc, res = run(sandbox(msrc))
        kind = res.get(case)
        ok = rc != 0 and kind == "FAIL"
        bad += not ok
        print("%-38s %-9s rc=%d case=%s %s" % (case, arm, rc, kind, "CAUGHT_AS_FAIL" if ok else "NOT_CAUGHT"))
print("RESULT", "PASS" if bad == 0 else "FAIL(%d)" % bad)
sys.exit(1 if bad else 0)
