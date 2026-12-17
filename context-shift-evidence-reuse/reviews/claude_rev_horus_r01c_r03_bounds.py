#!/usr/bin/env python3
"""CLAUDE independent certificate -- HORUS R01C R02 (2026-12-03) and R03 (2026-12-08).

Subjects, both in this file's parent directory:
    HORUS_R01C_VISIBILITY_IDENTIFICATION_REVIEW_R02_2026-12-03.md
    HORUS_R01C_VISIBILITY_IDENTIFICATION_REVIEW_R03_2026-12-08.md

R03 deposits NO executable control of any kind -- it states so itself ("No code is
needed", "No new code arm"). Nine exact figures in R03 sect.2 are therefore asserted in
prose with nothing that can go red if one of them is mistyped. This certificate
supplies that missing channel from outside the records, by routes the records do
not use:

  * R02's preserved script is EXTRACTED FROM THE RECORD and re-executed, and its
    stdout compared byte for byte against the log block preserved beside it.
  * every Frechet-bound figure is obtained by EXHAUSTIVE ENUMERATION of feasible
    four-cell tables, never by evaluating the record's closed form.
  * the closed form itself is then checked against that enumeration over a whole
    grid of margins, not only at the record's single instance.

Verdict discipline: nothing read -> UNVERIFIED, exit 2. Never PASS on silence.
Exit 0 = every check passed. 1 = a check failed. 2 = a subject could not be read.

Paths are resolved from this file's own location (parent of reviews/), with an
optional override, so the certificate is portable to any checkout.

Run:  python3 -I claude_rev_horus_r01c_r03_bounds.py [lane_dir]
"""

import hashlib
import itertools
import os
import re
import subprocess
import sys
import tempfile
from fractions import Fraction as F

CH = []          # (id, ok, text)
UNREAD = []      # subjects that could not be read


def ck(cid, cond, text):
    CH.append((cid, bool(cond), text))
    return bool(cond)


def blob_sha1(data: bytes) -> str:
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.hexdigest()


# --------------------------------------------------------------------------
# subjects
# --------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
LANE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)

R02_NAME = "HORUS_R01C_VISIBILITY_IDENTIFICATION_REVIEW_R02_2026-12-03.md"
R03_NAME = "HORUS_R01C_VISIBILITY_IDENTIFICATION_REVIEW_R03_2026-12-08.md"

SRC = {}
for name in (R02_NAME, R03_NAME):
    path = os.path.join(LANE, name)
    try:
        with open(path, "rb") as fh:
            SRC[name] = fh.read()
    except OSError as exc:
        UNREAD.append("%s (%s)" % (name, exc.__class__.__name__))

print("lane dir: %s" % LANE)
for name, data in SRC.items():
    print("subject read: %s  %d bytes  blob %s" % (name, len(data), blob_sha1(data)))
for name in UNREAD:
    print("subject UNREAD: %s" % name)

if len(SRC) != 2:
    # A verdict needs something to have been read.
    print()
    print("UNVERIFIED: %d of 2 subjects read; no verdict is possible." % len(SRC))
    sys.exit(2)


def fenced(text, lang):
    return re.findall(r"```" + lang + r"\n(.*?)```", text, re.S)


R02_TEXT = SRC[R02_NAME].decode("utf-8")
R03_TEXT = SRC[R03_NAME].decode("utf-8")

# --------------------------------------------------------------------------
# C1 -- R02's preserved script, extracted from the record and re-executed,
#       compared byte for byte with the log preserved in the same record.
# --------------------------------------------------------------------------
py_blocks = fenced(R02_TEXT, "python")
log_blocks = fenced(R02_TEXT, "text")

if not ck("C1a", len(py_blocks) == 1 and len(log_blocks) == 1,
          "R02 carries exactly one python block and one log block "
          "(got %d / %d)" % (len(py_blocks), len(log_blocks))):
    script = preserved = None
