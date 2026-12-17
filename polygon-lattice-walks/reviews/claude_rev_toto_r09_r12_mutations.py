"""Mutation arms for the R09-R12 review.
Each arm names a guard, breaks exactly what that guard is supposed to see, and
records whether the guard fired.  An arm that does not fire is classified as
GUARD ABSENT only after the mutation is shown to have changed the computation;
otherwise it is INERT MUTATION and says nothing about the guard.
"""
import os, re, shutil, subprocess, sys, tempfile

# Resolve the subject lane from this file's own location, never from an absolute
# path: a certificate that keys on /home/<someone>/<repo> cannot run from a
# checkout of the repository it ships in.  That fault was found in this lane's
# own evidence on 2026-12-15 and is not repeated here.
SRC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if not os.path.isdir(os.path.join(SRC, "R09")):
    print("UNVERIFIED: cannot find the round directories beside this file; looked in "
          + SRC)
    raise SystemExit(2)
ARMS = [
 ("R09", "assert dict(folded)==q  (fiber pushforward)",
  [("steps2=[image(x) for x in steps4]", "steps2=[image(x) for x in steps4]\n    steps2[0]=(0,0)", 1)]),
 ("R09", "assert cb==return4(n)  (DP vs closed form)",
  [("return sum(factorial(2*n)//(f[a]*f[b]*f[c]*f[n-a-b-c])**2",
    "return 1+sum(factorial(2*n)//(f[a]*f[b]*f[c]*f[n-a-b-c])**2", 1)]),
 ("R10", "assert sign(2*n*n*A-1,2*n*n*B)>=0  (lower bound 1/(sqrt2 n))",
  [("assert sign(2*n*n*A-1,2*n*n*B)>=0", "assert sign(2*n*n*A-3,2*n*n*B)>=0", 1)]),
 ("R10", "assert sign(6-n*n*C,4-n*n*D)>0  (upper bound (2+sqrt2)/n)",
  [("assert sign(6-n*n*C,4-n*n*D)>0", "assert sign(1-n*n*C,1-n*n*D)>0", 2)]),
 ("R11", "assert count(k,M,C)==p[k]  (binomial formula vs 4D DP)",
  [("u,v=abs(a+c),abs(a-c)", "u,v=abs(a+c),abs(a-c)+2", 1)]),
 ("R11", "enumeration completeness: narrow the window to {x,x+1}  (EXPECTED INERT: F1)",
  [("for a in range(x-1,x+2):", "for a in range(x,x+2):", 1)]),
 ("R11", "assert ks=={k for k in p if inside(k,RADII[-1])}  (enumeration completeness)",
  [("and inside((a,b,c,d),RADII[-1])", "and inside((a,b,c,d),RADII[-2])", 1)]),
 ("R12", "assert all((k in ks)==(n==lower))  (boundary on the low side only)",
  [("return (A+isqrt(2*B*B))//2", "return (A+isqrt(2*B*B))//2 + 1", 1)]),
 ("R12", "assert sq(h)==mul((A,B),(3,-2))  (multiplication by sqrt2-1)",
  [("return b-d-a,a+c-b,b+d-c,c-a-d", "return b-d-a,a+c-b,b+d-c,c-a-d+1", 1)]),
]

def run(path, cwd, timeout=1200):
    p = subprocess.run([sys.executable, "-I", "-B", path], cwd=cwd,
                       capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr

print("round arm                                                          "
      "mutation_changed  guard_fired  verdict")
rows = []
for rnd, guard, subs in ARMS:
    with tempfile.TemporaryDirectory() as td:
        fix = os.path.join(td, rnd)
        shutil.copytree(os.path.join(SRC, rnd), fix)
        pp = os.path.join(fix, "probe.py")
        s = open(pp).read()
        applied = True
        for old, new, want in subs:
            if s.count(old) != want:
                applied = False
            s = s.replace(old, new, want)
        open(pp, "w").write(s)
        if not applied:
            rows.append((rnd, guard, "NOT APPLIED", "-", "ARM INVALID"))
            continue
        rc, out, err = run("probe.py", fix)
        fired = rc != 0
        # did the mutation change anything at all?  compare against the
        # unmutated run in the same fixture shape.
        base = os.path.join(td, rnd + "_base")
        shutil.copytree(os.path.join(SRC, rnd), base)
        rc0, out0, _ = run("probe.py", base)
        changed = (out != out0) or (rc != rc0)
        verdict = ("GUARD FIRED" if fired else
                   ("GUARD ABSENT" if changed else "INERT MUTATION"))
        rows.append((rnd, guard, str(changed), str(fired), verdict))

bad = []
for rnd, guard, changed, fired, verdict in rows:
    print(f"{rnd:<6}{guard:<62}{changed:<18}{fired:<13}{verdict}")
    if verdict == "ARM INVALID" or (verdict == "GUARD ABSENT") or \
       (verdict == "INERT MUTATION" and "EXPECTED INERT" not in guard):
        bad.append((rnd, guard, verdict))

print()
if bad:
    for rnd, guard, v in bad:
        print(f"[FAIL] {rnd}: {guard} -> {v}")
else:
    print("[ok]   every arm either fired its named guard or is reported as an inert "
          "mutation; no guard is absent")
print("FAILED:", bad if bad else "none")
raise SystemExit(1 if bad else 0)
