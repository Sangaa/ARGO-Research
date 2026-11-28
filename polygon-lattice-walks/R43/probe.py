from fractions import Fraction as F
from itertools import combinations, product
from math import comb


def subsets(n,k):
    return [sum(1<<i for i in t) for t in combinations(range(n),k)]


def success(R,T,r):
    v=F(1)
    for i,p in enumerate(r):
        if T>>i&1 and not R>>i&1:v*=p
    return v


def uniform(n,k,m,r):
    return sum(F(comb(m,j)*comb(n-m,k-j),comb(n,k))*r**(k-j)
               for j in range(max(0,k-n+m),min(m,k)+1))


def main():
    cases=checks=0
    for n in range(1,9):
        for k in range(1,n+1):
            tasks=subsets(n,k)
            for r in (F(0),F(1,2),F(1)):
                vals=[]
                for m in range(n+1):
                    R=(1<<m)-1
                    v=uniform(n,k,m,r)
                    assert v==sum(success(R,T,[r]*n) for T in tasks)/len(tasks)
                    # Fixed task, uniformly randomized retained set.
                    fixed=tasks[0]; sets=subsets(n,m)
                    assert v==sum(success(R,T=fixed,r=[r]*n) for R in sets)/len(sets)
                    if r==0:assert v==F(comb(m,k),comb(n,k))
                    vals.append(v);checks+=3 if r==0 else 2
                assert all(a<=b for a,b in zip(vals,vals[1:]))
                assert all(2*vals[i]<=vals[i-1]+vals[i+1] for i in range(1,n))
                cases+=1
    print('uniform cases:',cases,'exact formula checks:',checks)
    n=4;tasks=[T for T in range(1,1<<n)];marginals=0
    for r in product((F(0),F(1,2),F(1)),repeat=n):
        for T in tasks:
            for A in range(1<<n):
                for B in range(1<<n):
                    if A&B!=A:continue
                    for i in range(n):
                        b=1<<i
                        if B&b:continue
                        assert 0<=success(A|b,T,r)-success(A,T,r)<=success(B|b,T,r)-success(B,T,r)
                        marginals+=1
    print('supermodular marginal checks:',marginals)
    # epsilon singleton vs complementary pair; retention budget two.
    for q in range(3,101):
        p=F(1,q)
        def v(R):return (1-p)*int(R&3==3)+p*int(R&4==4)
        assert max(v(R) for R in subsets(3,2))==1-p
        assert v(4)>v(1)==v(2)==0 and v(5)==v(6)==p
    print('greedy counterexample cases: 98')
    for m in (10,20,50,80,100):
        print('N=100 k=3 retained',m,'no recovery',format(float(uniform(100,3,m,F(0))),'.8f'),'50% recovery',format(float(uniform(100,3,m,F(1,2))),'.8f'))
    print('all exact assertions passed; printed decimals are numerical proxies')


if __name__=='__main__':main()
