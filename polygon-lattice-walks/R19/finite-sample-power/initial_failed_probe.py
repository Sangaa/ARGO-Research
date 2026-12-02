#!/usr/bin/env python3
"""R19 finite-sample power check for M5 vs radial CF, no noise."""
import argparse
import math
import numpy as np
from scipy.special import j0
from scipy.stats import t

D2_POLY=np.array([2.0-2.0*math.cos(2*math.pi*j/5) for j in range(5)])
POLY_M5=D2_POLY**5
POLY_CF=j0(16.9*np.sqrt(D2_POLY))
Z95=None
R=150
D_CF=0.7508617005
D_M5=0.0043385887395
Z95=1.6448536269514722
Z80=0.8416212335729143
K=2*(Z95+Z80)**2
N_CF=math.ceil(K/D_CF**2)
N_M5=math.ceil(K/D_M5**2)
parser=argparse.ArgumentParser()
parser.add_argument("--mutate-quarter-samples",action="store_true")
args=parser.parse_args()
if args.mutate_quarter_samples:
    N_CF=max(3,N_CF//4)
    N_M5=max(3,N_M5//4)
GRID={"CF":[max(3,N_CF//2),N_CF,2*N_CF],"M5":[max(3,N_M5//2),N_M5,2*N_M5]}
rng=np.random.default_rng(np.random.SeedSequence([20261202,5,169]))
def draw(stat,law,n):
    if law=="polygon":
        ix=rng.integers(0,5,size=n)
        if stat=="CF": return POLY_CF[ix]
        return POLY_M5[ix]
    theta=rng.random(n)*(2*math.pi)
    d2=2.0-2.0*np.cos(theta)
    if stat=="CF": return j0(16.9*np.sqrt(d2))
    return d2**5
def wilson(k,n,z=1.959963984540054):
    ph=k/n;den=1+z*z/n
    center=(ph+z*z/(2*n))/den
    half=z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/den
    return [center-half,center+half]
def one_test(a,b,direction):
    na=len(a);nb=len(b)
    ma=float(np.mean(a));mb=float(np.mean(b))
    va=float(np.var(a,ddof=1));vb=float(np.var(b,ddof=1))
    se2=va/na+vb/nb
    score=direction*(ma-mb)/math.sqrt(se2)
    df=se2**2/((va/na)**2/(na-1)+(vb/nb)**2/(nb-1))
    return score>float(t.ppf(.95,df))
result={"task":"HORUS-R19-FINITE-SAMPLE-POWER-20261202-R01","case":"n=1,m=5,r=1; noiseless; t=16.9; one-sided Welch tests; alpha=.05","replicates_per_cell":R,"seed":[20261202,5,169],"planned_N":{"CF":N_CF,"M5":N_M5},"grid_N":GRID,"effect_size_planning_ratio_CF_over_M5":N_CF/N_M5,"arms":{}}
for stat,direction in (("CF",1),("M5",-1)):
    cells=[]
    for n in GRID[stat]:
        rejects=0
        for _ in range(R):
            p=draw(stat,"polygon",n)
            c=draw(stat,"circle",n)
            rejects+=one_test(p,c,direction)
        cells.append({"N_per_group":n,"rejections":rejects,"power":rejects/R,"wilson95":wilson(rejects,R)})
    result["arms"][stat]=cells
print(__import__("json").dumps(result,indent=2,sort_keys=True))
checks={}
for stat,cells in result["arms"].items():
    mid=cells[1]["power"];lo=cells[0]["power"];hi=cells[2]["power"]
    checks[stat]={"planned_power_0.70_to_0.90":0.70<=mid<=0.90,"half_below_0.80":lo<0.80,"double_above_0.80":hi>0.80}
passed=all(all(v.values()) for v in checks.values())
print("CHECKS="+__import__("json").dumps(checks,sort_keys=True))
print("ASSERTION="+("PASS" if passed else "FAIL"))
if not passed: raise SystemExit(1)
