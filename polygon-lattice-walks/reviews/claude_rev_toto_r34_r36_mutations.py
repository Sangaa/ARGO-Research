#!/usr/bin/env python3
"""Mutation arms against TOTO R34/R35/R36 probe.py.

Each arm copies the round's real probe into a throwaway directory, replaces exactly
one site, and requires the probe to exit NON-ZERO. The replacement count is asserted
first: a mutation that changed no site is reported INERT, never as a missing guard.
Nothing in the repository is modified.

Exit 0 iff every arm that changed a site fired, and no arm was inert.
"""
import sys, subprocess, tempfile, shutil
from pathlib import Path

# Default root: this file's GRANDPARENT (reviews/ -> polygon-lattice-walks/), so the
# script runs from any working directory, not only from the lane root.
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 \
    else Path(__file__).resolve().parent.parent

ARMS = [
    # (round, label, old, new, what guard should catch it)
    ("R34", "M1 optimal-cost formula takes the max branch cost, not the min",
     "formula=sum(min(c*(e[i]+n[i]),L*e[i]) for i in range(2))",
     "formula=sum(max(c*(e[i]+n[i]),L*e[i]) for i in range(2))",
     "assert min(costs)==formula<=min(c,p*L)"),
    ("R34", "M2 robust set uses any() instead of all()",
     "if all(a[i] or not e[i] for i in range(2))",
     "if any(a[i] or not e[i] for i in range(2))",
     "assert robust==[(1,1)]"),
    ("R34", "M3b no-signal bound tightened to half the no-signal optimum",
     "assert min(costs)==formula<=min(c,p*L)",
     "assert min(costs)==formula<=min(c,p*L)/2",
     "the <= min(c,pL) arm itself, tested by tightening"),
    ("R34", "M4 five copies become four in the false-independence term",
     "false_independence=p*s**5/(p*s**5+(1-p)*f**5)",
     "false_independence=p*s**4/(p*s**4+(1-p)*f**4)",
     "assert false_independence==F(256,257)"),
    ("R35", "M5 miss probability uses d+1 defects",
     "return F(comb(N-m,d),comb(N,d)) if N-m>=d else F(0)",
     "return F(comb(N-m,d+1),comb(N,d+1)) if N-m>=d+1 else F(0)",
     "the 7638 exact subset checks"),
    ("R35", "M6 incumbent error count shifted by one",
     "old=a-y+z; new=a-y+r-z",
     "old=a-y+z+1; new=a-y+r-z",
     "assert new-old==r-2*z"),
    ("R35", "M7 audit budget returns one more than the minimum",
     "return next(m for m in range(N+1) if miss(N,d,m)<=alpha)",
     "return next(m for m in range(N+1) if miss(N,d,m)<=alpha)+1",
     "assert miss(1000,d,m-1)>alpha"),
    ("R36", "M8 mechanical schedule replaced by a clustered one",
     "return tuple((i+1)*T//m-i*T//m for i in range(m))",
     "return tuple([T-(m-1)]+[1]*(m-1))",
     "assert delay(h,s)>=opt  /  assert max(a)-min(a)<=1"),
    ("R36", "M9 geometric tail not divided by (1-r**m)",
     "for j in range(1,m+1))/(1-r**m)",
     "for j in range(1,m+1))",
     "assert opt>=bound and (opt==bound)==(T%m==0)"),
    ("R36", "M10 lower bound uses (1-s) in place of (2-s)",
     "bound=F(T,m)*(2-s)/(2*s)-F(1,2)",
     "bound=F(T,m)*(1-s)/(2*s)-F(1,2)",
     "assert opt>=bound and (opt==bound)==(T%m==0)"),
    ("R36", "M11b block-balance tolerance tightened to 0",
     "assert max(a)-min(a)<=1",
     "assert max(a)-min(a)<=0",
     "the balance arm itself, tested by tightening"),
]

def run_probe(path, cwd):
    p = subprocess.run([sys.executable, "-I", str(path)], cwd=cwd,
                       capture_output=True, text=True, timeout=1200)
    return p.returncode, (p.stdout or "") + (p.stderr or "")

def main():
    # baseline: every real probe must be green before any arm means anything
    base = {}
    for r in ("R34", "R35", "R36"):
        src = ROOT / r / "probe.py"
        if not src.is_file():
            print(f"UNVERIFIED: {src} not found; pass the lane directory as argv[1]")
            sys.exit(2)
        rc, out = run_probe(src, ROOT / r)
        base[r] = rc
        print(f"baseline {r}: exit {rc}")
        if rc != 0:
            print(f"UNVERIFIED: {r} is not green at baseline; arms are meaningless")
            sys.exit(2)
    print()

    inert, nofire, fired = [], [], []
    tmp = Path(tempfile.mkdtemp(prefix="toto_arms_"))
    try:
        for i, (rnd, label, old, new, guard) in enumerate(ARMS):
            src = (ROOT / rnd / "probe.py").read_text(encoding="utf-8")
            n = src.count(old)
            if n != 1:
                print(f"{label:62s} -> INERT ({n} sites matched, expected 1)")
                inert.append((label, f"{n} sites"))
                continue
            d = tmp / f"arm{i}"; d.mkdir()
            tgt = d / "probe.py"
            tgt.write_text(src.replace(old, new, 1), encoding="utf-8")
            if tgt.read_text(encoding="utf-8") == src:
                print(f"{label:62s} -> INERT (text unchanged after replace)")
                inert.append((label, "text unchanged"))
                continue
            rc, out = run_probe(tgt, d)
            first = next((l for l in out.splitlines() if "Error" in l or "assert" in l), "")
            if rc != 0:
                print(f"{label:62s} -> FIRED (exit {rc})")
                print(f"{'':62s}    guard: {guard}")
                fired.append(label)
            else:
                print(f"{label:62s} -> NO-FIRE (exit 0) <-- guard did not catch it")
                print(f"{'':62s}    expected guard: {guard}")
                nofire.append((label, guard, out.strip().splitlines()[-1:] ))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\n{len(fired)} fired / {len(nofire)} no-fire / {len(inert)} inert")
    for l, g, tail in nofire:
        print(f"NO-FIRE: {l} -- {g}; probe still exited 0, last line {tail}")
    for l, why in inert:
        print(f"INERT:   {l} -- {why} (not evidence of a missing guard)")
    sys.exit(0 if not nofire and not inert else 1)

if __name__ == "__main__":
    main()
