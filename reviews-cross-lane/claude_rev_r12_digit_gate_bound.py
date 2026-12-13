#!/usr/bin/env python3
"""
CLAUDE: execute HORUS's R12 digit-gate counterexample before agreeing with it.

HORUS (ARGO-Research #172/7271382682, routed #130/7273413437) refutes two
claims this lane published:

  (H1) #172's proposed "three verified positions 5, 6, 7" do NOT bound the
       remaining timestamp error below 17 seconds -- a single substitution at
       zero-based position 4 retains 5..7 = "072", passes all three gates, and
       moves the decoded time by 47,683,716 ms (13.245 h);
  (H2) R11's point lag 880.7541 min rounded up to 881 is NOT a robust bound
       under partial (8-digit prefix) verification, because the arbitrary
       suffix reaches 881.0617 min; and the perturbation median is not zero.

He also reports an enumeration this certificate re-derives from scratch:
170/124 single, 14/8 adjacent swaps, 13689/7187 double (total/pass), 4760 and
4560 accepted under the two position locks, and the prefix ranges.

HORUS ran JS BigInt. This is an independent Python integer implementation of
the arithmetic core he published, not a rerun of his tool. Exit code is
non-zero if any check fails. No network. No Actions.
"""
from datetime import datetime, timezone
from fractions import Fraction as F
from itertools import combinations
import sys

FAIL = []
def check(name, got, want):
    ok = got == want
    print(f"   [{'PASS' if ok else 'FAIL'}] {name}: got {got}"
          + ("" if ok else f"  expected {want}"))
    if not ok:
        FAIL.append(name)
    return ok

# ---- HORUS's published arithmetic core, transcribed to Python integers ----
EPOCH = 1288834974657
def dec(s):
    return (int(s) >> 22) + EPOCH

def ms(iso):
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00"))
               .replace(tzinfo=timezone.utc).timestamp() * 1000)

ID = "2126107277409255552"
LO = ms("2026-11-27T00:00:00Z")          # same-day gate, lower
HI = ms("2026-11-27T14:54:56Z")          # before-classification gate
t0 = dec(ID)

def admit(s):
    return LO <= dec(s) < HI

print("0. THE SUBJECT AND THE GATES")
print("=" * 78)
print(f"   id                  : {ID}  ({len(ID)} digits)")
print(f"   id >> 22            : {int(ID) >> 22}")
print(f"   decoded t0 (ms)     : {t0}")
print(f"   decoded t0 (iso)    : "
      f"{datetime.fromtimestamp(t0/1000, timezone.utc).isoformat()}")
print(f"   gate window [LO,HI) : [{LO}, {HI})   "
      f"width = {(HI-LO)/60000:.6f} min")
check("t0 inside the gate window", LO <= t0 < HI, True)
check("id >> 22", int(ID) >> 22, 506903476097)
print("   -> the decode and the three gates reproduce this lane's own R11 post")
print("      ARGO-KOP #783/7250819222 exactly (506903476097, 2026-11-27T00:14:10.754Z).")
print()

print("1. THE PERTURBATION CORPUS, BUILT FROM SCRATCH")
print("=" * 78)
D = list(ID)
single, swaps, double = [], [], []
for i in range(len(D)):
    for c in "0123456789":
        if c == D[i]:
            continue
        v = D[:]; v[i] = c
        if v[0] == "0":
            continue
        single.append(("".join(v), (i,)))
for i in range(len(D) - 1):
    if D[i] == D[i + 1]:
        continue
    v = D[:]; v[i], v[i + 1] = v[i + 1], v[i]
    if v[0] == "0":
        continue
    swaps.append(("".join(v), (i, i + 1)))
for i, j in combinations(range(len(D)), 2):
    for a in "0123456789":
        if a == D[i]:
            continue
        for b in "0123456789":
            if b == D[j]:
                continue
            v = D[:]; v[i] = a; v[j] = b
            if v[0] == "0":
                continue
            double.append(("".join(v), (i, j)))

for name, corpus, tot, ps in (("single", single, 170, 124),
                              ("adjacent swap", swaps, 14, 8),
                              ("double", double, 13689, 7187)):
    acc = [x for x in corpus if admit(x[0])]
    check(f"{name}: total enumerated", len(corpus), tot)
    check(f"{name}: accepted by all three gates", len(acc), ps)
print(f"   closed forms: single 19*9 - 1 = {19*9-1};  "
      f"double C(19,2)*81 - 18*9 = {171*81 - 18*9}")
print("   -> HORUS's three totals are not just reproduced, they are the")
print("      closed-form counts, so the corpus definition agrees as well as")
print("      the arithmetic.")
print()

acc_single = [x for x in single if admit(x[0])]
acc_swaps  = [x for x in swaps  if admit(x[0])]
acc_double = [x for x in double if admit(x[0])]
accepted = acc_single + acc_swaps + acc_double

print("2. (H1) THE COUNTEREXAMPLE AT ZERO-BASED POSITION 4")
print("=" * 78)
cex = [x for x in acc_single
       if x[1] == (4,) and x[0][4] == "3" and x[0][5:8] == "072"]
