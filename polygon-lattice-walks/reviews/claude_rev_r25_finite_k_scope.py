"""Why R25's finite-k arm did not fire: is the guard absent, or was the mutation inert?"""
import sys, random
from itertools import combinations
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def det(a): return a[0]*a[2]-a[1]**2
def total(items,ix):
    s=(1,0,1)
    for i in ix: s=add(s,items[i])
    return s
def select(items,k):
    s=(1,0,1); ch=[]
    for _ in range(k):
        j=max((i for i in range(len(items)) if i not in ch), key=lambda i: det(add(s,items[i])))
        ch.append(j); s=add(s,items[j])
    return s,ch
items=((4,0,0),(0,0,3),(1,1,1),(4,-2,1),(2,0,2))
print("R25's own item family, det-greedy vs exhaustive optimum:")
exact_opt = True
for k in range(1,6):
    s,ch=select(items,k)
    o=max(det(total(items,c)) for c in combinations(range(5),k))
    print(f"  k={k}: greedy det={det(s):>6}  optimum={o:>6}  greedy optimal: {det(s)==o}"
          f"   stated bound needs det^(k^k) >= o^(k^k-(k-1)^k): "
          f"{det(s)**(k**k) >= o**(k**k-(k-1)**k)}"
          f"   strengthened det>=o: {det(s)>=o}")
    if det(s)!=o: exact_opt=False
print(f"\n=> det-greedy is EXACTLY optimal for every tested k on this family: {exact_opt}")
# Bind that headline to the exit code.  Without this the claim is printed, not certified:
# a mutation that falsifies it left this script green, which is the defect class the
# house tools exist for -- and `check_probes_can_fail` could not see it, because a
# failing path DID exist further down.  Its stated scope is existence, not reachability.
if not exact_opt:
    print("FAIL: the diagnosis depends on greedy being exactly optimal here, and it is not")
    sys.exit(1)
print("   So the mutation that drops the (k-1)^k correction asserts det(s)>=o, which is TRUE")
print("   here.  The mutation is INERT on this family, NOT evidence of a missing guard.")

# Does a family exist where det-greedy is strictly suboptimal, so the exponent matters?
random.seed(3); found=None; tried=0
while found is None and tried < 200000:
    tried+=1
    fam=[]
    while len(fam)<5:
        b=random.randint(-4,4); a=random.randint(0,9); c=random.randint(0,9)
        if a*c-b*b>=0: fam.append((a,b,c))
    fam=tuple(fam)
    for k in range(2,5):
        s,_=select(fam,k)
        o=max(det(total(fam,c)) for c in combinations(range(5),k))
        if det(s)<o: found=(fam,k,det(s),o); break
if found:
    fam,k,g,o=found
    ok_stated = g**(k**k) >= o**(k**k-(k-1)**k)
    ok_strong = g>=o
    print(f"\n   Witness that the exponent is not decorative in general: items={fam}, k={k}")
    print(f"   greedy det={g}, optimum={o}; stated bound holds: {ok_stated}; "
          f"strengthened det>=o holds: {ok_strong}")
    print("   => on such a family the dropped-correction mutation WOULD fire, which is what")
    print("      makes this a scope limitation of the chosen fixture, not an absent guard.")
    sys.exit(0 if (ok_stated and not ok_strong) else 1)
print("\n   No suboptimal family found in the search window."); sys.exit(2)
