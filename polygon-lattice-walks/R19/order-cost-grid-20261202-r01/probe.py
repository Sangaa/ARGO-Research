"""Exact R19 deconvolution variance and planning cost by first-gap order m=3..10."""
from fractions import Fraction as F
from math import comb, factorial
import sys

SIGMAS=(F(0),F(1,10),F(1),F(5))

def radial_moments(max_k, roots=None):
    # Laurent coefficients of (2-z-z^-1)^k; roots average keeps exponents divisible by m.
    poly={0:1}; out=[]
    for k in range(max_k+1):
        val=F(poly.get(0,0)) if roots is None else F(sum(c for e,c in poly.items() if e % roots == 0))
        out.append(val)
        nxt={}
        for e,c in poly.items():
            nxt[e]=nxt.get(e,0)+2*c
            nxt[e+1]=nxt.get(e+1,0)-c
            nxt[e-1]=nxt.get(e-1,0)-c
        poly=nxt
    return out

def noisy(base,s2):
    return [sum((F(2**j*factorial(j)*comb(k,j)**2)*s2**j*base[k-j] for j in range(k+1)),F(0)) for k in range(len(base))]

def coeff(k,s2):
    return [F((-2)**j*factorial(j)*comb(k,j)**2)*s2**j for j in range(k+1)]

def inverse_mean(obs,k,s2,mutate=False):
    c=coeff(k,s2)
    if mutate and k>=1:c[1]+=s2
    return sum((c[j]*obs[k-j] for j in range(k+1)),F(0))

def variance(obs,target,k,s2):
    c=coeff(k,s2)
    second=sum((c[a]*c[b]*obs[2*k-a-b] for a in range(k+1) for b in range(k+1)),F(0))
    return second-target[k]**2

def ceilf(x): return (x.numerator+x.denominator-1)//x.denominator

def main(suppress_mutant=False):
    print("R19 exact Gaussian-deconvolution cost by m; n=1,r=1; iid isotropic Gaussian added to D")
    print("source main: e6254eac4e08e5c6294d4869bc68bd6a63dfe825")
    print("source R19 blob: 6775c3aa9b422919f439ba4d47ce1fdac68b91e5")
    print("sigma2 grid={0,1/10,1,5}; exact Fraction arithmetic")
    print("m sigma2 gap Vpoly Vcircle N95_normal_proxy_per_group")
    for m in range(3,11):
        p=radial_moments(2*m,roots=m); c=radial_moments(2*m)
        gap=p[m]-c[m]; expected=F(-2 if m%2 else 2)
        if gap!=expected: raise SystemExit(f"GAP_FAIL m={m}: {gap} != {expected}")
        base_n=None
        for s2 in SIGMAS:
            pn,cn=noisy(p,s2),noisy(c,s2)
            mp,mc=inverse_mean(pn,m,s2),inverse_mean(cn,m,s2)
            vp,vc=variance(pn,p,m,s2),variance(cn,c,m,s2)
            if mp!=p[m] or mc!=c[m] or vp<0 or vc<0:
                raise SystemExit(f"IDENTITY_OR_VARIANCE_FAIL m={m} sigma2={s2}")
            n=ceilf(F(49,25)**2*(vp+vc)/(gap*gap/4))
            if s2==0:base_n=n
            print(f"{m} {s2} {gap} {vp} {vc} {n}")
    print("NEGATIVE_CONTROL: mutate coefficient j=1 at m=3,sigma2=1/10")
    m=3;s2=F(1,10);p=radial_moments(2*m,roots=m);obs=noisy(p,s2)
    mutated=inverse_mean(obs,m,s2,mutate=not suppress_mutant)
    if mutated==p[m]:
        print("NEGATIVE_CONTROL=FAIL (mutation escaped)")
        return 1
    print(f"MUTATION_DETECTED expected={p[m]} observed={mutated}")
    print("RESULT=PASS")
    return 0

if __name__=="__main__":
    args=sys.argv[1:]
    if args not in ([],["--suppress-mutant"]):
        print("usage: probe.py [--suppress-mutant]")
        raise SystemExit(2)
    raise SystemExit(main(suppress_mutant=args==["--suppress-mutant"]))

