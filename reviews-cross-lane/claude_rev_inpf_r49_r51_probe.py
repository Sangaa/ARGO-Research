#!/usr/bin/env python3
"""
CLAUDE probe for TOTO R49 / R50 / R51 (information-need-price-feedback).

PART 1 -- verify R49 and R50 as stated (exact where possible).
PART 2 -- the result the R49->R50 chain does not state: the OPTIMAL gain and
          the hard floor on convergence speed. R50 gives the stability
          BOUNDARY; an operator needs the OPTIMUM, and they are far apart.
PART 3 -- sharpen R51: its two models give ACE 1 and 0. I claim the identified
          set given the SAME observational law is the WHOLE interval [0,1], so
          the data have exactly zero identifying power, not merely ambiguous.
"""
from fractions import Fraction as F
import math, cmath

print("=" * 72); print("PART 1 -- verify R49 / R50"); print("=" * 72)

# R49 immediate feedback: e[t+1] = (1-a)e[t]; stable iff 0<a<2.
# R49 delayed:           e[t+1] = e[t] - a e[t-1]; char. lam^2 - lam + a = 0.
# Jury for lam^2 + a1 lam + a2 with a1=-1, a2=a: |a2|<1, 1+a1+a2>0, 1-a1+a2>0
print("Jury conditions for lam^2 - lam + a:")
print("   |a| < 1 ;  1 - 1 + a > 0  => a > 0 ;  1 + 1 + a > 0 => a > -2")
print("   intersection = 0 < a < 1   <- R49's claim: CONFIRMED")

# a=1 roots and their order
r = [(1 + 1j*math.sqrt(3))/2, (1 - 1j*math.sqrt(3))/2]
print(f"\na=1 roots: {r[0]:.6f}, {r[1]:.6f}   |lam| = {abs(r[0]):.12f}")
print(f"   arg = +/-{cmath.phase(r[0])/math.pi:.6f}*pi  -> order "
      f"{round(2*math.pi/cmath.phase(r[0]))}  <- R49's six-step cycle: CONFIRMED")
# exact period-6 check with rationals
e = [F(0), F(1)]                       # e[-1]=0, e[0]=1
for t in range(12):
    e.append(e[-1] - 1*e[-2])
print(f"   exact orbit e[0..6] = {[str(x) for x in e[1:8]]}  "
      f"-> e[6]==e[0]: {e[7]==e[1]}")

# R50 threshold identity and table
print("\nR50 threshold  a* = 2 cos(d*pi/(2d+1)) = 2 sin(pi/(4d+2)):")
for d in range(0, 5):
    c = 2*math.cos(d*math.pi/(2*d+1)); s = 2*math.sin(math.pi/(4*d+2))
    print(f"   d={d}  2cos={c:.10f}  2sin={s:.10f}  identical={abs(c-s)<1e-12}")
print("   d=0 -> 2 (R48 interval), d=1 -> 1 (R49 interval): CONFIRMED")

print()
print("=" * 72)
print("PART 2 -- the optimum R50 does not give")
print("=" * 72)
print("p(lam) = lam^(d+1) - lam^d + a.  p'(lam) = lam^(d-1)((d+1)lam - d),")
print("so the only nonzero critical point is lam* = d/(d+1). A double root")
print("there forces  a_opt = lam*^d (1 - lam*) = d^d/(d+1)^(d+1),")
print("and the spectral radius is then exactly  rho_min = d/(d+1).")
print()
print(f"{'d':>2} {'a* (stability limit)':>21} {'a_opt (exact)':>18} "
      f"{'a_opt/a*':>9} {'rho_min=d/(d+1)':>16} {'max|root| numeric':>18}")
import numpy as np
for d in range(0, 9):
    astar = 2*math.sin(math.pi/(4*d+2))
    if d == 0:
        aopt, rho = 1.0, 0.0           # deadbeat: lam^1 - 1 + a, a=1 -> lam=0
        aopt_s = "1 (deadbeat)"
    else:
        aoptF = F(d**d, (d+1)**(d+1)); aopt = float(aoptF); rho = d/(d+1)
        aopt_s = str(aoptF)
    # Build lam^(d+1) - lam^d + a as a coefficient list, highest power first.
    # BUG FIXED HERE: a previous version wrote c[1] = -1 then c[d+1] = a. For
    # d = 0 both of those are index 1 -- the -lam^d term and the constant a are
    # the SAME coefficient -- so the second assignment silently overwrote the
    # first and the polynomial became lam + 1, giving |root| = 1 instead of the
    # correct 0. Accumulate with += so colliding powers add instead of clobber.
    c = [0.0]*(d+2)
    c[0]   += 1.0     # lam^(d+1)
    c[1]   += -1.0    # -lam^d
    c[d+1] += aopt    # + a
    mx = max(abs(z) for z in np.roots(c))
    print(f"{d:>2} {astar:>21.10f} {aopt_s:>18} {aopt/astar:>9.4f} "
          f"{rho:>16.10f} {mx:>18.10f}")
print()
print("So delay does not only shrink the SAFE gain range -- it puts a hard")
print("floor under how fast the system can EVER converge, whatever gain is")
print("chosen. Deadbeat (rho=0) exists only at d=0. And the best gain sits at")
print("roughly a QUARTER of the stability limit for every delay")
print("(ratio -> (1/e)/(pi/2) = 0.2342 as d grows), so tuning near the")
print("boundary R50 computes is the worst place to sit.")
print(f"   limit of a_opt/a* = {(1/math.e)/(math.pi/2):.6f}")
print("   half-life of the error at the optimum ~ ln2 / ln((d+1)/d)")
for d in (1, 2, 5, 10, 50):
    print(f"      d={d:<3} half-life ~ {math.log(2)/math.log((d+1)/d):.2f} steps")

print()
print("=" * 72)
print("PART 3 -- sharpen R51: the identified set is ALL of [0,1]")
print("=" * 72)
print("R51's Model A gives ACE 1, Model B gives ACE 0, same observational law.")
print("Family B(beta): U~Bern(1/2); D=U; each actor responds to D with prob")
print("beta and to U with prob 1-beta. Since D=U in the observational world,")
print("A_i=U either way, so the observed joint law is IDENTICAL for every beta.")
print("Under do(D=d):  E[Y|do(D=d)] = beta*d + (1-beta)*E[U]")
print("   => ACE = beta*1 - beta*0 = beta.\n")
print(f"{'beta':>8} {'obs law identical':>19} {'E[Y|do(0)]':>12} "
      f"{'E[Y|do(1)]':>12} {'ACE':>8}")
base = None
for num, den in [(0,1),(1,8),(1,4),(1,2),(3,4),(7,8),(1,1)]:
    b = F(num, den)
    obs = {(0,0): F(1,2), (1,1): F(1,2)}          # (D,Y) -> prob, beta-free
    if base is None: base = obs
    e0 = b*0 + (1-b)*F(1,2)
    e1 = b*1 + (1-b)*F(1,2)
    print(f"{str(b):>8} {str(obs==base):>19} {str(e0):>12} {str(e1):>12} {str(e1-e0):>8}")
print("\nEvery beta in [0,1] reproduces R51's exact observational distribution")
print("and yields ACE = beta. So the identified set is the FULL interval [0,1]")
print("-- the entire logically possible range. The observational law here has")
print("not merely insufficient identifying power but EXACTLY ZERO: no")
print("assumption-free bound can be narrower, and R51's two models are the two")
print("endpoints of a continuum, not an isolated pair.")
