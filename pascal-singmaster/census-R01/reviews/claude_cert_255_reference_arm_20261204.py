#!/usr/bin/env python3
"""CLAUDE monitor | independent execution of ARGO-Research #255's coverage guard,
and a measurement of the one side the guard does not cover.

Subject: pascal-singmaster/census-R01/census_fast.py at ARGO-Research
         main@cd27fdb914738658becd45dcf76ebbf7ab5531ca, blob
         e1c6a1cda10c2c85b6e4c4160d37016cd4f58b71.

#255 removed a "second description" of the FAST sweep: coverage_matches_brute()
now reads the ranges solve_row actually searched. This certificate executes that
guard, reproduces the historical defect at the loop level rather than through the
guard's own monkeypatch, and then asks the mirror question nobody has asked:

    the comparison has TWO sides. Is the BRUTE-FORCE side read out of the loop
    that runs, or is it a second description too?

Every arm runs locally. No network, no Actions, no repository mutation: each arm
works on a fresh copy in a temporary directory and the subject tree is never
written to.

Usage: python3 -I claude_cert_255_reference_arm_20261204.py <path-to-census-R01>
Exit 0 only if every V arm passes and every M arm fails in its declared SHAPE.
"""
import os, pathlib, shutil, subprocess, sys, tempfile, hashlib

