#!/usr/bin/env python3
"""CLAUDE independent certificate — the mathematics of TOTO R20 and R21.

Every figure below is re-derived from the ROUNDS' PROSE, in code written here, not by
re-running or importing R20/probe.py or R21/probe.py. The rounds' own probes are read
only in ARM 5, where one is copied into a throwaway directory and mutated; nothing in
the repository is modified.

Exit 0 only if every named check passes. Run: python3 -I -B claude_rev_r20_r21_mathematics.py
"""
import os, shutil, subprocess, sys, tempfile, math, random
from itertools import product, combinations
from collections import Counter
from fractions import Fraction

CHECKS = []
def rec(name, got, want):
    ok = (got == want)
    CHECKS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: got={got} want={want}")

HERE = os.path.dirname(os.path.abspath(__file__))
LANE = os.path.dirname(HERE)            # polygon-lattice-walks/

# ---------------------------------------------------------------- R20
P = [(0,0),(1,0),(0,2)]
Q = [(0,0),(4,0),(0,5)]
A_raw = [(a+c,b+d) for (a,b) in P for (c,d) in Q]
B_raw = [(a-c,b-d) for (a,b) in P for (c,d) in Q]

def center_scale(S):
    n=len(S); mx=Fraction(sum(p[0] for p in S),n); my=Fraction(sum(p[1] for p in S),n)
    v=[(3*(Fraction(p[0])-mx), 3*(Fraction(p[1])-my)) for p in S]
    assert all(x.denominator==1 and y.denominator==1 for x,y in v), "scaling by 3 is not integral"
    return [(int(x),int(y)) for x,y in v]
A20, B20 = center_scale(A_raw), center_scale(B_raw)

def hull(pts):
    pts=sorted(set(pts))
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def half(ps):
        h=[]
        for p in ps:
            while len(h)>=2 and cr(h[-2],h[-1],p)<=0: h.pop()
            h.append(p)
        return h
    return half(pts)[:-1]+half(pts[::-1])[:-1]

def diff_law(S):
    c=Counter()
    for (x1,y1),(x2,y2) in product(S,repeat=2): c[(x1-x2,y1-y2)]+=1
    return c
def conv(c1,c2):
    r=Counter()
    for (x1,y1),v1 in c1.items():
        for (x2,y2),v2 in c2.items(): r[(x1+x2,y1+y2)]+=v1*v2
    return r
def sumset(S,n):
    cur=set(S)
    for _ in range(n-1): cur={(x1+x2,y1+y2) for (x1,y1) in cur for (x2,y2) in S}
    return cur

print("== R20: the construction, the example and its separators ==")
rec("R20.1 sum and difference supports each have nine distinct points",
    (len(set(A_raw)), len(set(B_raw))), (9,9))
rec("R20.2 both laws centre at the origin after centring and scaling by three",
    (sum(p[0] for p in A20), sum(p[1] for p in A20),
     sum(p[0] for p in B20), sum(p[1] for p in B20)), (0,0,0,0))
rec("R20.3 convex-hull vertex counts are four and six, so no isometry or similarity relates them",
    (len(hull(A20)), len(hull(B20))), (4,6))

dA,dB = diff_law(A20), diff_law(B20)
curA,curB = Counter(dA), Counter(dB); bins_total=0; eq_all=True
for n in range(1,6):
    if n>1: curA, curB = conv(curA,dA), conv(curB,dB)
    tA,tB = sum(curA.values()), sum(curB.values())
    pA = {k:Fraction(v,tA) for k,v in curA.items() if v}
    pB = {k:Fraction(v,tB) for k,v in curB.items() if v}
    eq_all &= (pA==pB); bins_total += len(pA)
rec("R20.4 pair-difference laws are equal as probability laws for n=1..5", eq_all, True)
rec("R20.5 nonzero pair-difference bins summed over n=1..5", bins_total, 5563)
rec("R20.6 endpoint support cardinalities at n=5", (len(sumset(A20,5)), len(sumset(B20,5))), (382,386))

def triple(S):
    c=Counter()
    for (x,y),(u,v),(s,t) in product(S,repeat=3): c[((x-u,y-v),(x-s,y-t))]+=1
    return c
TA,TB = triple(A20), triple(B20)
ev = ((-15,0),(-15,15))
rec("R20.7 the named triple event has probability 0 under A and 1/729 under B",
    (Fraction(TA[ev],729), Fraction(TB[ev],729)), (Fraction(0), Fraction(1,729)))
un = set(TA)|set(TB)
rec("R20.8 joint triple-difference union bins and unequal bins",
    (len(un), sum(1 for k in un if TA[k]!=TB[k])), (775,300))

def E_mixed(S):
    tot=Fraction(0)
    for (x,_),(u,_),(s,_) in product(S,repeat=3): tot += Fraction((x-u)**2*(x-s))
    return tot/len(S)**3
def E_third(S):
    mx=Fraction(sum(p[0] for p in S),len(S))
    return sum(Fraction((p[0]-mx)**3) for p in S)/len(S)
