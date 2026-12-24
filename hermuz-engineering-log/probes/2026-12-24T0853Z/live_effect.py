"""HERMUZ: does each surviving seats() guard part change the E9 lock count at Library f197f809?
usage: python3 -I -B live_effect.py <eligibility_routes.py> <lock_count.py> <library checkout>"""
import importlib.util, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "break_eligibility_routes.py"))
er_src, lc, lib = map(os.path.abspath, sys.argv[1:4])
sys.argv = [sys.argv[0], er_src]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
def count(text):
    import hashlib, re
    d = tempfile.mkdtemp(); p = os.path.join(d, "eligibility_routes.py"); open(p, "w").write(text)
    out = subprocess.run([sys.executable, "-B", lc, p, "measure", lib], capture_output=True, text=True)
    body = "\n".join(l for l in out.stdout.splitlines() if "blob" not in l)
    m = re.search(r"of (\d+) engine_ok", out.stdout)
    return out.returncode, m.group(1) if m else None, hashlib.sha256(body.encode()).hexdigest()[:16]
print("original", count(b.TEXT))
for n in ("seats.paren", "seats.credit", "seats.exec", "seats.product"):
    print(n, count(b.apply(b.TEXT, [n])))