else:
    script = py_blocks[0]
    preserved = log_blocks[0]
    with tempfile.TemporaryDirectory() as td:
        sp = os.path.join(td, "r02_preserved_script.py")   # not a stdlib name
        with open(sp, "w", encoding="utf-8") as fh:
            fh.write(script)
        proc = subprocess.run([sys.executable, "-I", sp], cwd=td,
                              capture_output=True, text=True)
    ck("C1b", proc.returncode == 0,
       "R02's own script exits 0 as the record claims (rc=%d)" % proc.returncode)
    ck("C1c", proc.stdout == preserved,
       "re-executed stdout is byte-identical to the log preserved beside it "
       "(%d vs %d bytes)" % (len(proc.stdout), len(preserved)))
    print("  R02 script blob %s" % blob_sha1(script.encode()))

# --------------------------------------------------------------------------
# The figures are PARSED OUT OF R03, not transcribed into this file. A constant
# typed against yesterday's prose and a constant bound to it pass identically
# until the prose moves -- so bind, and let the mutation arms move it.
# Any pattern that fails to match is a FAILED check, never a silent pass.
# --------------------------------------------------------------------------
PAT = {
    "qr":      r"with fixed q=([0-9/]+) and r=([0-9/]+)",
    "pstar":   r"crossing p\*=q/\(q\+r\)=([0-9/]+)",
    "rd":      r"RD=([-0-9/]+) at p=([0-9/]+) and ([-0-9/]+) at p=([0-9/]+)",
    "or":      r"odds ratios ([0-9/]+) and ([0-9/]+)",
    "switch":  r"p0=([0-9/]+),p1=([0-9/]+) have switching ([0-9/]+) and ([0-9/]+)",
    "ranges":  r"u ranges from ([0-9/]+) to ([0-9/]+) and switching from ([0-9/]+) to ([0-9/]+)",
    "bound":   r"max\(0,RD\)<=u<=min\(1-p0,p1\)",
    "rd_form": r"RD=\(1-p\)q([-+])pr",
    "sw_form": r"switching=2u([-+])RD",
    "tables":  r"order 00,01,10,11\): \(([0-9, ]+)\) and \(([0-9, ]+)\)",
}
P = {}
for key, pat in PAT.items():
    m = re.search(pat, R03_TEXT)
    ck("P-" + key, m is not None,
       "R03 still states the %s figure in the form this certificate binds to" % key)
    P[key] = m.groups() if m else None

if any(v is None for v in P.values()):
    print()
    print("UNVERIFIED: a bound figure is no longer stated in the form parsed; "
          "the record moved under the certificate and no verdict is possible.")
    for cid, ok, text in CH:
        print("[%s] %-9s %s" % ("ok" if ok else "FAIL", cid, text))
    sys.exit(2)

def fr(s):
    return F(s)

Q_REC, R_REC = fr(P["qr"][0]), fr(P["qr"][1])
PSTAR_REC = fr(P["pstar"][0])
RD_A_REC, P_A_REC, RD_B_REC, P_B_REC = (fr(P["rd"][0]), fr(P["rd"][1]),
                                        fr(P["rd"][2]), fr(P["rd"][3]))
OR_A_REC, OR_B_REC = fr(P["or"][0]), fr(P["or"][1])
P0_REC, P1_REC, SWA_REC, SWB_REC = (fr(P["switch"][0]), fr(P["switch"][1]),
                                    fr(P["switch"][2]), fr(P["switch"][3]))
U_LO_REC, U_HI_REC, SW_LO_REC, SW_HI_REC = (fr(P["ranges"][0]), fr(P["ranges"][1]),
                                            fr(P["ranges"][2]), fr(P["ranges"][3]))
RD_SIGN = P["rd_form"][0]
SW_SIGN = P["sw_form"][0]
print("  formulas bound from R03: RD=(1-p)q%spr   switching=2u%sRD"
      % (RD_SIGN, SW_SIGN))
print("  figures bound from R03: q=%s r=%s p*=%s RD=%s/%s OR=%s/%s "
      "p0=%s p1=%s sw=%s/%s u=[%s,%s] sw=[%s,%s]"
      % (Q_REC, R_REC, PSTAR_REC, RD_A_REC, RD_B_REC, OR_A_REC, OR_B_REC,
         P0_REC, P1_REC, SWA_REC, SWB_REC, U_LO_REC, U_HI_REC, SW_LO_REC, SW_HI_REC))


