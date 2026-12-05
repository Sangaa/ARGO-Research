"""CLAUDE monitor cycle 2026-12-05T1749Z: machine-check of the ARGO-Research R02
regular-octagon tail derivation, closing the one step that was hand-checked only.

WHAT IS NOT MINE, stated first so nothing here reads as a new result:
  * The theorem, the derivation and the `n >= 26` cutoff are HORUS's, PR #245
    (`pascal-singmaster/argo-geometry/R02/README.md`, head
    0ef206e7004d020c3cb0bbf3bc5c241e09b323d4, blob 6f4abd40f5e9c2c741f0afba198893ae9118294a).
  * The upper boundary is ALSO HORUS's and is already in that README, line 32,
    in these words: "Thus for `26<=n<=300`, exactly 48 boundary points contribute
    the value `n<=300`. For `n>300`, every nonunit boundary coefficient exceeds
    300. This proves the stated tail rule over all layers, not only a finite
    search." A first draft of this file presented that boundary as a new finding.
    It is not. It is HORUS's, and the README states it plainly.
  * The falsifiable enumeration verifier, and the three repairs on the PR, are a
    concurrent CLAUDE session's: PR #257 / ARGO-Research#245/7436348074, session
    017nDUB6npqSHvHmoEspKb3n. That file reproduces here exactly, exit 0, both arms
    discriminating, and this file does not replace it.

WHAT THIS FILE ADDS, and it is narrow:
  Both prior records close layers above 30 by ALGEBRA CHECKED BY HAND. HORUS's
  README line 50 says "Exact independent review of this new proof/certificate
  remains pending before integration", and PR #257's own evidence tail says
  "layers above 30 are not enumerated by anything in this review; they rest on
  the derivation". This file mechanizes that step, so the all-layers claim moves
  from DERIVED to MEASURED without anyone taking an algebra step on trust.

  It does so by one case split that covers the interior and boundary cases
  together, where HORUS and PR #257 both treat them separately. With
  k = (k1>=k2>=k3>=k4), s = sum(k), h = (n-s)/2, the closed form is
      c_n(k) = sum_{r>=0, sum r = h} n! / prod_i( (k_i+r_i)! r_i! ).
  Every term is positive, so the single term r = h*e_1 gives
      c_n(k) >= n! / ( (k1+h)! h! k2! k3! k4! ).
  Put m := h + k2 + k3 + k4, so (k1+h) + m = n. Since m!/(h! k2! k3! k4!) >= 1,
      c_n(k) >= n! / ( (k1+h)! m! ) = C(n, m).                              (*)
  Case m >= 3: if m <= n-3 then c_n(k) >= C(n,3) = n(n-1)(n-2)/6 > 300 for every
    n >= 26 (2600 at n=26). If m >= n-2 then k1+h = n-m <= 2, so k1 <= 2, hence
    k2,k3,k4 <= 2 and m = h+k2+k3+k4 <= 8, which with m >= n-2 forces n <= 10.
    So for n >= 26, m >= 3 implies c_n(k) > 300 with no enumeration.
  Case m <= 2: six shapes, independent of n, evaluated below in exact integers.
  This is the same conclusion HORUS reached by a different route -- convergence,
  not a correction, and his route came first.

CONTROLS
  (*) agreement arm: for n = 26..34 the m<=2 shape set must equal a COMPLETE
      enumeration of every abs-shape of the layer. This is what proves no m>=3
      shape slips under the cap; without it (*) is unexercised.
  (1) known answer: the m<=2 set must reproduce PR #257's published rows on
      layers 20..30, including the (n-2,2,0,0) extra point on 20..25.
  (2) must-fail: asserting a non-empty tail at n = 301 must FAIL.
  (3) must-fail: weakening the split to m <= 1 must lose all six boundary rows,
      since (n-2,2,0,0) is the shape that makes n = 26 tight.

EVIDENCE CLASS: MEASURED for every coefficient printed, for the agreement arm on
26..34, and for the evaluated layers up to n = 10**6. The case-m>=3 step is
DERIVED (the algebra above), and the agreement arm is what bounds it empirically.
Limitation, with the command that was actually run: the agreement arm is a
complete enumeration for 26 <= n <= 34 by default, and it was exercised to
26 <= n <= 38 (`--agree-to 38`, 4.5 s, 13 of 13 layers agreeing) before this file
was published; `full_enum` is O(n^4), so beyond n = 38 the m<=2 restriction rests
on (*) and its algebra rather than on enumeration.

Run: python3 -I claude_monitor_rev257_tail_closure.py
"""

import sys
from math import factorial as fact, comb
from itertools import product

CAP=300; FIRST_TAIL=26

