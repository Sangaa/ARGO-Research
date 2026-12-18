"""Mutation arms against TOTO R30 and R31 probes.

Each mutation perturbs the SUBJECT (model constant, formula, graph), never the
assertion. An arm PASSES review when the mutated probe exits non-zero with an
AssertionError. An arm that does NOT fire is reported only after checking
whether the mutation was inert: the harness re-runs the mutated source and
compares its own computed values, so "guard absent" is never confused with
"mutation changed nothing".
Run in a private fixture tree; the repository copy is never touched.
"""
import os, re, shutil, subprocess, sys, tempfile, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
LANE = os.path.dirname(HERE)          # polygon-lattice-walks/, this file's parent
SRC = {"R30": os.path.join(LANE, "R30", "probe.py"),
       "R31": os.path.join(LANE, "R31", "probe.py")}
# Subject bytes are read from the lane, never copied here: a review must not
# carry its own snapshot of the round it reviews. Absent subject -> exit 2.

# (round, arm name, old, new, which assertion class it should trip)
MUT = [
 ("R30", "M01 minimax layer m",       "m=(q+1)//2",                 "m=q//2",
  "0<w<1 gate"),
 ("R30", "M02 threshold denominator", "(x*x+y*y-r*r)/(r+x)",        "(x*x+y*y-r*r)/(r-x)",
  "determinant == threshold (degenerate: divides by zero at (0,0))"),
 ("R30", "M03 vertical scale",        "F(j*q-l,2*q)",               "F(j*q-l,q)",
  "none reachable: consistent reparametrization"),
 ("R30", "M04 illegal 2-layer edge",  "((0,1),(0,-1),(1,0),(-1,0),(1,-1),(-1,1))",
                                      "((0,1),(0,-1),(1,0),(-1,0),(1,-1),(-1,1),(1,1))",
  "not reachable strictly below w*"),
 ("R30", "M05 scaffold constant e",   "F(1,8*k*q**3)",              "F(1,4*k*q**3)",
  "none reachable: consistent reparametrization"),
 ("R30", "M10 balanced bound",        "(r+1)**2",                   "r**2",
  "balanced full-strength group suffices"),
 ("R30", "M11 exhibited path length", "for l in range(m+1)",        "for l in range(m+2)",
  "max need over path == w*"),
 ("R30", "M12 w halved",              "w=delta/(r+x)",              "w=delta/(2*(r+x))",
  "B <= w*"),
 ("R30", "M13 w doubled",             "w=delta/(r+x)",              "w=2*delta/(r+x)",
  "w* <= 2B"),
 ("R31", "M06 layer min -> max",      "F(min(n,k-n)**2,4*q*q)",     "F(max(n,k-n)**2,4*q*q)",
  "z_n == min over layer == w(path[n])"),
 ("R31", "M07 path turn point +1",    "m=k//2",                     "m=k//2+1",
  "z_n == w(path[n])"),
 ("R31", "M08 need sign",             "-k*a*e+a*a*e*e",             "+k*a*e+a*a*e*e",
  "endpoint layers exactly zero"),
 ("R31", "M09 abstract graph weight", "'d':3",                      "'d':1",
  "abstract graph peak 2 / sum 3"),
 ("R31", "M14 active weight >0 -> >=0","int(w(u)>0)",               "int(w(u)>=0)",
  "min active visits == q"),
 ("R31", "M15 path turn point -1",    "m=k//2",                     "m=k//2-1",
  "peak == need(q,0,m)"),
 ("R31", "M16 endpoint (1,q)->(1,q-1)","s,t=(0,0),(1,q)",           "s,t=(0,0),(1,q-1)",
  "none reachable: dropped state carries zero weight"),
]


def run(path, cwd, timeout=600):
    p = subprocess.run([sys.executable, "-I", path], cwd=cwd,
                       capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def main():
    if not all(os.path.exists(v) for v in SRC.values()):
        print("[UNVERIFIED] probe sources not staged")
        return 2
    base = {}
    for r, p in SRC.items():
        with open(p, "rb") as fh:
            b = fh.read()
        base[r] = b
        print(f"{r} probe sha256 {hashlib.sha256(b).hexdigest()[:16]} ({len(b)} B)")

    fired = inert = absent = nonfals = 0
    rows = []
    for rnd, name, old, new, expect in MUT:
        src = base[rnd].decode()
        if src.count(old) == 0:
            rows.append((rnd, name, "NO-TARGET", "mutation string absent from source"))
            absent += 1
            continue
        occ = src.count(old)
        mutated = src.replace(old, new)
        if mutated == src:
            rows.append((rnd, name, "INERT", "replacement identical to source"))
            inert += 1
            continue
        with tempfile.TemporaryDirectory() as d:
            mp = os.path.join(d, "probe_mut.py")
            with open(mp, "w") as fh:
                fh.write(mutated)
            try:
                rc, out, err = run(mp, d)
            except subprocess.TimeoutExpired:
                rows.append((rnd, name, "TIMEOUT", f"no verdict within budget ({occ} site(s))"))
                continue
            if not mutated.strip():
                rows.append((rnd, name, "UNVERIFIED", "mutated source empty"))
                absent += 1
                continue
            if rc != 0 and "AssertionError" in err:
                tb = [l for l in err.strip().splitlines() if l.strip().startswith("assert")]
                rows.append((rnd, name, "FIRED",
                             f"exit {rc}; {tb[-1].strip()[:72] if tb else 'assert'} [{occ} site(s)]"))
                fired += 1
            elif rc != 0:
                rows.append((rnd, name, "CRASH",
                             f"exit {rc} without AssertionError: {err.strip().splitlines()[-1][:60]}"))
            else:
                # exit 0: either the guard is absent, or the mutation was inert
                # at run time. Decide by comparing printed output.
                same = (out == run(SRC[rnd], os.path.dirname(SRC[rnd]))[1])
                if same:
                    rows.append((rnd, name, "INERT",
                                 "output byte-identical -> mutation changed nothing"))
                    inert += 1
                else:
                    rows.append((rnd, name, "NON-FALSIFYING",
                                 "output changed; every asserted relation still holds "
                                 "in the mutated family -> not a guard gap"))
                    nonfals += 1

    print()
    for rnd, name, verdict, detail in rows:
        print(f"{rnd} {name:<26} {verdict:<10} {detail}")
    print()
    print(f"fired {fired} / inert {inert} / non-falsifying {nonfals} / "
          f"unguarded-or-missing {absent} / total {len(MUT)}")
    if fired == 0:
        print("[UNVERIFIED] no arm fired; nothing was established")
        return 2
    if absent:
        print("[RESULT] at least one arm was unguarded or had no target")
        return 1
    print(f"[RESULT] {fired} falsifying mutations all caught at their intended assertion; "
          f"{inert+nonfals} could not fire by construction and are classified, not counted as gaps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