# --------------------------------------------------------------------------
# helpers -- first-principles, independent of the records' own functions
# --------------------------------------------------------------------------
def switching_of(u, rd):
    """2u +/- RD, with the operator taken from R03's own formula string, so a
    sign error in the record becomes a sign error here and stops agreeing with
    the numbers it is checked against."""
    return 2 * u + (rd if SW_SIGN == "+" else -rd)


def margins(w):
    """w = (w00, w01, w10, w11) in (Y0,Y1) order -> (p0, p1, RD, switching)."""
    assert sum(w) == 1
    p0 = w[2] + w[3]
    p1 = w[1] + w[3]
    return p0, p1, p1 - p0, w[1] + w[2]


def enumerate_u(p0, p1, den):
    """Every u = P(Y0=0,Y1=1) reachable by a non-negative four-cell table with
    these exact margins and denominator `den`. Pure enumeration: the closed-form
    bound is never evaluated here."""
    out = set()
    n0, n1 = p0 * den, p1 * den
    if n0.denominator != 1 or n1.denominator != 1:
        return out
    n0, n1 = int(n0), int(n1)
    for a in range(den + 1):            # w00
        for b in range(den + 1 - a):    # w01
            for c in range(den + 1 - a - b):   # w10
                d = den - a - b - c            # w11
                if c + d == n0 and b + d == n1:
                    out.add(F(b, den))
    return out


# --------------------------------------------------------------------------
# C2 -- R02 sect.1 observables, rebuilt from the type masses themselves
# --------------------------------------------------------------------------
w_r02 = (F(1, 2), F(1, 4), F(0), F(1, 4))
p0, p1, rd, sw = margins(w_r02)
ck("C2", (p0, p1, rd, sw) == (F(1, 4), F(1, 2), F(1, 4), F(1, 4)),
   "R02 sect.1: masses (1/2,1/4,0,1/4) give p0=1/4, p1=1/2, RD=1/4, switching=1/4 "
   "(got %s, %s, %s, %s)" % (p0, p1, rd, sw))

# --------------------------------------------------------------------------
# C3 -- R03 sect.2: the zero crossing, solved rather than quoted
# --------------------------------------------------------------------------
q, r = Q_REC, R_REC


def rd_of(p):
    """The operator comes from R03's own formula string, so a sign error in the
    record is a sign error here, and the numbers it is checked against stop
    agreeing. Evaluating my own formula against the record's numbers certifies
    my formula -- which is what an external reviewer caught on #461."""
    return (1 - p) * q + (p * r if RD_SIGN == "+" else -(p * r))


# RD(p) is affine in p: solve RD(p)=0 from two evaluations, not from q/(q+r).
a0, a1 = rd_of(F(0)), rd_of(F(1))
p_star = a0 / (a0 - a1)
ck("C3a", p_star == PSTAR_REC,
   "R03: RD=(1-p)q-pr crosses zero at the p* the record states (%s), solved "
   "from the affine form (got %s)" % (PSTAR_REC, p_star))
ck("C3b", q / (q + r) == p_star, "R03's closed form q/(q+r) equals the solved root")
ck("C3c", rd_of(P_A_REC) == RD_A_REC and rd_of(P_B_REC) == RD_B_REC,
   "R03: RD = %s at p=%s and %s at p=%s (got %s and %s)"
   % (RD_A_REC, P_A_REC, RD_B_REC, P_B_REC, rd_of(P_A_REC), rd_of(P_B_REC)))
ck("C3d", rd_of(P_A_REC) > 0 > rd_of(P_B_REC),
   "the sign genuinely reverses across p* with q and r held fixed")

# --------------------------------------------------------------------------
# C4 -- R03 sect.2: the two odds ratios, computed from the margins
# --------------------------------------------------------------------------
def odds_ratio(p_base):
    pp0 = p_base
    pp1 = p_base + rd_of(p_base)
    return (pp1 / (1 - pp1)) / (pp0 / (1 - pp0))


