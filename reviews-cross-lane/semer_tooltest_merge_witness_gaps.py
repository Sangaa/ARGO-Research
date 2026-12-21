"""SEMER: confirm each surviving guard has a real input it alone decides (original vs mutant)."""
import importlib.util, json, os, subprocess, sys, tempfile
sys.argv_src = sys.argv[1]
spec = importlib.util.spec_from_file_location("mut", os.path.join(os.path.dirname(__file__), "semer_tooltest_merge_witness_mutate.py"))
SRC_DIR = sys.argv[1]
# rebuild mutants without running them
code = open(os.path.join(os.path.dirname(__file__), "semer_tooltest_merge_witness_mutate.py")).read().split("def run(d):")[0]
ns = {"__name__": "x"}; sys.argv = ["x", SRC_DIR]; exec(code, ns)
muts, orig = ns["muts"], ns["src"]
tmp = tempfile.mkdtemp()
def g(repo, *a, inp=None):
    return subprocess.check_output(["git", "-C", repo, *a], input=inp, text=True, stderr=subprocess.DEVNULL).strip()
R = os.path.join(tmp, "r"); os.makedirs(R)
g(R, "init", "-q", "-b", "main"); g(R, "config", "user.name", "t"); g(R, "config", "user.email", "t@e.invalid"); g(R, "config", "commit.gpgsign", "false")
def w(p, v):
    open(os.path.join(R, p), "w").write(v); g(R, "add", "-A"); g(R, "commit", "-qm", "f"); return g(R, "rev-parse", "HEAD")
w("a", "1\n"); g(R, "checkout", "-qb", "cand"); head = w("b", "2\n"); g(R, "checkout", "-q", "main"); before = w("a", "3\n")
g(R, "merge", "--no-ff", "-qm", "m", "cand"); merged = g(R, "rev-parse", "HEAD")
tree = g(R, "rev-parse", merged + "^{tree}")
g(R, "tag", "-f", "t1", merged)
swapped_repo = os.path.join(tmp, "s"); subprocess.check_call(["git", "clone", "-q", R, swapped_repo])
sw = g(swapped_repo, "commit-tree", tree, "-p", head, "-p", before, inp="swapped\n")
g(swapped_repo, "update-ref", "refs/heads/main", sw)
shallow = os.path.join(tmp, "sh"); subprocess.check_call(["git", "clone", "-q", "--depth", "2", "file://" + R, shallow], stderr=subprocess.DEVNULL)
def tool(src):
    d = tempfile.mkdtemp(); p = os.path.join(d, "t.py"); open(p, "w").write(src); return p
def run(t, repo, ref, b, h, m, te):
    p = subprocess.run([sys.executable, "-I", "-B", t, "--repo", repo, "--target-ref", ref, "--before", b, "--head", h, "--merged", m, "--tested", te], capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)["status"]
cases = [
 ("M10_object_type", R, "refs/heads/main", before, head, merged, tree, "tested = tree OID of the merge"),
 ("M06_ref_prefix", R, "refs/tags/t1", before, head, merged, merged, "target = a tag ref"),
 ("M11_parent_order", swapped_repo, "refs/heads/main", before, head, sw, sw, "merge with parents [head, before]"),
 ("M05_shallow", shallow, "refs/remotes/origin/main", before, head, merged, merged, "depth-2 clone"),
]
O = tool(orig)
for name, repo, ref, b, h, m, te, desc in cases:
    print(f"{name}: {desc}: original={run(O, repo, ref, b, h, m, te)} mutant={run(tool(muts[name]), repo, ref, b, h, m, te)}")
