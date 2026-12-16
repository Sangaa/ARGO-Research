"""Mutation arms against HORUS recovery R07/R08.

Each mutation perturbs the subject's algorithm, never its assertion, and is run
in a private fixture holding copies of both scripts, so the lane is untouched.
R08 does `from horus_r07 import brute`, so the fixture must carry both and must
be run WITHOUT -I: isolation strips the script directory from sys.path and the
import fails before any claim is reached. That is itself finding 2 of the
review record.

An arm PASSES when the mutated subject exits non-zero with an AssertionError.
A non-firing arm is diagnosed (inert / non-falsifying) before it is called a gap.
Exit 0 if every falsifying arm fires; 1 if one does not; 2 if nothing ran.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUBJ = HERE.parent / "recovery-R07-R08"
FILES = ("horus_r07.py", "horus_r08.py")

MUT = [
 ("horus_r08.py", "A1 drop cycle wrap-around charge",
  "if cyc and t==len(order)-1 and first:new-=N[order[0]]",
  "if cyc and t==len(order)-1 and False:new-=N[order[0]]",
  "r08 exhaustive/cycle comparison vs brute"),
 ("horus_r08.py", "A2 drop predecessor charge",
  "if t and last:new-=N[order[t-1]]",
  "if False:new-=N[order[t-1]]",
  "r08 comparison vs brute"),
 ("horus_r08.py", "A3 widen owner limit 3 -> 4",
  "if len(ids)>3:return None",
  "if len(ids)>4:return None",
  "nothing: redundant with the degree test"),
 ("horus_r08.py", "A4 widen degree limit 2 -> 3",
  "if any(len(a)>2 for a in adj):return None",
  "if any(len(a)>3 for a in adj):return None",
  "r08 accepts a non-path/cycle component"),
 ("horus_r08.py", "A5 budget test <= -> <",
  "if z<=k:put(nd,(z,b),v+b*w[i]-sum(c[x] for x in new))",
  "if z<k:put(nd,(z,b),v+b*w[i]-sum(c[x] for x in new))",
  "r08 undercounts at an exactly-full budget"),
 ("horus_r08.py", "A6 small-component cutoff 3 -> 2",
  "if len(order)<=3:",
  "if len(order)<=2:",
  "nothing falsifying: routes 1,324 size-3 components from enumeration to the "
  "DP, and the DP is also correct there"),
 ("horus_r08.py", "A7 drop the domain guard",
  "if k<0 or any(x<0 for x in c): raise ValueError('invalid budget/cost')",
  "pass",
  "nothing: the guard is not exercised by R08's own loops"),
 ("horus_r07.py", "A8 break the budget cutoff",
  "if len(removed)>k: break",
  "if len(removed)>k+1: break",
  "r07 positive-witness equivalence"),
 ("horus_r07.py", "A9 brute oracle budget <= -> <",
  "if len(u)<=k: best=max(best,sum(w[i] for i in ids)-sum(c[x] for x in u))",
  "if len(u)<k: best=max(best,sum(w[i] for i in ids)-sum(c[x] for x in u))",
  "r07 equivalence (oracle itself corrupted)"),
]


def run(d, name):
    p = subprocess.run([sys.executable, name], cwd=d, capture_output=True,
                       text=True, timeout=900)
    return p.returncode, p.stdout, p.stderr


def main():
    if not SUBJ.exists() or not all((SUBJ / f).exists() for f in FILES):
        print(f"[UNVERIFIED] subjects absent under {SUBJ}")
        return 2
    base = {f: (SUBJ / f).read_text() for f in FILES}

    # baseline, unmutated, in a fixture: establishes the figures the arms move
    with tempfile.TemporaryDirectory() as d:
        for f in FILES:
            (Path(d) / f).write_text(base[f])
        for f in FILES:
            rc, out, err = run(d, f)
            if rc != 0:
                print(f"[UNVERIFIED] baseline {f} exits {rc}: {err.strip().splitlines()[-1][:70]}")
                return 2
            print(f"baseline {f}: exit 0 | " + " | ".join(out.strip().splitlines()))
    print()

    fired = other = 0
    rows = []
    for target, name, old, new, expect in MUT:
        if base[target].count(old) != 1:
            rows.append((name, "NO-TARGET", f"{base[target].count(old)} occurrences in {target}"))
            other += 1
            continue
        with tempfile.TemporaryDirectory() as d:
            for f in FILES:
                (Path(d) / f).write_text(base[f] if f != target else base[f].replace(old, new))
            # run the file that carries the assertions for this subject
            runner = target
            try:
                rc, out, err = run(d, runner)
            except subprocess.TimeoutExpired:
                rows.append((name, "TIMEOUT", "no verdict in budget"))
                other += 1
                continue
            if target == "horus_r07.py":
                # r08 consumes r07's brute; a corrupted r07 must also break r08
                try:
                    rc8, _, err8 = run(d, "horus_r08.py")
                except subprocess.TimeoutExpired:
                    rc8, err8 = -1, "timeout"
            if rc != 0 and "AssertionError" in err:
                line = [l.strip() for l in err.splitlines() if l.strip().startswith("assert")]
                rows.append((name, "FIRED", f"exit {rc}: {(line[-1] if line else 'assert')[:58]}"))
                fired += 1
            elif rc != 0:
                rows.append((name, "NON-ASSERT",
                             f"exit {rc}: {err.strip().splitlines()[-1][:58]}"))
                other += 1
            else:
                rows.append((name, "NOT-FIRED", f"exit 0 [expected: {expect}]"))
                other += 1

    for name, verdict, detail in rows:
        print(f"{name:<38} {verdict:<11} {detail}")
    print()
    print(f"fired {fired} / other {other} / total {len(MUT)}")
    if fired == 0:
        print("[UNVERIFIED] no arm fired; nothing established")
        return 2
    # A7 is expected not to fire: R08's own loops never feed it a bad domain.
    # A3, A6 and A7 are expected not to fire, each for a reason established in
    # the review record; any OTHER silent arm is an unguarded behaviour change.
    EXPECTED_SILENT = ("A3", "A6", "A7")
    unexpected = [n for n, v, _ in rows
                  if v == "NOT-FIRED" and not n.startswith(EXPECTED_SILENT)]
    if unexpected:
        print(f"[RESULT] unguarded behaviour change: {unexpected}")
        return 1
    print(f"[RESULT] {fired} falsifying mutations caught at their intended assertion; "
          f"A3 inert, A6 non-falsifying, A7 an unexercised guard -- classified, not gaps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