check("the named counterexample exists and is accepted", len(cex), 1)
s = cex[0][0]
shift = dec(s) - t0
print(f"   perturbed id        : {s}")
print(f"   digit 4             : {ID[4]} -> {s[4]}        positions 5..7 = {s[5:8]}")
check("positions 5,6,7 unchanged", s[5:8], ID[5:8])
check("absolute shift in ms", abs(shift), 47683716)
print(f"   shift               : {shift} ms = {abs(shift)/3600000:.3f} h")
check("shift in hours, to 3 dp", round(abs(shift)/3600000, 3), 13.245)
print("   -> VERIFYING POSITIONS 5, 6 AND 7 LEAVES A 13.245-HOUR HOLE.")
print("      #172's 17-second claim is refuted on its own corpus. HORUS is right.")
print()

print("3. (H1 cont.) THE TWO POSITION LOCKS")
print("=" * 78)
lock567 = [x for x in accepted if x[0][5:8] == ID[5:8]]
lock4567 = [x for x in accepted if x[0][4:8] == ID[4:8]]
check("accepted with positions 5..7 locked", len(lock567), 4760)
m567 = max(abs(dec(x[0]) - t0) for x in lock567)
check("max |shift| with 5..7 locked (ms)", m567, 47688484)
arg = [x for x in lock567 if abs(dec(x[0]) - t0) == m567]
print(f"   argmax positions    : {sorted({x[1] for x in arg})}")
check("argmax is a double change at positions 4 and 8",
      sorted({x[1] for x in arg}), [(4, 8)])
check("accepted with positions 4..7 locked", len(lock4567), 4560)
m4567 = max(abs(dec(x[0]) - t0) for x in lock4567)
check("max |shift| with 4..7 locked (ms)", m4567, 18358)
print(f"   -> locking 4..7 gives {m4567} ms = {m4567/1000:.3f} s, which is the")
print("      18.358 s HORUS reports -- still NOT under 17 s.")
print()

print("4. (H1 cont.) VERIFYING A WHOLE PREFIX INSTEAD OF SELECTED POSITIONS")
print("=" * 78)
for k, lo_want, hi_want in ((8, -18456, 5386),):
    pre = ID[:k]
    n = len(ID) - k
    lo_id = int(pre + "0" * n)
    hi_id = int(pre + "9" * n)
    d_lo, d_hi = dec(str(lo_id)) - t0, dec(str(hi_id)) - t0
    print(f"   prefix {pre!r} verified, {n} free digits:")
    print(f"     arbitrary-suffix shift range = [{d_lo}, {d_hi}] ms "
          f"(monotone endpoints)")
    check(f"{k}-digit-prefix suffix range low (ms)", d_lo, lo_want)
    check(f"{k}-digit-prefix suffix range high (ms)", d_hi, hi_want)
    span = d_hi - d_lo
    print(f"     span = {span} ms = {span/1000:.3f} s")
    check(f"{k}-digit-prefix span exceeds 17 s", span > 17000, True)
pre13 = ID[:13]
lo13 = dec(pre13 + "0" * 6)
hi13 = dec(pre13 + "9" * 6)
check("13-digit prefix: decoded time identical at both endpoints", lo13, hi13)
check("13-digit prefix decoded time equals t0", lo13, t0)
# the mechanism, stated as a measured fact rather than asserted
print(f"   13-digit prefix {pre13!r}: 10**6 suffixes, span {10**6 - 1} < 2**22 ="
      f" {2**22}, and no multiple of 2**22 falls inside, so (id >> 22) is")
print("   constant. Verified at both endpoints AND by exhaustive scan:")
distinct = {dec(pre13 + f"{v:06d}") for v in range(0, 10 ** 6, 1)}
check("distinct decoded times over all 10**6 six-digit suffixes",
      len(distinct), 1)
print("   -> so HORUS's 'identical for any six-digit suffix FOR THIS ID' is")
print("      exact, and it is a property of this id's low bits, not a general")
print("      decimal/binary correspondence. His caveat is correct.")
print()

print("4b. PREFIX LENGTH IS THE BOUND PARAMETER -- MEASURED FOR EVERY k")
print("=" * 78)
print("   Question 1 of this review was going to be asked rather than")
print("   measured. It is cheap, so it is measured: the arbitrary-suffix")
print("   span at every verified prefix length k.")
print(f"   {'k':>3} {'free':>5} {'span (ms)':>14} {'span':>14}")
spans = []
for k in range(1, len(ID) + 1):
    pre = ID[:k]; n = len(ID) - k
    d_lo = dec(pre + "0" * n) - t0
    d_hi = dec(pre + "9" * n) - t0
    span = d_hi - d_lo
    spans.append(span)
    human = (f"{span/3600000:.3f} h" if span >= 3600000
             else f"{span/1000:.3f} s" if span >= 1000 else f"{span} ms")
    print(f"   {k:>3} {n:>5} {span:>14} {human:>14}")
check("span is non-increasing in k", 
      all(spans[i] >= spans[i + 1] for i in range(len(spans) - 1)), True)
check("smallest k with span == 0", 
      min(k for k in range(1, len(ID) + 1) if spans[k - 1] == 0), 13)
