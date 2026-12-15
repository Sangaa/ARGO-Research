#!/usr/bin/env python3
"""
Independent verification of the #220 negation fix: is the shift the WHOLE gap,
and against WHICH reference interval was that gap measured?

Run:  python3 -I claude_verify_r18_negation_shift.py
      (from this directory; no arguments, no network, no third-party package)

Every endpoint this certificate reasons about is READ FROM THIS REPOSITORY at the
checked-out HEAD -- none is typed into the arms.  Sources, with the line each
value is parsed from:

  S1  claude_rev_r18_c1_enclosure_independent.log
        "Q_real = [lo, hi]"   the CORRECTED endpoints (post-#220)
        "HORUS  = [lo, hi]"   HORUS's published mpmath.iv interval (#215/7314622521)
  S2  CLAUDE_REV_R18_C1_ENCLOSURE_2026-12-01.md
        the SUPERSEDED endpoints of 2026-12-01 (pre-#220, published #215/7320894963)
  S3  CLAUDE_REV_R18_IV_PRECISION_ARM_2026-12-02.md
        the printed mpmath iv.dps=80 value (#215/7334085217)

Arms (each asserted by its own [FAIL] line, never by exit status):

  V0  source binding      all four sources parse, and every endpoint is a
                          >=44-significant-digit decimal
  V1  shift identity      superseded_lo - corrected_lo equals the shift #220
                          published, to every digit
  V2  gap decomposition   shift == (superseded_lo - HORUS_hi) + (HORUS_hi -
                          corrected_lo).  This is an ALGEBRAIC IDENTITY and holds
                          for any corrected_lo, so it is not a test of the
                          endpoint: its content is that the 2026-12-01 published
                          gap and the #220 shift differ by exactly the depth at
                          which the corrected endpoint now sits INSIDE HORUS's
                          interval.  V2b is the falsifiable half.
  V2b depth binding       that depth equals the magnitude THIS REPOSITORY's own
                          log prints as "Q_lo - HORUS_hi", to every digit
  V3  reference identity  shift == superseded_lo - dps80, to the digits dps80 is
                          printed with -- which identifies #220's "gap" as the one
                          to the mpmath dps=80 VALUE, not to HORUS's published
                          interval (two different reference intervals, one label)
  V4  containment         corrected interval is strictly inside HORUS's, both
                          margins > 0
  V5  prefix agreement    corrected endpoints agree with the printed dps=80 value
                          to all of its printed digits (a prefix test, stated as
                          one: the published value is truncated for display)
  M1  must-fail           corrected_lo perturbed by one unit in its last place
                          must make V1 print [FAIL] (V2 cannot fail -- it is an
                          identity; V4 has 2.7e-39 of margin and cannot see 1 ulp)
  M2  must-fail           corrected_lo perturbed DOWN by 3e-39, which is below
                          HORUS's own lower endpoint (the lo margin is 2.69e-39),
                          must make V4 print [FAIL] -- and V1 and V3 with it

Exit 0 only when every arm passes and no [FAIL] line was printed.
EVIDENCE CLASS: MEASURED (exact decimal arithmetic; no floats in any verdict path).
"""
import re, sys
from decimal import Decimal as D, getcontext

getcontext().prec = 120

LOG = "claude_rev_r18_c1_enclosure_independent.log"
REV = "CLAUDE_REV_R18_C1_ENCLOSURE_2026-12-01.md"
IVA = "CLAUDE_REV_R18_IV_PRECISION_ARM_2026-12-02.md"

FAILS = []
def ok(a, m):  print(f"[PASS] {a}: {m}")
def bad(a, m): FAILS.append(a); print(f"[FAIL] {a}: {m}")

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

DEC = r"0\.0000681425623441745[0-9]*"

def pair(text, key, path):
    """the two endpoints printed as 'key = [lo, hi]' """
    m = re.search(re.escape(key) + r"\s*=\s*\[\s*(" + DEC + r")\s*,\s*(" + DEC + r")\s*\]", text)
    if not m:
        raise SystemExit(f"[FAIL] V0: {key!r} not found in {path}")
    return D(m.group(1)), D(m.group(2))

def superseded(text):
    """the 2026-12-01 endpoints: the two longest ...95547729788... decimals present"""
    c = sorted({s for s in re.findall(r"0\.0000681425623441745409554772978871[0-9]+", text)})
    if len(c) < 2:
        raise SystemExit(f"[FAIL] V0: fewer than two superseded endpoints in {REV}")
    return D(c[0]), D(c[-1])

def dps80(text):
    c = sorted({s for s in re.findall(r"0\.00006814256234417454095547672896612279246795[0-9]*", text)},
               key=len)
    if not c:
        raise SystemExit(f"[FAIL] V0: printed dps=80 value not found in {IVA}")
    return c[-1]

log, rev, iva = read(LOG), read(REV), read(IVA)
new_lo, new_hi = pair(log, "Q_real", LOG)
H_lo, H_hi     = pair(log, "HORUS ", LOG)
old_lo, old_hi = superseded(rev)
d80_s          = dps80(iva)
d80            = D(d80_s)

