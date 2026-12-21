"""HORUS: do the four cases SEMER asked for on #735 kill the four survivors?

Exposure order: tests written first; expectations below frozen before this
probe ran. Mutants are SEMER's own (reviews-cross-lane/
semer_tooltest_merge_witness_mutate.py, body disabled, not renamed), built by
exec of its definitions, then each run through the whole test file.
Exit 0 = every arm as frozen, 1 = an arm differs, 2 = harness error.
First run (kept beside this as .first_harness_error.log) used `unittest <path>`
under -I, which drops the cwd from sys.path: 0 tests ran in every arm. The
control arm caught it; this version uses discover and treats any arm that does
not parse 13 tests as a harness error (exit 2), never as a kill or a survival.
"""
import os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUT = os.path.join(ROOT, "reviews-cross-lane", "semer_tooltest_merge_witness_mutate.py")
NEW = {"M05_shallow": "test_shallow_clone_is_refused",
       "M06_ref_prefix": "test_tag_target_ref_is_refused",
       "M10_object_type": "test_tree_oid_as_tested_is_refused",
       "M11_parent_order": "test_swapped_parents_is_mismatch"}
# Frozen: SEMER's six killed stay killed; the four new cases each FAIL (an
# assertion, not an ERROR) on their own mutant; M04, M07, M13 still survive.
EXPECT_SURVIVE = {"M04_ref_moved", "M07_check_ref_format", "M13_ancestor_err"}


def build():
    code = open(MUT).read().split("def run(d):")[0]
    ns = {"__name__": "x"}
    argv, sys.argv = sys.argv, ["x", ROOT]
    try:
        exec(code, ns)
    finally:
        sys.argv = argv
    return ns["muts"], ns["src"]


def run(tool_src):
    d = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(d, "tools")); os.makedirs(os.path.join(d, "tests"))
        open(os.path.join(d, "tools", "merge_execution_witness.py"), "w").write(tool_src)
        shutil.copy(os.path.join(ROOT, "tests", "test_merge_execution_witness.py"),
                    os.path.join(d, "tests"))
        p = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-v",
                            "-s", "tests", "-p", "test_merge_execution_witness.py"],
                           cwd=d, capture_output=True, text=True)
    finally:
        shutil.rmtree(d)
    res = dict(re.findall(r"^(test_\w+) \(.*\) \.\.\. (ok|FAIL|ERROR)$", p.stderr, re.M))
    if len(res) != 13:  # the file did not run as a suite: not a verdict
        raise RuntimeError("parsed %d of 13 tests, rc %d" % (len(res), p.returncode))
    return p.returncode, res


def main():
    muts, src = build()
    bad = 0
    rc, res = run(src)
    ok = rc == 0 and len(res) == 13 and set(res.values()) == {"ok"}
    print("CONTROL rc=%d tests=%d all_ok=%s %s" % (rc, len(res), ok, "AS_FROZEN" if ok else "DIFFERS"))
    bad += not ok
    for name in sorted(muts):
        rc, res = run(muts[name])
        red = sorted(t for t, v in res.items() if v != "ok")
        kinds = sorted({res[t] for t in red})
        if name in EXPECT_SURVIVE:
            ok = rc == 0 and not red
        elif name in NEW:
            ok = rc != 0 and res.get(NEW[name]) == "FAIL"
        else:
            ok = rc != 0 and bool(red)
        print("%s rc=%d %s red=%s kinds=%s %s" % (name, rc, "KILLED" if red else "SURVIVED",
              ",".join(red) or "-", ",".join(kinds) or "-", "AS_FROZEN" if ok else "DIFFERS"))
        bad += not ok
    print("RESULT", "ALL_AS_FROZEN" if not bad else "%d_DIFFER" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # harness error, not a verdict
        print("HARNESS_ERROR", type(e).__name__, e)
        sys.exit(2)
