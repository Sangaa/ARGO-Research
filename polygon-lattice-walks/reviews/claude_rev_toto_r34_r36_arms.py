#!/usr/bin/env python3
"""Must-fail arms for claude_rev_toto_r34_r36_independent.py.

Each arm perturbs ONE independent route inside the certificate and requires the
certificate to go red. An arm that leaves it green means that check is not
load-bearing -- the certificate would pass with the route broken.

Arms are applied to the certificate's own independent routes, never to the subject
rounds, so nothing in the repository is edited. Exit 0 iff every arm fired.
"""
import sys, io, importlib.util, contextlib
from pathlib import Path
from fractions import Fraction as F

HERE = Path(__file__).resolve().parent
CERT = HERE / "claude_rev_toto_r34_r36_independent.py"
ROOT = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parent)

def fresh():
    spec = importlib.util.spec_from_file_location("cert_mod", CERT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def run(mod):
    """Run the certificate body, return (n_ok, fails)."""
    buf = io.StringIO()
    sys.argv = ["cert", ROOT]
    with contextlib.redirect_stdout(buf):
        try:
            mod.main()
        except SystemExit:
            pass
    return len(mod.OKS), list(mod.FAILS), buf.getvalue()

ARMS = []
def arm(name, prefix):
    def deco(fn):
        ARMS.append((name, prefix, fn)); return fn
    return deco

@arm("A1 R34 threshold route off by one", "R34/C1")
def _(m):
    orig = m.r34_optimal_by_threshold
    m.r34_optimal_by_threshold = lambda p, s, f, c, L: orig(p, s, f, c, L) + 1

@arm("A2 R34 posterior route swaps the two branches", "R34/C2")
def _(m):
    orig = m.r34_posteriors
    def swapped(p, s, f):
        pos, neg, prep = orig(p, s, f)
        return neg, pos, prep          # a real swap, not a no-op
    m.r34_posteriors = swapped


@arm("A2b R34 preparation probability route drops the false-positive mass", "R34/C2")
def _(m):
    orig = m.r34_posteriors
    def nofp(p, s, f):
        pos, neg, prep = orig(p, s, f)
        return pos, neg, p * s
    m.r34_posteriors = nofp

@arm("A3 R35 left-hand miss form uses d+1", "R35/C5")
def _(m):
    import math
    real = math.comb
    def fake(n, k):
        return real(n, k + 1) if (n, k) != (0, 0) and k + 1 <= n else real(n, k)
    m.comb = fake

@arm("A4 R36 renewal solver drops the initial wait", "R36/C8")
def _(m):
    orig = m.r36_delay_linear
    def broken(g, s):
        v = orig(g, s)
        return v - F(1, 2)
    m.r36_delay_linear = broken

@arm("A5 R36 closed form transcription perturbed", "R36/C8")
def _(m):
    orig = m.r36_delay_closed
    m.r36_delay_closed = lambda g, s: orig(g, s) * F(101, 100)

@arm("A6 R36 mechanical gaps replaced by clustered gaps", "R36/C10")
def _(m):
    m.r36_gaps = lambda T, mm: tuple([T - (mm - 1)] + [1] * (mm - 1))

def main():
    base = fresh(); n_ok, fails, _out = run(base)
    print(f"baseline: {n_ok} ok / {len(fails)} FAIL")
    if fails:
        print("baseline is not green; arms are meaningless. FAILED:", fails)
        sys.exit(2)
    bad = []
    for name, prefix, mutate in ARMS:
        m = fresh()
        mutate(m)
        n, f_, out = run(m)
        hit = [x for x in f_ if x.startswith(prefix)]
        inert = (n == n_ok and not f_)
        status = "FIRED" if hit else ("INERT-MUTATION" if inert else "NO-FIRE")
        print(f"{name:52s} -> {status:15s} ({n} ok / {len(f_)} FAIL"
              + (f", hit {prefix}" if hit else "") + ")")
        if not hit:
            bad.append((name, prefix, status, f_))
    print()
    if bad:
        for name, prefix, status, f_ in bad:
            print(f"ARM DID NOT FIRE: {name} -> expected a FAIL under {prefix}, "
                  f"status {status}, observed fails {f_}")
        sys.exit(1)
    print(f"all {len(ARMS)} arms fired")
    sys.exit(0)

if __name__ == "__main__":
    main()