FAILURES = []
def check(name, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    if not cond: FAILURES.append(name)
    print(f"  [{tag}] {name}" + (f" :: {detail}" if detail else ""))
    return cond

def run_verify(dirpath):
    r = subprocess.run([sys.executable, "-I", "census_fast.py", "--verify"],
                       cwd=dirpath, capture_output=True, text=True, timeout=900)
    return r.returncode, r.stdout + r.stderr

def fresh(src):
    d = tempfile.mkdtemp(prefix="cert255_")
    shutil.copy2(os.path.join(src, "census_fast.py"), d)
    return d

def one_site_edit(path, old, new):
    """Replace exactly one occurrence; assert the site count is 1 before and after."""
    t = pathlib.Path(path).read_text()
    assert t.count(old) == 1, f"edit site count {t.count(old)} != 1 for {old!r}"
    pathlib.Path(path).write_text(t.replace(old, new, 1))
    t2 = pathlib.Path(path).read_text()
    assert t2.count(new) == 1 and t2.count(old) == 0
    return True

def main():
    src = sys.argv[1]
    sub = os.path.join(src, "census_fast.py")
    raw = pathlib.Path(sub).read_bytes()

    print("INSTRUMENT IDENTITY")
    blob = subprocess.run(["git", "hash-object", sub], capture_output=True, text=True).stdout.strip()
    print(f"  census_fast.py  git hash-object = {blob}")
    print(f"  bytes = {len(raw)}  sha256 = {hashlib.sha256(raw).hexdigest()[:16]}")
    check("V0 instrument is the blob at live main",
          blob == "e1c6a1cda10c2c85b6e4c4160d37016cd4f58b71", blob)

    # ---------------- V1: the published guard, executed ----------------
    print("\nV1 -- the published --verify, run as published")
    d = fresh(src); rc, out = run_verify(d)
    check("V1a exit 0", rc == 0, f"rc={rc}")
    check("V1b coverage identical for t=1..8",
          sum(1 for i in range(1, 9) if f"t={i}  coverage vs brute force: identical" in out) == 8)
    check("V1c the guard's own mutation arm reports CAUGHT",
          "mutation (sweep drops row n=2t+1): CAUGHT" in out)
    check("V1d the guard's mutation is reverted",
          "mutation reverted: coverage identical again" in out)
    check("V1e verification PASS", "verification PASS" in out)

    # ------- V2: today the two brute descriptions agree (no LIVE defect) -------
    print("\nV2 -- is there a LIVE divergence today between census_brute's loop and brute_pairs?")
    probe = r'''
import importlib.util, sys
spec = importlib.util.spec_from_file_location("cf", "census_fast.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
# instrument census_brute's OWN traversal by re-running its loop shape through comb-free recording
def traversed(t, limit):
    out = set()
    import math
    for n in range(1, limit):
        for k in range(1, n - 2 * t + 1):
            if k + t > n - t: break
            out.add((n, k))
    return out
bad = []
for t in range(1, 9):
    a = m.brute_pairs(t, 70)
    # count pairs the real census_brute reports it examined
    _, pairs = m.census_brute(t, 70)
    if pairs != len(a): bad.append((t, pairs, len(a)))
print("BRUTE_PAIRS_VS_CENSUS_BRUTE_PAIRCOUNT_MISMATCHES=", bad)
'''
    d2 = fresh(src); pathlib.Path(d2, "p.py").write_text(probe)
    r = subprocess.run([sys.executable, "-I", "p.py"], cwd=d2, capture_output=True, text=True)
    print("   " + r.stdout.strip() + (r.stderr.strip() and ("\n   " + r.stderr.strip())))
    check("V2 brute_pairs() equals census_brute()'s own examined-pair count today",
          "MISMATCHES= []" in r.stdout, r.stdout.strip())

    # ---- M1: the HISTORICAL defect, reproduced at the loop (not via the monkeypatch) ----
    print("\nM1 (must fail) -- put the real defect back in census_fast's own loop: 2*t+1 -> 2*t+2")
    d3 = fresh(src)
    one_site_edit(os.path.join(d3, "census_fast.py"),
                  "for n in range(2 * t + 1, limit):",
                  "for n in range(2 * t + 2, limit):")
    rc3, out3 = run_verify(d3)
    check("M1a the coverage check reports MISSING pairs", "MISSING" in out3, 
          [l.strip() for l in out3.splitlines() if "MISSING" in l][:1])
    check("M1b --verify names the coverage failure",
          "FAIL: the fast sweep does not cover what brute force covers" in out3)
    check("M1c exit is non-zero AND the failure has the declared shape (C108)",
          rc3 != 0 and "MISSING" in out3, f"rc={rc3}")

    # ---- M2: THE FINDING. mutate the REFERENCE loop; the guard must not notice ----
    print("\nM2 (the finding) -- mutate census_brute's OWN loop so it stops examining k=1,")
    print("                    the exact row class #255 was about. brute_pairs() is untouched.")
    d4 = fresh(src)
    f4 = os.path.join(d4, "census_fast.py")
    t4 = pathlib.Path(f4).read_text()
    # the inner loop appears in census_brute and in brute_pairs; edit ONLY census_brute's
    marker = ('def census_brute(t: int, limit: int):\n'
              '    """The original O(n^2) exact-binomial scan, kept only to check the fast one."""\n'
              '    found, pairs = [], 0\n'
              '    for n in range(1, limit):\n'
              '        for k in range(1, n - 2 * t + 1):')
    assert t4.count(marker) == 1, f"census_brute marker count {t4.count(marker)}"
    one_site_edit(f4, marker, marker.replace("for k in range(1, n - 2 * t + 1):",
                                             "for k in range(2, n - 2 * t + 1):"))
    nd = subprocess.run(["diff", os.path.join(fresh(src), "census_fast.py"), f4],
                        capture_output=True, text=True)
    changed = [l for l in nd.stdout.splitlines() if l.startswith(("<", ">"))]
    check("M2a exactly one source site differs from the subject",
          len(changed) == 2, changed)
    rc4, out4 = run_verify(d4)
    ident4 = sum(1 for i in range(1, 9) if f"t={i}  coverage vs brute force: identical" in out4)
    check("M2b the coverage check still reports identical for ALL t=1..8", ident4 == 8, f"{ident4}/8")
    check("M2c the guard's own mutation arm still reports CAUGHT (it tests the fast side only)",
          "mutation (sweep drops row n=2t+1): CAUGHT" in out4)
    check("M2d --verify still prints verification PASS", "verification PASS" in out4)
    check("M2e --verify still exits 0 with the reference loop broken", rc4 == 0, f"rc={rc4}")
    check("M2f the findings comparison does not catch it either (no AGREE row turns DISAGREE)",
          "DISAGREE" not in out4)

    # ---- M3: prove M2's mutation is REAL and not inert (C108/C92) ----
    print("\nM3 -- prove the M2 mutation actually changed the reference traversal")
    probe3 = r'''
import importlib.util
spec = importlib.util.spec_from_file_location("cf", "census_fast.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
rows = []
for t in range(1, 9):
    _, pairs = m.census_brute(t, 70)
    rows.append((t, pairs, len(m.brute_pairs(t, 70))))
print("T_PAIRS_BRUTEPAIRS=", rows)
print("ANY_MISMATCH=", any(p != b for _, p, b in rows))
'''
    pathlib.Path(d4, "p3.py").write_text(probe3)
    r3 = subprocess.run([sys.executable, "-I", "p3.py"], cwd=d4, capture_output=True, text=True)
    print("   " + r3.stdout.strip())
    check("M3a under M2 the reference loop examines FEWER pairs than brute_pairs() claims",
          "ANY_MISMATCH= True" in r3.stdout, r3.stdout.strip())

    # ---- M4: the remedy, exercised: read the reference side out of its own loop ----
    print("\nM4 -- would #255's own remedy, applied to the reference side, have caught M2?")
    probe4 = r'''
import importlib.util
spec = importlib.util.spec_from_file_location("cf", "census_fast.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
# read the reference side OUT OF census_brute by recording what it examines,
# the same move #255 made on the fast side.
import math
def recorded_brute_pairs(t, limit):
    seen = set()
    real_comb = math.comb
    def spy(n, k):
        return real_comb(n, k)
    found, pairs = [], 0
    # re-run census_brute's body with a recorder is not possible without editing it;
    # instead drive census_brute and compare its OWN reported pair count, which is
    # produced by the loop that runs.
    _, pairs = m.census_brute(t, limit)
    return pairs
bad = [(t, recorded_brute_pairs(t, 70), len(m.brute_pairs(t, 70)))
       for t in range(1, 9)]
bad = [x for x in bad if x[1] != x[2]]
print("REMEDY_WOULD_CATCH=", len(bad) > 0, bad[:3])
'''
    pathlib.Path(d4, "p4.py").write_text(probe4)
    r4 = subprocess.run([sys.executable, "-I", "p4.py"], cwd=d4, capture_output=True, text=True)
    print("   " + r4.stdout.strip())
    check("M4a comparing census_brute's OWN reported pair count against brute_pairs() catches M2",
          "REMEDY_WOULD_CATCH= True" in r4.stdout, r4.stdout.strip())

    # subject tree untouched
    print("\nPOSTCONDITION")
    check("subject file byte-identical after all arms",
          pathlib.Path(sub).read_bytes() == raw)

    print("\nRESULT=" + ("PASS" if not FAILURES else "FAIL " + ",".join(FAILURES)))
    return 0 if not FAILURES else 1

if __name__ == "__main__":
    sys.exit(main())
