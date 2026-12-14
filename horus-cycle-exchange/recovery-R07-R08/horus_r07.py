import random,itertools

def solve(N,w,c,k):
 n=len(N); adj=[set() for _ in N]; owners={}
 for i,ns in enumerate(N):
  for x in ns: owners.setdefault(x,[]).append(i)
 for ids in owners.values():
  if len(ids)>3: return None
  for i,j in itertools.combinations(ids,2): adj[i].add(j);adj[j].add(i)
 if any(len(a)>2 for a in adj): return None
 best=0; seen=set(); visits=0
 for start in range(n):
  if start in seen: continue
  comp={start}; stack=[start]
  while stack:
   for j in adj[stack.pop()]-comp: comp.add(j);stack.append(j)
  seen|=comp; ends=[i for i in comp if len(adj[i])<2]; cyc=not ends; order=[]; cur=min(ends or comp); prev=-1
  while cur not in order:
   order.append(cur); nxt=adj[cur]-{prev};
   if not nxt: break
   prev,cur=cur,min(nxt)
  for a in range(len(order)):
   removed=set(); gain=0
   for b in range(len(order) if cyc else len(order)-a):
    i=order[(a+b)%len(order)]; new=N[i]-removed; removed.update(new);gain+=w[i]-sum(c[x] for x in new);visits+=len(N[i])
    if len(removed)>k: break
    best=max(best,gain)
 return best,visits

def brute(N,w,c,k):
 best=0
 for mask in range(1<<len(N)):
  ids=[i for i in range(len(N)) if mask>>i&1]; u=set().union(*(N[i] for i in ids))
  if len(u)<=k: best=max(best,sum(w[i] for i in ids)-sum(c[x] for x in u))
 return best
if __name__=='__main__':
 # Connected witness only: global optimum can combine disconnected components.
 N=[{0},{1}];w=[3,3];c=[1,1];assert solve(N,w,c,2)[0]==2 and brute(N,w,c,2)==4
 print('counterexample: connected maximum 2, global maximum 4')
 rng=random.Random(701); count=0
 for mask in range(4096):
  N=[{j for j in range(3) if mask>>(3*i+j)&1} for i in range(4)]
  for _ in range(5):
   w=[rng.randrange(10) for i in N];c=[rng.randrange(10) for j in range(3)];k=rng.randrange(4);r=solve(N,w,c,k)
   if r is not None:
    assert (r[0]>0)==(brute(N,w,c,k)>0);count+=1
 print('positive-witness comparisons',count)
