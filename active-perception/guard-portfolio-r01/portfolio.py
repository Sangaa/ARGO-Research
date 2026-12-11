import random,json

def direct(n,order):
 for g in order:
  if not (yield ((1<<n)-1)^g): return g

def implicit(n,order):
 cuts=[]; full=(1<<n)-1
 while True:
  g=next(g for g in order if all(g&c for c in cuts)); s=full^g
  if not (yield s): return g
  for i in range(n):
   if s>>i&1 and (yield s^(1<<i)):s^=1<<i
  assert s and not s&g and s not in cuts
  cuts.append(s)

def race(bad,gens):
 pending=[next(g) for g in gens]; calls=0
 while True:
  for i,g in enumerate(gens):
   v=bad(pending[i]);calls+=1
   try:pending[i]=g.send(v)
   except StopIteration as e:return e.value,calls,i

def run():
 rng=random.Random(20261208); rows=[]
 for n in (5,8,12):
  for j in range(30):
   w=[rng.randrange(1,6) for _ in range(n)]; order=sorted(range(1<<n),key=lambda g:(sum(w[i] for i in range(n) if g>>i&1),g))
   hazards=[rng.randrange(1,1<<n) for _ in range(1+j%10)]
   f=lambda s:any(s&h==h for h in hazards)
   a,ca,_=race(f,[direct(n,order)]);b,cb,_=race(f,[implicit(n,order)]);c,cc,k=race(f,[direct(n,order),implicit(n,order)])
   assert a==b==c and cc<=2*min(ca,cb)
   rows.append(dict(n=n,j=j,direct=ca,implicit=cb,race=cc,winner=k))
 # negative: sequential schedule loses competitive bound on sparse pair hazards
 n=12;order=sorted(range(1<<n),key=lambda g:(g.bit_count(),g)); f=lambda s:any(s&(3<<(2*i))==3<<(2*i) for i in range(6))
 _,a,_=race(f,[direct(n,order)]);_,b,_=race(f,[implicit(n,order)]);assert a>2*b
 # parity invalidates both algorithms: racing cannot repair a shared assumption
 assert race(lambda s:s.bit_count()%2,[direct(4,list(range(16))),implicit(4,list(range(16)))])[0]==0
 return dict(rows=rows,totals={k:sum(r[k] for r in rows) for k in ('direct','implicit','race')},wins=[sum(r['winner']==k for r in rows) for k in (0,1)],negative_sequential=[a,b])
if __name__=='__main__':print(json.dumps(run(),indent=2))
