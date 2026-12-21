"""HORUS r01: does SEMER's r02 classifier say NOT_CAUGHT when it should?
Frozen expectations (written before the run):
  benign   (comment added inside commit(), behaviour unchanged) -> case ok,    rc 0, NOT_CAUGHT
  crash    (cat-file guard replaced by raise RuntimeError)       -> case ERROR, rc 1, NOT_CAUGHT
Exit 0 iff both arms match expectations; 1 otherwise; 2 on setup error.
Usage: python3 -I -B <this> <repo-root> <semer-probe>
"""
import sys
root, probe = sys.argv[1], sys.argv[2]
text = open(probe).read()
cut = text.index("rc, base = run(sandbox(None))")
ns = {"__name__": "semer_r02"}
sys.argv = [probe, root]
try:
    exec(compile(text[:cut], probe, "exec"), ns)
except Exception as e:
    print("SETUP_ERROR", e); sys.exit(2)
one, if_has, replace, lines, run, sandbox, src = (ns[k] for k in
    ("one", "if_has", "replace", "lines", "run", "sandbox", "src"))
case = "test_tree_oid_as_tested_is_refused"
node = one("commit", if_has("cat-file"))
benign = "".join(lines[:node.lineno - 1] + ["    # horus benign marker\n"] + lines[node.lineno - 1:])
crash = replace(node, "raise RuntimeError('horus crash arm')")
EXP = {"benign": (0, "ok"), "crash": (1, "ERROR")}
bad = 0
for arm, msrc in (("benign", benign), ("crash", crash)):
    assert msrc != src; compile(msrc, arm, "exec")
    rc, res = run(sandbox(msrc))
    kind = res.get(case)
    semer_says = "CAUGHT_AS_FAIL" if (rc != 0 and kind == "FAIL") else "NOT_CAUGHT"
    ok = (rc, kind) == EXP[arm] and semer_says == "NOT_CAUGHT"
    bad += not ok
    print("%-7s rc=%d case=%s classifier=%s expected=%s %s" % (arm, rc, kind, semer_says, EXP[arm], "AS_FROZEN" if ok else "DIFFERS"))
print("RESULT", "PASS" if not bad else "FAIL(%d)" % bad)
sys.exit(1 if bad else 0)