or_lo, or_hi = odds_ratio(P_A_REC), odds_ratio(P_B_REC)
ck("C4a", or_lo == OR_A_REC and or_hi == OR_B_REC,
   "R03: odds ratios are %s and %s as stated (got %s and %s)"
   % (OR_A_REC, OR_B_REC, or_lo, or_hi))
ck("C4b", or_lo > 1 > or_hi,
   "R03: the odds ratios reverse direction relative to 1, as the record states")

# --------------------------------------------------------------------------
# C5 -- R03 sect.2: CLAUDE's A and B at p0=1/2, p1=5/8
# --------------------------------------------------------------------------
P0, P1 = P0_REC, P1_REC
RD = P1 - P0
tbl_a = (F(1, 4), F(1, 4), F(1, 8), F(3, 8))     # switching 3/8
tbl_b = (F(3, 8), F(1, 8), F(0), F(1, 2))        # switching 1/8
ok_a = all(x >= 0 for x in tbl_a) and margins(tbl_a)[:2] == (P0, P1)
ok_b = all(x >= 0 for x in tbl_b) and margins(tbl_b)[:2] == (P0, P1)
ck("C5a", ok_a and margins(tbl_a)[3] == SWA_REC,
   "R03: a feasible table with p0=%s, p1=%s has switching %s"
   % (P0, P1, SWA_REC))
ck("C5b", ok_b and margins(tbl_b)[3] == SWB_REC,
   "R03: a second, equally feasible table has switching %s on the same margins"
   % SWB_REC)

# --------------------------------------------------------------------------
# C6/C7/C8 -- the Frechet region, by exhaustive enumeration only
# --------------------------------------------------------------------------
US = enumerate_u(P0, P1, 16)
ck("C6a", len(US) > 0,
   "enumeration over sixteenths returns a non-empty feasible set "
   "(%d values of u)" % len(US))
if US:
    u_lo, u_hi = min(US), max(US)
    ck("C6b", (u_lo, u_hi) == (U_LO_REC, U_HI_REC),
       "R03: u ranges from %s to %s -- obtained by enumeration, not by the "
       "closed form (got %s to %s)" % (U_LO_REC, U_HI_REC, u_lo, u_hi))
    ck("C6c", (max(F(0), RD), min(1 - P0, P1)) == (u_lo, u_hi),
       "R03's closed form max(0,RD) <= u <= min(1-p0,p1) reproduces the "
       "enumerated endpoints exactly at this instance")
    sws = sorted(switching_of(u, RD) for u in US)
    ck("C7", (sws[0], sws[-1]) == (SW_LO_REC, SW_HI_REC),
       "R03: switching = 2u-RD ranges from %s to %s (got %s to %s)"
       % (SW_LO_REC, SW_HI_REC, sws[0], sws[-1]))

def eighths(group):
    cells = tuple(F(int(x), 8) for x in group.replace(" ", "").split(","))
    return cells


ext_lo = eighths(P["tables"][0])
ext_hi = eighths(P["tables"][1])
ck("C8a", len(ext_lo) == len(ext_hi) == 4 and
   sum(ext_lo) == 1 and sum(ext_hi) == 1 and
   all(x >= 0 for x in ext_lo + ext_hi),
   "R03's two extremal tables %s and %s in eighths are non-negative and sum "
   "to 1" % (tuple(str(x) for x in ext_lo), tuple(str(x) for x in ext_hi)))
ck("C8b", margins(ext_lo)[:2] == margins(ext_hi)[:2] == (P0, P1),
   "both extremal tables carry the SAME margins p0=1/2, p1=5/8, as the record "
   "claims (got %s and %s)" % (margins(ext_lo)[:2], margins(ext_hi)[:2]))
ck("C8c", margins(ext_lo)[3] == SW_LO_REC and margins(ext_hi)[3] == SW_HI_REC,
   "the two tables attain the switching extremes %s and %s the record names"
   % (SW_LO_REC, SW_HI_REC))

ck("C7b", bool(US) and all(switching_of(u, RD) == u + (u - RD) for u in US),
   "R03's switching formula, as its own text spells it, equals u+d with d=u-RD "
   "from the four-cell definition -- so the parsed sign agrees with the model")