mA,mB = E_mixed(A20), E_mixed(B20)
rec("R20.9 the mixed third moment equals 130 and -126", (mA,mB), (Fraction(130),Fraction(-126)))
rec("R20.10 it equals the centred third moment of the x-coordinate, as the round derives",
    (mA==E_third(A20), mB==E_third(B20)), (True,True))
def third_of_sum(S,n):
    cur=Counter({0:1}); xs=Counter(p[0] for p in S)
    for _ in range(n):
        nxt=Counter()
        for a,va in cur.items():
            for b,vb in xs.items(): nxt[a+b]+=va*vb
        cur=nxt
    tot=sum(cur.values()); mu=Fraction(sum(k*v for k,v in cur.items()),tot)
    return sum(Fraction((k-mu)**3*v) for k,v in cur.items())/tot
rec("R20.11 the scalar separator scales as 256*n for n=1..4",
    [third_of_sum(A20,n)-third_of_sum(B20,n) for n in (1,2,3,4)],
    [Fraction(256*n) for n in (1,2,3,4)])

rng = random.Random(20261215); bad=0
for _ in range(25):
    Pp=[(rng.randint(-6,6),rng.randint(-6,6)) for _ in range(rng.randint(2,4))]
    Qq=[(rng.randint(-6,6),rng.randint(-6,6)) for _ in range(rng.randint(2,4))]
    S1=[(a+c,b+d) for (a,b) in Pp for (c,d) in Qq]
    S2=[(a-c,b-d) for (a,b) in Pp for (c,d) in Qq]
    if diff_law(S1)!=diff_law(S2): bad+=1
rec("R20.12 mu*~mu == nu*~nu beyond the one example, over 25 random (p,q) pairs", bad, 0)

# ---------------------------------------------------------------- R21
M=18; A21=(0,1,2,3,4,6,8,14,15); B21=(0,1,2,3,5,6,7,9,13)
def d(i,j,m=M): return min((i-j)%m,(j-i)%m)
def canon(S,m=M):
    return min(tuple(sorted(((e*x+t)%m) for x in S)) for e in (1,-1) for t in range(m))
def deck_k(S,k,sortit=False):
    c=Counter()
    for t in product(S,repeat=k):
        v=tuple(d(t[i],t[j]) for i,j in combinations(range(k),2))
        c[tuple(sorted(v)) if sortit else v]+=1
    return c
def tri_ordered(S,m=M):
    c=Counter()
    for i,j,k in product(S,repeat=3): c[((j-i)%m,(k-i)%m)]+=1
    return c
def tri_autocorr(S,m=M):
    c=Counter(); s=set(S)
    for x in S:
        for a in range(m):
            for b in range(m):
                if (x+a)%m in s and (x+a+b)%m in s: c[(a,b)]+=1
    return c

print("\n== R21: the counterexample, its search and its separator ==")
rec("R21.1 each law has nine distinct residues mod 18", (len(set(A21)),len(set(B21))), (9,9))
rec("R21.2 the two supports are noncongruent: canonical dihedral forms differ",
    canon(A21)!=canon(B21), True)
t3A,t3B = deck_k(A21,3), deck_k(B21,3)
rec("R21.3 ordered three-draw labelled distance laws are identical over 729 tuples, in 164 bins",
    (t3A==t3B, sum(t3A.values()), len(t3A)), (True,729,164))
oA,oB = tri_ordered(A21), tri_ordered(B21)
rec("R21.4 the oriented cyclic three-deck differs in 96 bins",
    sum(1 for k in set(oA)|set(oB) if oA[k]!=oB[k]), 96)
aA,aB = tri_autocorr(A21), tri_autocorr(B21)
rec("R21.5 the 96 figure is invariant under the other three-deck convention",
    sum(1 for k in set(aA)|set(aB) if aA[k]!=aB[k]), 96)
q4A,q4B = deck_k(A21,4), deck_k(B21,4)
u4 = set(q4A)|set(q4B); diff4 = sorted(k for k in u4 if q4A[k]!=q4B[k])
rec("R21.6 four draws: 6561 per law, 2716 union bins, 864 differing",
    (sum(q4A.values()), len(u4), len(diff4)), (6561,2716,864))
rec("R21.7 the first lexicographic differing bin and its counts",
    (diff4[0], q4A[diff4[0]], q4B[diff4[0]]), ((1,1,2,2,1,3),4,2))
w=(1,1,8,2,7,9)
rec("R21.8 the all-distinct witness has probability 0 under A and 1/6561 under B",
    (q4A[w], q4B[w]), (0,1))
m2A=Counter(); m2B=Counter()
for k,v in t3A.items(): m2A[k[0]]+=v
for k,v in t3B.items(): m2B[k[0]]+=v
rec("R21.9 equality at order three marginalises to equality at order two, so four is required",
    (m2A==m2B, q4A!=q4B), (True,True))
