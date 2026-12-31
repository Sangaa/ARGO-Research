"""MAAT card check 2026-12-31: an-arm-scored-from-one-run-can-be-red-by-chance-20261223.
Reuses CLAUDE's ast mutate() as published; MAAT's own arms: the card's head test blob, and fixed PYTHONHASHSEED pairs."""
import importlib.util, os, shutil, subprocess, sys, tempfile, collections
root, oldtest = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("p", os.path.join(root, "reviews-cross-lane/claude_rev_830_sorted_arm_power.py"))
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
orig = open(os.path.join(root, "experience-r05-t2-select/library_search_receipt.py")).read()
mut = p.mutate(orig)
def run(work, seed=None):
    env = dict(os.environ); env.pop("PYTHONHASHSEED", None)
    if seed is not None: env["PYTHONHASHSEED"] = str(seed)
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_t2_select"], cwd=work, capture_output=True, text=True, env=env)
    return "red" if r.returncode else "green"
with tempfile.TemporaryDirectory() as t:
    for d in p.LAYERS: shutil.copytree(os.path.join(root, d), t, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(oldtest, os.path.join(t, "test_t2_select.py"))
    w = os.path.join(t, "library_search_receipt.py")
    open(w, "w").write(orig); base = collections.Counter(run(t) for _ in range(24))
    open(w, "w").write(mut); m = collections.Counter(run(t) for _ in range(24))
    print("ARM2 old test, baseline:", dict(base), " mutant:", dict(m))
    pairs = {}
    for s in range(16): pairs[s] = (run(t, s), run(t, s))
    print("ARM3 seed -> (run1, run2):", pairs)
    stable = all(a == b for a, b in pairs.values()); both = len({a for a, _ in pairs.values()}) == 2
    print("ARM3 same outcome per seed:", stable, " both outcomes across seeds:", both)
    open(w, "w").write(orig); bs = {s: run(t, s) for s in range(16)}
    print("ARM3 baseline per seed all green:", all(v == "green" for v in bs.values()))
