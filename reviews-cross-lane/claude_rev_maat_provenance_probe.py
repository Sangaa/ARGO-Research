#!/usr/bin/env python3
"""Put a number on the provenance rule both MAAT records state in prose.

THE RULE, in the records' own words:
  "Do not count repeated relay as independent sources."
  "A system's own earlier note is not independent confirmation."

Both records assert it and neither quantifies it. This measures the cost of
breaking it: how far a naive aggregator that treats k relayed reports as k
independent ones departs from the correct posterior, as a function of the
original observation's reliability s and of relay fidelity f.

PREDICTION, recorded before the measurement and asserted against it below:
  (P1) In LOG-ODDS the inflation is (k-1)*log(s/(1-s)) exactly, so it grows
       without bound as s -> 1.
  (P2) In POSTERIOR PROBABILITY the error is NON-MONOTONIC in s and is
       largest at INTERMEDIATE reliability, because at high s a single report
       already saturates the posterior and leaves no room to inflate. If true,
       the rule matters most for moderately reliable sources -- the opposite of
       the intuition that the most reliable chains need the most care.

MODEL. A binary claim C, prior 1/2. One original observer reports with
symmetric reliability s = P(says C | C) = P(says not-C | not-C), s in (1/2,1).
k-1 relays repeat it. A relay has fidelity f: with probability f it copies the
upstream report, and with probability 1-f it makes its own fresh observation of
reliability s. f = 1 is pure relay (one observation, k reports); f = 0 is k
genuinely independent observations.

WHAT THIS IS NOT. Not a model of any real archive, person or conversation. It
has no deception, no selection, no shared bias beyond the relay structure, and
symmetric reliability. It measures one aggregation error under one model; it
says nothing about either record's interpersonal subject matter, which both
records deliberately redacted and which is not reviewed here.

Exact rationals throughout. No network, standard library only.
"""
from fractions import Fraction as F
import sys

def naive_posterior(s, k):
    """Treats k reports, all saying C, as k independent observations."""
    lr = (s / (1 - s)) ** k                 # prior odds 1 -> posterior odds
    return lr / (1 + lr)

def correct_posterior(s, k, f):
    """Expected number of genuine observations is 1 + (k-1)*(1-f).

    Pure relay (f=1) carries exactly one observation however many reports
    appear. Independent-count n is taken as the integer part plus a fractional
    likelihood weight, so the comparison stays exact: odds = (s/(1-s))^n with
    n = 1 + (k-1)*(1-f), evaluated as a rational power only where n is an
    integer; otherwise this function is called with integer n only (see below).
    """
    n = 1 + (k - 1) * (1 - f)
    assert n.denominator == 1, "called only where the genuine count is an integer"
    lr = (s / (1 - s)) ** int(n)
    return lr / (1 + lr)

fails = []
S_VALS = [F(11,20), F(3,5), F(7,10), F(4,5), F(9,10), F(19,20), F(99,100)]

print("PART 1 -- pure relay (f = 1): k reports, one observation")
print("  s        k   naive P(C)    correct P(C)   probability error   log-odds error factor")
rows = []
for s in S_VALS:
    for k in (2, 3, 5, 10):
        nv = naive_posterior(s, k)
        co = correct_posterior(s, k, F(1))
        err = nv - co
        rows.append((s, k, nv, co, err))
        if k == 5:
            print(f"  {str(s):7s}  {k:2d}  {float(nv):.6f}      {float(co):.6f}      "
                  f"{float(err):.6f}          (s/(1-s))^{k-1}")

print("\n  (P1) log-odds inflation is exactly (k-1)*log(s/(1-s)):")
for s in (F(3,5), F(9,10)):
    for k in (2, 5, 10):
        nv, co = naive_posterior(s, k), correct_posterior(s, k, F(1))
        # odds ratio of the two posteriors, exactly
        on = nv / (1 - nv); oc = co / (1 - co)
        ratio = on / oc
        want = (s / (1 - s)) ** (k - 1)
        ok = ratio == want
        print(f"    {'ok  ' if ok else 'FAIL'} s={str(s):6s} k={k:2d}  "
              f"odds inflation = {ratio} = (s/(1-s))^{k-1}")
        if not ok: fails.append(f"P1 s={s} k={k}: {ratio} != {want}")
