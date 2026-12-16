"""Mutation arms against TOTO R22-R25 certificates.

Each arm mutates the SUBJECT (a copy of the probe, in its own fixture) so that a named
guard SHOULD fire, then reports whether it did.  An arm that does not fire is reported as
NOT_FIRED and investigated, never published as a missing guard: an inert mutation reported
as a gap is a false finding.  The tracked tree is never touched.
"""
import os, shutil, subprocess, sys, tempfile, hashlib
# Resolve the lane from this file's own location, never from an absolute path: a
# certificate that cannot run from a checkout of its own repository is not reproducible.
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = {
 "R22": [
  ("unique-diameter guard: move a grid point outside the anchor diameter",
   "(2,0),(-2,0)", "(4,0),(-2,0)", "assert max(dist)==36 / uniqueness"),
  ("orbit-collision guard: bucket on the r=1 law, where orbits provably collide",
   "l=law(s,3); sig=tuple(sorted(l.items()))", "l=law(s,1); sig=tuple(sorted(l.items()))",
   "assert sig not in buckets or buckets[sig]==can"),
  ("weighted witness: make the two mass vectors identical",
   "wa,wb=weights((1,1,1)),weights((1,1,-1))", "wa,wb=weights((1,1,1)),weights((1,1,1))",
   "assert wlaw(wa,3)!=wlaw(wb,3)"),
  ("anchor-order averaging: drop the reversed anchor ordering",
   "for x,y in ((a,b),(b,a))", "for x,y in ((a,b),)",
   "crosscheck d<->l correspondence"),
  ("INERT CONTROL: rename an unused helper (must NOT fire)",
   "def project(s,c):", "def project_unused(s,c):", "nothing -- helper is never called"),
 ],
 "R23": [
  ("mirror construction: move P- off the reflection",
   "q=(p[0],-p[1])", "q=(p[0],-p[1]*3)", "assert max|dp-dq| == h"),
  ("scalene guard: make the anchor triangle isosceles",
   "h=Q(1,2**k);c=(Q(1,2),h)", "h=Q(1,2**k);c=(Q(1),h)",
   "assert len(set(signature(anchors)))==3"),
  ("trilateration formula: drop the factor 2 in the x inverse",
   "x=(d[0]-d[1]+L*L)/(2*L)", "x=(d[0]-d[1]+L*L)/(L)", "assert locate(dp,...)==p"),
  ("gain sharpness: feed the inverse the wrong anchor height",
   "x,y=locate(tuple(u+v for u,v in zip(base,e)),Q(2),cc,hh)",
   "x,y=locate(tuple(u+v for u,v in zip(base,e)),Q(2),cc,hh*2)",
   "assert |y-target|<=eta/hh and max(gains)==1/hh"),
 ],
 "R24": [
  ("area identity: drop a term from the cross product",
   "return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])",
   "return (b[0]-a[0])*(c[1]-a[1])", "assert n*D==sum(area2^2)"),
  ("centering: divide by n-1 instead of n",
   "F(sum(q[i] for q in a),n)", "F(sum(q[i] for q in a),n-1)",
   "assert s==(2,0,2h^2/3)"),
  ("determinant sign: a*c+b*b",
   "return a*c-b*b", "return a*c+b*b", "assert 4*D<=T*T"),
  ("shared-reading contrast: use e1 instead of e0 in the second contrast",
   "F(e[0]-e[2],2)", "F(e[1]-e[2],2)", "assert cov==(1/2,1/4,1/2)"),
 ],
 "R25": [
  ("baseline: drop the SPD baseline I from the greedy",
   "    s=(1,0,1);chosen=[]", "    s=(0,0,0);chosen=[]",
   "assert score(s)==4 / c[0]==0"),
  ("greedy direction: minimise instead of maximise",
   "        j=max((i for i in range(len(items)) if i not in chosen)",
   "        j=min((i for i in range(len(items)) if i not in chosen)",
   "assert c[0]==0 and score(s)==4"),
  ("PSD hypothesis: inject a non-PSD increment into the log-det family",
   "items=((4,0,0),(0,0,3),(1,1,1),(4,-2,1),(2,0,2))",
   "items=((4,0,0),(0,0,3),(1,2,1),(4,-2,1),(2,0,2))",
   "assert det(x+Si)det(y)>=det(y+Si)det(x)"),
  ("finite-k exponent: drop the (k-1)^k correction",
   "assert det(s)**(k**k)>=o**(k**k-(k-1)**k)", "assert det(s)**(k**k)>=o**(k**k)",
   "the guarantee's own exponent"),
 ],
}

def preflight():
    missing=[r for r in ARMS if not os.path.isfile(os.path.join(SRC,r,"probe.py"))]
    if missing:
        print(f"UNVERIFIED: no probe.py for {missing} under {SRC}; nothing was measured")
        sys.exit(2)

def run(path, cwd):
    p = subprocess.run([sys.executable,"-I","-B",path], cwd=cwd,
                       capture_output=True, text=True, timeout=900)
    return p.returncode, p.stdout, p.stderr

def main():
    preflight()
    total=fired=inert=0; rows=[]
    base=tempfile.mkdtemp(prefix="toto_mut_")
    try:
        for rnd, arms in ARMS.items():
            src=os.path.join(SRC,rnd,"probe.py")
            original=open(src).read()
            # control: unmutated copy in the fixture must exit 0 and reproduce the log
            fx=os.path.join(base,rnd,"_control"); os.makedirs(fx)
            shutil.copy(src, os.path.join(fx,"probe.py"))
            rc,out,err=run(os.path.join(fx,"probe.py"), fx)
            logged=open(os.path.join(SRC,rnd,"probe.log")).read()
            rows.append((rnd,"CONTROL unmutated copy in fixture", rc,
                         "exit 0 + log byte-identical" if (rc==0 and out==logged) else "DEVIATED",
                         "n/a"))
            assert rc==0 and out==logged, f"{rnd}: fixture control deviated"
            for i,(desc,old,new,target) in enumerate(arms,1):
                total+=1
                if original.count(old)!=1:
                    rows.append((rnd,desc,None,
                        f"MUTATION NOT APPLIED (pattern occurs {original.count(old)}x)",target))
                    continue
                fx=os.path.join(base,rnd,f"arm{i}"); os.makedirs(fx)
                mp=os.path.join(fx,"probe.py")
                open(mp,"w").write(original.replace(old,new,1))
                # prove the mutation changed the file
                assert hashlib.sha256(open(mp,'rb').read()).hexdigest() != \
                       hashlib.sha256(original.encode()).hexdigest()
                rc,out,err=run(mp,fx)
                is_assert = "AssertionError" in err
                verdict = ("FIRED (AssertionError)" if (rc!=0 and is_assert)
                           else f"FIRED (exit {rc}, {err.strip().splitlines()[-1][:60] if err.strip() else 'no stderr'})"
                                if rc!=0 else "NOT_FIRED (exit 0)")
                if rc!=0: fired+=1
                else: inert+=1
                rows.append((rnd,desc,rc,verdict,target))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    w=max(len(r[1]) for r in rows)
    for rnd,desc,rc,verdict,target in rows:
        print(f"{rnd}  {desc:<{w}}  {verdict}")
        if target!="n/a": print(f"      target guard: {target}")
    print(f"\narms={total} fired={fired} did-not-fire={inert}")
    return 0

if __name__=="__main__":
    sys.exit(main())