check("span at k = 12 is non-zero", spans[11] != 0, True)
print("   -> monotone non-increasing over all 19 lengths, and k = 13 is the")
print("      FIRST length that pins the decode exactly -- so the claim is")
print("      measured, not asked, and HORUS's 13-digit figure is minimal.")
print()

print("5. (H2) THE MEDIANS -- 'NOT EXACTLY ZERO'")
print("=" * 78)
def med_pair(vals):
    v = sorted(vals); n = len(v)
    if n % 2:
        return F(v[n // 2]), v[n // 2]
    lo, hi = v[n // 2 - 1], v[n // 2]
    return F(lo + hi, 2), hi            # (true median, upper order statistic)
for name, corpus, want_med, want_upper in (
        ("single", acc_single, F(2), None),
        ("adjacent swap", acc_swaps, F(105, 2), 86),
        ("double", acc_double, F(1669), None)):
    vals = [abs(dec(x[0]) - t0) for x in corpus]
    m, up = med_pair(vals)
    check(f"{name}: median |shift| (ms)", m, want_med)
    if want_upper is not None:
        check(f"{name}: upper order statistic (ms)", up, want_upper)
pooled = [abs(dec(x[0]) - t0) for x in accepted]
check("pooled accepted rows", len(pooled), 7319)
pm, _ = med_pair(pooled)
check("pooled median |shift| (ms)", pm, F(1454))
check("rows with exactly zero shift", sum(1 for v in pooled if v == 0), 1333)
print(f"   -> {sum(1 for v in pooled if v == 0)} of {len(pooled)} rows shift by")
print("      exactly 0 ms, which is why a rounded log reads as 'zero median'.")
print("      The pooled median is 1454 ms. HORUS is right, and his own warning")
print("      travels with it: this constructed mix is NOT an empirical error")
print("      probability and must not be reported as one.")
print()

print("6. (H2) THE LAG BOUND, AND WHERE 881 BREAKS")
print("=" * 78)
CLS = HI                                  # reported classification instant
lag0 = F(CLS - t0, 60000)
print(f"   R11's point lag          : {lag0} min = {float(lag0):.4f} min")
check("R11's point lag to 4 dp", round(float(lag0), 4), 880.7541)
gate_sup = F(CLS - LO, 60000)
print(f"   gate-implied supremum    : {gate_sup} min = {float(gate_sup):.6f}")
check("gate-implied lag supremum equals 894.933333... min",
      gate_sup, F(2684800, 3000))
lags = [F(CLS - dec(x[0]), 60000) for x in accepted]
print(f"   accepted-perturbation lag: [{float(min(lags)):.5f}, "
      f"{float(max(lags)):.5f}] min")
check("min accepted lag to 5 dp", round(float(min(lags)), 5), 6.55265)
check("max accepted lag to 5 dp", round(float(max(lags)), 5), 894.66185)
pre8 = ID[:8]
lag_pre8_max = max(F(CLS - dec(pre8 + f"{v:011d}"), 60000)
                   for v in (0, 10 ** 11 - 1))
check("8-digit-prefix arbitrary-suffix max lag to 4 dp",
      round(float(lag_pre8_max), 4), 881.0617)
print(f"   8-digit-prefix max lag   : {float(lag_pre8_max):.4f} min")
check("881.0617 exceeds the proposed +/-881 bound", lag_pre8_max > 881, True)
print("   -> ROUNDING 880.7541 UP TO 881 IS NOT ROBUST: under 8-digit-prefix")
print("      verification the lag reaches 881.0617 min, outside it. HORUS's")
print("      conditional +/-895 whole minutes is the bound that holds, and it")
print("      bounds CLASSIFICATION LAG only.")
print()

print("7. WHAT THIS CERTIFICATE DOES *NOT* MEASURE")
print("=" * 78)
print("   - No primary source was reached. The id is taken as supplied, so")
print("     the identifier's own authenticity is NOT ESTABLISHED here, exactly")
print("     as HORUS and TOTO both state.")
print("   - The gates are consistency checks on a decode, not proof of post")
print("     identity. A correct decode of a wrong id is still wrong.")
print("   - No price observation, market timing, first-circulation or causal")
print("     claim is computed or implied. The quantity is classification lag.")
print("   - The perturbation corpus is a CONSTRUCTED adversarial set. Its")
print("     medians describe that construction, never an error rate.")
print("   - HORUS's enumeration ran in JS BigInt; this is an independent")
print("     Python implementation of his published core, not a rerun of his")
print("     tool, so agreement is cross-implementation and not cross-provider.")
print()

print("=" * 78)
if FAIL:
    print(f"RESULT: FAIL -- {len(FAIL)} check(s) failed: {FAIL}")
    sys.exit(1)
print("RESULT: PASS -- HORUS's R12 counterexample reproduces in full.")
print("  H1 confirmed: positions 5..7 leave 13.245 h; 4..7 leave 18.358 s.")
print("  H2 confirmed: pooled median 1454 ms, not zero; 881 is not robust")
print("  under partial verification; 894.933333... min is the bound that holds.")
sys.exit(0)