_probe_p = F(1, 3)
ck("C3e", rd_of(_probe_p) == margins(((1 - _probe_p) * (1 - q), (1 - _probe_p) * q,
                                      _probe_p * r, _probe_p * (1 - r)))[2],
   "R03's RD formula, as its own text spells it, equals p1-p0 computed from the "
   "two-sided four-cell table at an off-example p -- so the parsed sign agrees "
   "with the model rather than only with the record's two numbers")

# --------------------------------------------------------------------------
# C9 -- the closed form is checked as a FORMULA, over a grid of margins,
#       not only at the record's single instance.
# --------------------------------------------------------------------------
DEN = 16
grid_checked = 0
grid_bad = []
for i in range(DEN + 1):
    for j in range(DEN + 1):
        gp0, gp1 = F(i, DEN), F(j, DEN)
        us = enumerate_u(gp0, gp1, DEN)
        if not us:
            continue
        grid_checked += 1
        want = (max(F(0), gp1 - gp0), min(1 - gp0, gp1))
        got = (min(us), max(us))
        if want != got:
            grid_bad.append((gp0, gp1, want, got))
ck("C9a", grid_checked == (DEN + 1) ** 2,
   "every one of the %d margin pairs on the sixteenth grid is feasible and was "
   "enumerated (got %d)" % ((DEN + 1) ** 2, grid_checked))
ck("C9b", not grid_bad,
   "R03's closed-form bound equals the enumerated min/max of u at ALL %d margin "
   "pairs, not just its own instance (%d disagreements)"
   % (grid_checked, len(grid_bad)))

# --------------------------------------------------------------------------
# C10 -- R03 sect.1's sharpening of its own R02, which R03 asserts with no
#        witness: equal marginal P(T=1) is NOT sufficient without the same
#        U/T dependence. Constructed here as an exact counterexample.
# --------------------------------------------------------------------------
# Two latent joints over (U,T): identical P(U=1) and identical marginal P(T=1),
# different P(U=0,T=1), hence different p1 = P(U=1) + P(U=0,T=1).
#   joint = {(u,t): mass}
j_indep = {(0, 0): F(1, 2), (0, 1): F(1, 4), (1, 0): F(1, 6), (1, 1): F(1, 12)}
j_dep = {(0, 0): F(5, 12), (0, 1): F(1, 3), (1, 0): F(1, 4), (1, 1): F(0)}


def latent_summary(j):
    assert sum(j.values()) == 1
    pu = j[(1, 0)] + j[(1, 1)]
    pt = j[(0, 1)] + j[(1, 1)]
    p1_ = pu + j[(0, 1)]          # P(Y1=1) = P(U=1) + P(U=0, T=1)
    return pu, pt, p1_


su, sd = latent_summary(j_indep), latent_summary(j_dep)
ck("C10a", su[0] == sd[0] == F(1, 4),
   "both latent joints carry the same P(U=1)=1/4 (got %s, %s)" % (su[0], sd[0]))
ck("C10b", su[1] == sd[1] == F(1, 3),
   "both carry the same MARGINAL P(T=1)=1/3 (got %s, %s)" % (su[1], sd[1]))
ck("C10c", su[2] != sd[2],
   "yet they give different p1 (%s vs %s) -- so equal marginal P(T=1) is not "
   "sufficient without the same U/T dependence, exactly as R03 sect.1 states"
   % (su[2], sd[2]))
ck("C10d", j_indep[(0, 1)] == (1 - su[0]) * su[1],
   "the first joint is the independent one R02 stipulates "
   "(P(U=0,T=1) = P(U=0)P(T=1))")

# --------------------------------------------------------------------------
# verdict
# --------------------------------------------------------------------------
print()
bad = [c for c in CH if not c[1]]
for cid, ok, text in CH:
    print("[%s] %-5s %s" % ("ok" if ok else "FAIL", cid, text))
print()
print("subjects read: 2 of 2 | checks: %d | passed: %d | failed: %d"
      % (len(CH), len(CH) - len(bad), len(bad)))
if bad:
    print("FAILED: " + "; ".join(c[0] for c in bad))
sys.exit(1 if bad else 0)