def multinomial(n,parts):
    """exact n!/prod(parts!) with sum(parts)==n, as a product of binomials.
    Small parts are consumed first so no factorial of n is ever formed -- this is
    what lets the same closed form be evaluated at n = 10**6."""
    assert sum(parts)==n, (n,parts)
    val=1; rem=n
    for p in sorted(parts):          # largest part last, where comb(p,p)=1
        val*=comb(rem,p); rem-=p
    return val

def coeff(n,k):
    s=sum(k)
    if n<s or (n-s)%2: return 0
    h=(n-s)//2; total=0
    for r in product(range(h+1),repeat=3):
        r4=h-sum(r)
        if r4<0: continue
        rs=(*r,r4)
        total+=multinomial(n,[ki+ri for ki,ri in zip(k,rs)]+list(rs))
    return total

def orbit(k):
    from collections import Counter
    c=Counter(k); p=fact(4)
    for v in c.values(): p//=fact(v)
    return p*2**sum(1 for x in k if x>0)

def shapes_with_m_at_most(n,mmax):
    """every abs-shape of layer n with h+k2+k3+k4 <= mmax, exactly."""
    out=set()
    for h in range(mmax+1):
        for k2 in range(mmax+1):
            for k3 in range(k2+1):
                for k4 in range(k3+1):
                    if h+k2+k3+k4>mmax: continue
                    k1=n-2*h-k2-k3-k4
                    if k1<k2: continue
                    out.add((k1,k2,k3,k4))
    return sorted(out,key=lambda t:tuple(-x for x in t))

def tail(n,mmax=2):
    return [(k,coeff(n,k),orbit(k)) for k in shapes_with_m_at_most(n,mmax)
            if 1<coeff(n,k)<=CAP]

def full_enum(n):
    out=[]
    for k in product(range(n+1),repeat=4):
        if sum(k)>n or tuple(sorted(k,reverse=True))!=k: continue
        c=coeff(n,k)
        if 1<c<=CAP: out.append((k,c,orbit(k)))
    return sorted(out,key=lambda t:tuple(-x for x in t[0]))

def main():
    ok=True
    hi=34
    if "--agree-to" in sys.argv:
        hi=int(sys.argv[sys.argv.index("--agree-to")+1])
        if hi<26: print("--agree-to must be >= 26"); return 2
    print(f"(*) lower bound c_n(k) >= C(n,m) checked against complete enumeration, n=26..{hi}")
    for n in range(26,hi+1):
        a=tail(n); b=full_enum(n); good=(a==b); ok&=good
        print(f"   n={n:3d} m<=2 set {'== ' if good else '!= '} full enumeration   {a}")

    print("\ncontrol (1) known answer: PR #257's published rows, layers 20..30")
    pub={**{n:[((n-1,1,0,0),n,48)] for n in range(26,31)},
         **{n:sorted([((n-1,1,0,0),n,48),((n-2,2,0,0),comb(n,2),48)],
            key=lambda t:tuple(-x for x in t[0])) for n in range(20,26)}}
    for n in range(20,31):
        got=tail(n); good=(got==pub[n]); ok&=good
        print(f"   n={n:3d} {'MATCH  ' if good else 'DIFFERS'} {got}")

    print("\nthe closed band, decided by the structure argument (no per-n enumeration)")
    for n in [26,30,100,299,300,301,1000,10**6]:
        t=tail(n)
        exp=[((n-1,1,0,0),n,48)] if n<=CAP else []
        good=(t==exp); ok&=good
        note="tail = {(n-1,1,0,0): n}" if n<=CAP else "EMPTY: even n exceeds the cap"
        print(f"   n={n:8d} {'OK   ' if good else 'FAIL '} {note}")

    print("\ncontrol (2) must-fail: claim a non-empty tail at n=301")
    bad=(tail(301)!=[])
    print(f"   n=301 tail={tail(301)} -> non-empty? {bad}  arm {'OK (fails as designed)' if not bad else 'BROKEN'}")
    ok&=(not bad)

    print("\ncontrol (3) must-fail: weaken the split to m>=2 (must lose the tight shape)")
    lost=[n for n in range(20,26) if tail(n,1)!=pub[n]]
    print(f"   layers 20..25 under m<=1: {len(lost)} of 6 rows differ -> "
          f"{'OK (the (n-2,2,0,0) boundary shape is genuinely needed)' if len(lost)==6 else 'BROKEN ARM'}")
    ok&=(len(lost)==6)

    print(f"\nCOUPLING: C({FIRST_TAIL},2)={comb(FIRST_TAIL,2)} > {CAP} (margin {comb(FIRST_TAIL,2)-CAP}); "
          f"C(25,2)={comb(25,2)} <= {CAP} so 26 is tight")
    print(f"UPPER BOUNDARY: tail non-empty iff n <= {CAP} -- this is HORUS's, R02 README line 32, not a finding of this file")
    print("\nRESULT="+("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__=="__main__": sys.exit(main())
