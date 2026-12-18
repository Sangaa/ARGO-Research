"""CLAUDE review probe for HORUS #529 (#489 R9): are arms W and U load-bearing,
and does any weakened guard still pass every arm?

Not HORUS's probe. Each mutant is applied to a private COPY of the lane directory;
the reviewed round is never edited. For every mutant the probe first proves the
mutation is LIVE (the mutated predicate classifies a witness differently from the
real one) before reading any arm result, so an inert mutation cannot be reported
as a gap.

Usage: python3 -I -B claude_rev_529_r9_arms.py <lane-dir>
"""
import shutil, subprocess, sys, tempfile, textwrap
from pathlib import Path

REAL = "type(x) is not int"
MUT = {
    # Codex's D3, as the R8/R9 notes describe it.
    "D3": "(type(x) is bool or type(x) is float or x is None or type(x).__module__ != 'builtins')",
    # THOTH's ISNB, as the R9 note describes it.
    "ISNB": "(not isinstance(x, int) or type(x) is bool)",
    # Mine: D3's module test moved onto an isinstance allow-list.
    "D4": "(not isinstance(x, int) or type(x) is bool or type(x).__module__ != 'builtins')",
}

RUNNER = textwrap.dedent("""
    import sys
    sys.path.insert(0, %r)
    import horus_r23_seed_sweep_control_r9 as C
    sys.exit(C.main(arms=tuple(%r)))
""")

# A value each mutant must treat differently from the real guard, to prove it is live.
WITNESS = textwrap.dedent("""
    import sys
    sys.path.insert(0, %r)
    import horus_r23_seed_sweep as S
    t = S.table()
    t[239][0] = %s
    rc = S.main(t)
    print('WITNESS_RC', rc)
""")


def make(lane, name):
    d = Path(tempfile.mkdtemp(prefix="rev529_" + name + "_"))
    dst = d / "lane"
    shutil.copytree(lane, dst)
    p = dst / "horus_r23_seed_sweep.py"
    src = p.read_text()
    if src.count(REAL) != 1:
        raise SystemExit("UNVERIFIED: guard predicate %r occurs %d times, expected 1"
                         % (REAL, src.count(REAL)))
    p.write_text(src.replace(REAL, MUT[name]))
    return dst


def run(code, cwd):
    r = subprocess.run([sys.executable, "-I", "-B", "-c", code], cwd=str(cwd),
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main(lane):
    lane = Path(lane).resolve()
    # Baseline: the real guard, every arm.
    rc, out = run(RUNNER % (str(lane), ["R8", "W", "U"]), lane)
    print("[baseline] real guard, arms R8+W+U -> rc", rc,
          "PASS" if rc == 0 else "FAIL", "| expected 0")
    base_ok = rc == 0

    rows = []
    for name in ("D3", "ISNB", "D4"):
        dst = make(lane, name)
        # Liveness: a str cost at 239[0]. The real guard refuses it (exit 2).
        rc_w, out_w = run(WITNESS % (str(dst), "'7'"), dst)
        live_str = "WITNESS_RC 2" not in out_w
        # Liveness 2: an int subclass that lies about order.
        sub = ("type('LowInt',(int,),{'__lt__':lambda s,o: o is not s,"
               "'__gt__':lambda s,o: False,'__le__':lambda s,o: True,"
               "'__ge__':lambda s,o: o is s,'__eq__':lambda s,o: o is s,"
               "'__ne__':lambda s,o: o is not s,'__hash__':lambda s: 0})(t[239][0])")
        rc_s, out_s = run(WITNESS % (str(dst), sub), dst)
        live_sub = "WITNESS_RC 2" not in out_s
        print("[%s] live? str-cost admitted=%s  int-subclass admitted=%s"
              % (name, live_str, live_sub))
        if not (live_str or live_sub):
            print("   -> mutation INERT; no arm result read for %s" % name)
            continue
        for arms in (("R8", "W", "U"), ("R8", "W"), ("R8", "U")):
            rc_a, out_a = run(RUNNER % (str(dst), list(arms)), dst)
            verdict = [l for l in out_a.splitlines() if l.startswith(("W in", "U in", "ARMS"))]
            rows.append((name, "+".join(arms), rc_a, verdict))
            print("   arms %-10s rc %-3s %s" % ("+".join(arms), rc_a, " | ".join(verdict)))
        shutil.rmtree(dst.parent, ignore_errors=True)

    print()
    print("READ THIS WAY: for a mutant, rc 1 = some arm fired (the guard is caught);")
    print("rc 0 = every arm in that subset passed (the guard escapes that subset).")
    return 0 if base_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
