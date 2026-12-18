"""Sharpen the M5 planned-N power cell of PR #216 from 150 replicates.

Same statistic, same test, same planned N.  The polygon arm takes only five
distinct values, so its sample mean and variance are an exact function of
multinomial counts -- no per-draw array needed.  The circle arm is drawn
honestly: using the CLT to shortcut it would assume the normal approximation
whose adequacy is the thing under test.
"""
import math, sys, time
import numpy as np
from scipy.stats import t

D2=np.array([2.0-2.0*math.cos(2*math.pi*j/5) for j in range(5)])
V=D2**5                                   # polygon statistic values
Z95,Z80=1.6448536269514722,0.8416212335729143
N=math.ceil((Z95+Z80)**2/0.0043385887395**2)
R=int(sys.argv[1]) if len(sys.argv)>1 else 3000
# str.__hash__ is randomised per process (PYTHONHASHSEED), so an earlier
# draft of this line produced a different stream on every run. Literal only.
rng=np.random.default_rng(np.random.SeedSequence([20261203,5,169,4817]))
CH=2_000_000
rej=0; t0=time.time()
for _ in range(R):
    cnt=rng.multinomial(N,[0.2]*5)
    s1=float(cnt@V); s2=float(cnt@(V*V))
    ma=s1/N; va=(s2-N*ma*ma)/(N-1)
    cs1=cs2=0.0; left=N
    while left:
        k=min(CH,left); left-=k
        d2=2.0-2.0*np.cos(rng.random(k)*(2*math.pi)); f=d2**5
        cs1+=float(f.sum()); cs2+=float((f*f).sum())
    mb=cs1/N; vb=(cs2-N*mb*mb)/(N-1)
    se2=va/N+vb/N
    score=-(ma-mb)/math.sqrt(se2)
    df=se2**2/((va/N)**2/(N-1)+(vb/N)**2/(N-1))
    rej+= score>float(t.ppf(.95,df))
def wilson(k,n,z=1.959963984540054):
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h
lo,hi=wilson(rej,R)
print(f"N per group     = {N}")
# The elapsed seconds were printed here until 2026-12-18 and moved the log on
# every run (THOTH, Research #572). None of this record's claims is a timing,
# so the value goes to stderr and stdout keeps only what is asserted.
print(f"replicates      = {R}")
print(f"elapsed         = {time.time()-t0:.1f}s (stderr: not part of the compared log)",
      file=sys.stderr)
print(f"power           = {rej}/{R} = {rej/R:.4f}")
print(f"Wilson 95%      = [{lo:.4f}, {hi:.4f}]")
print(f"contains 0.80   = {lo<=0.80<=hi}")
print(f"PR #216 at 150  = 130/150 = 0.8667  [0.8031, 0.9120]")