ch=[2*math.sin(math.pi*t/M) for t in range(0,M//2+1)]
rec("R21.10 chord length is strictly increasing in the integer index on [0,m/2]",
    all(ch[t]<ch[t+1] for t in range(len(ch)-1)), True)

# R21's stated search, implemented from the prose
def sig(S,m):
    c=Counter()
    for a,b,cc in combinations(sorted(S),3):
        c[tuple(sorted((d(a,b,m),d(a,cc,m),d(b,cc,m))))]+=1
    return tuple(sorted(c.items()))
def stated_search():
    tested=0
    for m in range(6,19):
        for k in range(3,m//2+1):
            seen={}
            for tail in combinations(range(1,m),k-1):
                S=(0,)+tail
                if tuple(sorted(S))!=canon(S,m): continue
                tested+=1
                h=sig(S,m)
                if h in seen: return (m,k,seen[h],tuple(sorted(S)),tested)
                seen[h]=tuple(sorted(S))
    return None
res = stated_search()
rec("R21.11 the stated search is reproducible from the prose: first duplicate, pair and count",
    res, (18,9,A21,B21,8230))

# ---------------------------------------------------------------- arms
print("\n== ARMS: controls that must fire ==")
rec("ARM1 moving one index of A breaks the order-three equality",
    deck_k((0,1,2,3,4,6,8,14,16),3)==t3B, False)
rec("ARM2 replacing the chord metric with a directed difference breaks it",
    Counter(tuple((t[i]-t[j])%M for i,j in combinations(range(3),2)) for t in product(A21,repeat=3))
    == Counter(tuple((t[i]-t[j])%M for i,j in combinations(range(3),2)) for t in product(B21,repeat=3)),
    False)
rec("ARM3 perturbing one point of A20 changes its hull count, so R20.3 is not vacuous",
    len(hull(A20[:-1]+[(0,0)]))!=4, True)
s4A,s4B = deck_k(A21,4,True), deck_k(B21,4,True)
rec("ARM4 the sorted six-distance list ALSO separates the pair at order four",
    (s4A!=s4B, sum(1 for k in set(s4A)|set(s4B) if s4A[k]!=s4B[k]), len(set(s4A)|set(s4B))),
    (True,40,179))
rec("ARM4b and order three stays identical under sorting, so 'exactly four' survives either observable",
    deck_k(A21,3,True)==deck_k(B21,3,True), True)

# ARM5: the round's own probe, copied and mutated in a throwaway directory
arm5 = ("UNAVAILABLE", "UNAVAILABLE")
src = os.path.join(LANE, "R21", "probe.py")
if os.path.isfile(src):
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(src, os.path.join(td,"probe.py"))
        base = subprocess.run([sys.executable,"-I","-B","probe.py"],cwd=td,
                              capture_output=True,text=True)
        txt = open(os.path.join(td,"probe.py")).read()
        old = ("    return Counter(tuple(dist(t[i],t[j],m) for i,j in "
               "combinations(range(k),2)) for t in product(s,repeat=k))")
        new = ("    return Counter(tuple(sorted(dist(t[i],t[j],m) for i,j in "
               "combinations(range(k),2))) for t in product(s,repeat=k))")
        n_sites = txt.count(old)
        open(os.path.join(td,"probe.py"),"w").write(txt.replace(old,new))
        mut = subprocess.run([sys.executable,"-I","-B","probe.py"],cwd=td,
                             capture_output=True,text=True)
        rec("ARM5a the mutation has exactly one site and is not inert", 
            (n_sites, mut.stdout != base.stdout), (1, True))
        rec("ARM5b the mutated probe still exits 0 and still prints 'all assertions passed'",
            (base.returncode, mut.returncode, "all assertions passed" in mut.stdout),
            (0, 0, True))
        bl, ml = base.stdout.splitlines(), mut.stdout.splitlines()
        moved = sum(1 for a,b in zip(bl,ml) if a!=b)
        figs = tuple(("164" in " ".join(bl) and "164" not in " ".join(ml),
                      "2716" in " ".join(bl) and "2716" not in " ".join(ml),
                      "864" in " ".join(bl) and "864" not in " ".join(ml)))
        rec("ARM5c yet four of its printed lines move, carrying 164, 2716 and 864 away",
            (len(bl), len(ml), moved, figs), (8, 8, 4, (True,True,True)))
        rec("ARM5d the figures the search and the three-deck report are untouched, so the mutation is confined",
            ("8230" in " ".join(ml), "differing: 96" in " ".join(ml).replace("bins differing:","differing:")),
            (True, True))
        arm5 = (base.returncode, mut.returncode)
else:
    CHECKS.append(("ARM5 subject probe not found", False))
    print("[FAIL] ARM5 subject probe not found at " + src)

bad = [n for n,ok in CHECKS if not ok]
print(f"\nCLAUDE_REV_R20_R21_MATHEMATICS: {len(CHECKS)-len(bad)} of {len(CHECKS)} checks passed")
if bad:
    print("FAILED: " + "; ".join(bad))
    sys.exit(1)
sys.exit(0)