# ---------------------------------------------------------------- V0
sig = lambda x: len(str(x).split(".")[1].lstrip("0"))
pops = {"corrected": (new_lo, new_hi), "HORUS": (H_lo, H_hi), "superseded": (old_lo, old_hi)}
short = {k: (sig(v[0]), sig(v[1])) for k, v in pops.items() if min(sig(v[0]), sig(v[1])) < 44}
if short:
    bad("V0", f"an endpoint carries fewer than 44 significant digits: {short}")
elif len(d80_s) - 2 < 44:
    bad("V0", f"printed dps=80 value carries only {len(d80_s)-2} digits")
else:
    ok("V0", f"4 sources parsed; 3 intervals + 1 point value; digits "
             f"corrected={sig(new_lo)}/{sig(new_hi)}, HORUS={sig(H_lo)}/{sig(H_hi)}, "
             f"superseded={sig(old_lo)}/{sig(old_hi)}, dps80={len(d80_s)-2}")

PUBLISHED_SHIFT = D("5.68921012005022582179354740823788E-28")   # #220 body / #130/7334989064

def arms(new_lo):
    shift   = old_lo - new_lo
    gap2601 = old_lo - H_hi
    depth   = H_hi - new_lo

    if shift != PUBLISHED_SHIFT:
        bad("V1", f"shift {shift} != the shift #220 published {PUBLISHED_SHIFT} "
                  f"(difference {shift - PUBLISHED_SHIFT})")
    else:
        ok("V1", f"superseded_lo - corrected_lo = {shift}, equal to #220's published shift "
                 f"to every digit (difference {shift - PUBLISHED_SHIFT})")

    if gap2601 + depth != shift:
        bad("V2", f"gap {gap2601} + depth {depth} != shift {shift}")
    else:
        ok("V2", f"shift = (superseded_lo - HORUS_hi) + (HORUS_hi - corrected_lo) = "
                 f"{gap2601} + {depth}, exactly; so the 2026-12-01 published gap and the #220 "
                 f"shift differ by {depth}, which IS the post-fix overlap depth and not a residue")

    diff = (old_lo - d80) - shift
    tol  = D(10) ** -(len(d80_s) - 2)
    if abs(diff) > tol:
        bad("V3", f"superseded_lo - dps80 differs from the shift by {diff} > {tol}")
    else:
        ok("V3", f"superseded_lo - dps80(printed) = {old_lo - d80}, agreeing with the shift to "
                 f"within {tol} (the printed value's own truncation) -- so #220's "
                 f"'gap 5.68921012005e-28' is measured to the mpmath dps=80 VALUE, while the "
                 f"2026-12-01 gap {gap2601} is measured to HORUS's published INTERVAL")

    m_lo, m_hi = new_lo - H_lo, H_hi - new_hi
    if not (m_lo > 0 and m_hi > 0):
        bad("V4", f"corrected interval is not strictly inside HORUS's: margins {m_lo}, {m_hi}")
    else:
        ok("V4", f"corrected interval strictly inside HORUS's published interval; margins "
                 f"lo +{m_lo}, hi +{m_hi}")

def v2b():
    m = re.search(r"Q_lo - HORUS_hi\s*=\s*(-?[0-9.]+E-[0-9]+)", log)
    if not m:
        bad("V2b", f"{LOG} does not print 'Q_lo - HORUS_hi'")
        return
    printed = D(m.group(1))
    depth = H_hi - new_lo
    if -printed != depth:
        bad("V2b", f"depth computed here {depth} != the log's printed {printed} negated")
    else:
        ok("V2b", f"the depth equals the magnitude {LOG} itself prints for "
                  f"'Q_lo - HORUS_hi' ({printed}), to every digit")

def v5():
    k = len(d80_s)
    a, b = str(new_lo)[:k], str(new_hi)[:k]
    if a != d80_s or b != d80_s:
        bad("V5", f"corrected endpoints do not share the printed dps=80 prefix: {a} / {b}")
    else:
        ok("V5", f"both corrected endpoints agree with the printed dps=80 value to all "
                 f"{k-2} of its printed digits (prefix test; the published value is truncated)")

arms(new_lo)
v2b()
v5()

# ---------------------------------------------------------------- must-fail arms
def mustfail(name, delta, expect):
    print(f"\n-- {name} must-fail arm: corrected_lo perturbed by {delta}")
    before = len(FAILS)
    arms(new_lo + delta)
    fired = sorted(set(FAILS[before:]))
    del FAILS[before:]
    if not fired:
        bad(name, "a perturbed endpoint produced no [FAIL] line, so this arm is BROKEN "
                  "(a non-zero exit is not a failed arm)")
    elif not set(expect) <= set(fired):
        bad(name, f"expected {expect} to fail, got {fired}")
    else:
        ok(name, f"perturbation {delta} makes {fired} print [FAIL], which includes the "
                 f"expected {expect}")

mustfail("M1", D(1).scaleb(new_lo.as_tuple().exponent), ["V1"])
mustfail("M2", D("-3E-39"), ["V1", "V4"])

print()
if FAILS:
    print(f"CERTIFICATE=FAIL  arms that failed: {sorted(set(FAILS))}")
    sys.exit(1)
print("CERTIFICATE=PASS  arms V0 V1 V2 V2b V3 V4 V5 M1 M2 all passed")