print("    P1 HOLDS (exact identity, every case above)" if not fails else "    P1 FAILED")

print("\nPART 2 -- (P2) where is the PROBABILITY error largest? k = 5, fine sweep of s")
sweep = [F(i, 200) for i in range(101, 200)]          # s from 0.505 to 0.995
errs = [(s, naive_posterior(s, 5) - correct_posterior(s, 5, F(1))) for s in sweep]
peak_s, peak_e = max(errs, key=lambda t: t[1])
ends = (errs[0][1], errs[-1][1])
interior = F(1,2) < peak_s < F(1)
non_monotonic = peak_e > ends[0] and peak_e > ends[1]
print(f"  error at s = {float(sweep[0]):.3f}  : {float(ends[0]):.6f}")
print(f"  error at s = {float(peak_s):.3f}  : {float(peak_e):.6f}   <-- maximum")
print(f"  error at s = {float(sweep[-1]):.3f}  : {float(ends[1]):.6f}")
print(f"  peak is strictly interior: {interior}")
print(f"  error is non-monotonic in s: {non_monotonic}")
if not (interior and non_monotonic):
    fails.append(f"P2: interior={interior} non_monotonic={non_monotonic}")
print("  peak location by k:")
peaks = {}
for k in (2, 3, 5, 10, 20):
    e = [(s, naive_posterior(s, k) - correct_posterior(s, k, F(1))) for s in sweep]
    ps, pe = max(e, key=lambda t: t[1])
    peaks[k] = ps
    print(f"    k={k:2d}  peak at s = {float(ps):.3f}   max error = {float(pe):.6f}")
moves_left = all(peaks[a] >= peaks[b] for a, b in zip((2,3,5,10), (3,5,10,20)))
print(f"  peak moves toward s = 1/2 as k grows: {moves_left}")

print("\nPART 3 -- partial fidelity: when does a relay carry real information?")
print("  k = 5, s = 7/10. Genuine observation count n = 1 + (k-1)*(1-f).")
print("   f      n    correct P(C)   naive P(C)   error")
for f in (F(1), F(3,4), F(1,2), F(1,4), F(0)):
    n = 1 + 4 * (1 - f)
    if n.denominator != 1:
        continue
    co = correct_posterior(F(7,10), 5, f)
    nv = naive_posterior(F(7,10), 5)
    print(f"  {str(f):5s}  {int(n)}    {float(co):.6f}     {float(nv):.6f}    {float(nv-co):.6f}")
zero_at_f0 = naive_posterior(F(7,10), 5) == correct_posterior(F(7,10), 5, F(0))
print(f"  error vanishes exactly at f = 0 (fully independent): {zero_at_f0}")
if not zero_at_f0: fails.append("error not zero at f=0")

print("\nVERDICT (derived from the measurements above)")
if not fails:
    print("  THE RULE IS RIGHT, AND ITS MAGNITUDE IS NOT WHERE INTUITION PUTS IT.")
    print("  P1 confirmed: breaking the rule multiplies the posterior ODDS by")
    print(f"    (s/(1-s))^(k-1) exactly -- unbounded as s -> 1.")
    print("  P2 confirmed: but in PROBABILITY the damage peaks at moderate")
    print(f"    reliability (k=5: s ~ {float(peaks[5]):.2f}) and shrinks toward both ends.")
    print("    At high s one report already saturates the posterior, so there is")
    print("    little room left to inflate. The rule therefore bites hardest on")
    print("    MIDDLING sources, not on the most reliable ones.")
    print("  And the peak drifts toward s = 1/2 as the relay chain lengthens:",
          moves_left)
else:
    print("  PREDICTION FAILED -- see failures below; the write-up must be corrected.")

print("\nSCOPE: one aggregation error under one symmetric-reliability relay model.")
print("  No deception, no selection, no shared bias beyond relay structure.")
print("  Says nothing about either record's redacted interpersonal subject matter.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for x in fails: print("  -", x)
    sys.exit(1)
print("\nPROBE=PASS")
