import ast, subprocess, sys, shutil, pathlib
W = pathlib.Path(sys.argv[1]); T = W/"tools/paired_binary_bounds.py"
orig = T.read_text()
tree = ast.parse(orig)
funcs = {n.name:(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
lines = orig.splitlines(keepends=True)
M = [
 ("_require_int","type(value) is not int or value < minimum","value < minimum"),
 ("_require_int","type(value) is not int or value < minimum","type(value) is not int"),
 ("_require_population_id","not value.strip()","not value"),
 ("marginal_bounds","if n_a != n_b:","if False:"),
 ("marginal_bounds","if id_a != id_b:","if False:"),
 ("marginal_bounds","if a > n or b > n:","if b > n:"),
 ("marginal_bounds","if a > n or b > n:","if a > n:"),
 ("marginal_bounds","overlap_min = max(0, a + b - n)","overlap_min = a + b - n"),
 ("marginal_bounds","overlap_min = max(0, a + b - n)","overlap_min = 0"),
 ("paired_counts","if set(a_by_id) != set(b_by_id):","if len(a_by_id) != len(b_by_id):"),
 ("paired_counts","if not a_by_id:","if False:"),
 ("paired_counts","value not in (0, 1)","False"),
 ("paired_counts","type(value) is not int or ",""),
 ("paired_counts","not isinstance(item_id, str) or not item_id.strip()","not isinstance(item_id, str)"),
 ("paired_counts","not isinstance(a_by_id, Mapping) or not isinstance(b_by_id, Mapping)","False"),
 ("_run_payload","if not isinstance(a, dict) or not isinstance(b, dict):","if False:"),
 ("main","return 2","return 1"),
]
def run():
    r = subprocess.run([sys.executable,"-I","-B","-m","unittest","discover","-s","tests","-p","test_paired_binary_bounds.py"],cwd=W,capture_output=True,text=True,timeout=120)
    return r.returncode
assert run()==0, "baseline red"
try:
  for fn,old,new in M:
      s,e = funcs[fn]
      seg = "".join(lines[s-1:e]); assert seg.count(old)==1,(fn,old,seg.count(old))
      mutated = "".join(lines[:s-1]) + seg.replace(old,new) + "".join(lines[e:])
      assert mutated != orig
      T.write_text(mutated)
      rc = run()
      print(("KILLED " if rc else "SURVIVED"), fn, "|", old, "->", new)
finally:
    T.write_text(orig)  # restore even if a mutant run times out or is interrupted (Codex review on #698)
assert run()==0

# --- input probes on the UNMUTATED tool (SEMER, 2026-12-21) ---
import json, resource, time
def cli(payload):
    t = time.time()
    r = subprocess.run([sys.executable, "-I", "-B", str(T)], input=json.dumps(payload),
                       capture_output=True, text=True, timeout=120)
    return r.returncode, round(time.time() - t, 1), len(r.stdout), r.stderr.strip()[:80]
def marg(n, s, pid="p"):
    side = {"population_size": n, "successes": s, "population_id": pid}
    return {"mode": "marginal", "a": dict(side), "b": dict(side)}
print("PROBE blank population_id:", cli(marg(3, 1, "  ")))
print("PROBE blank paired id:", cli({"mode": "paired", "a": {" ": 1}, "b": {" ": 1}}))
print("PROBE non-mapping paired:", cli({"mode": "paired", "a": ["x"], "b": ["x"]}))
print("PROBE null marginal sides:", cli({"mode": "marginal", "a": None, "b": None}))
for n in (2_000, 200_000, 2_000_000):
    rc, sec, nout, err = cli(marg(n, n // 2))
    print(f"PROBE size n={n} a=b=n/2: rc={rc} {sec}s stdout={nout} bytes; "
          f"children maxrss so far={resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024} MB")
# n=200_000_000 was first run once by hand: the kernel killed it (rc 137) in a container with a
# shared memory limit. Reproducible version (added after Codex review on #698): the same input under a
# fixed 1 GiB address-space cap (RLIMIT_AS), so the failure is attributable and machine-independent.
def capped(payload, cap=1 << 30):
    pre = f"import resource; resource.setrlimit(resource.RLIMIT_AS, ({cap}, {cap})); import runpy, sys; sys.argv=[{str(T)!r}]; runpy.run_path({str(T)!r}, run_name='__main__')"
    r = subprocess.run([sys.executable, "-I", "-B", "-c", pre], input=json.dumps(payload),
                       capture_output=True, text=True, timeout=300)
    last = r.stderr.strip().splitlines()[-1:] or [""]
    return r.returncode, len(r.stdout), last[0][:80]
print("PROBE capped 1GiB n=2000000:", capped(marg(2_000_000, 1_000_000)))
print("PROBE capped 1GiB n=200000000:", capped(marg(200_000_000, 100_000_000)))
