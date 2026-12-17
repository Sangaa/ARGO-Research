import itertools as it, random, statistics as st, json, hashlib
from pathlib import Path
# Synthetic shipping quote engine; traces contain branch outcomes, not mutant results.
cases=list(it.product([0,1,5,10,11,20],[0,1,2],[0,1],[0,1],[0,1]))
families={'boundary':['weight_edge','free_edge'],'policy':['ignore_remote','ignore_member'],'arithmetic':['rate','rounding'],'interaction':['remote_member','heavy_express']}
def quote(x,m=None):
 w,z,e,member,coupon=x
 heavy=w>10 if m!='weight_edge' else w>=10
 remote=z==2 and m!='ignore_remote'
 free=member and w<=5 if m!='free_edge' else member and w<5
 if m=='ignore_member':free=False
 price=0 if free else 5+w*(3 if m=='rate' else 2)
 if heavy:price+=8
 if remote:price+=7
 if e:price+=6
 if coupon:price=max(0,price-3)
 if m=='remote_member' and remote and member:price-=7
 if m=='heavy_express' and heavy and e:price-=8
 if m=='rounding' and price%2:price+=1
 return price,(heavy,remote,free,bool(e),bool(coupon),price==0)
mutants=sum(families.values(),[]); refs=[quote(x) for x in cases]; traces=[r[1] for r in refs]
masks=[{m for m in mutants if quote(x,m)[0]!=r[0]} for x,r in zip(cases,refs)]
assert all(any(m in s for s in masks) for m in mutants)
assert all(quote(x)[0]==r[0] for x,r in zip(cases,refs))
def select(train,k,mode,seed, matrix):
 rng=random.Random(seed); order=list(range(len(cases)));rng.shuffle(order); p=[];seen=set()
 for t in range(k):
  def score(i):
   gain=len((matrix[i]&train)-seen)
   if mode=='input':d=min((sum(abs(a-b)/s for a,b,s in zip(cases[i],cases[j],[20,2,1,1,1])) for j in p),default=0)
   elif mode=='behavior':d=min((sum(a!=b for a,b in zip(traces[i],traces[j])) for j in p),default=0)
   else:d=0
   return (d,gain) if mode in ('input','behavior') and t%2 else (gain,d)
  i=next(i for i in order if i not in p) if mode=='random' else max((i for i in order if i not in p),key=score)
  p.append(i);seen|=matrix[i]&train
 return p
rows=[]
for family,hold in families.items():
 hold=set(hold);train=set(mutants)-hold;masked=[s&train for s in masks]
 for k in (2,4,8):
  for seed in range(20):
   for mode in ('random','greedy','input','behavior'):
    p=select(train,k,mode,seed,masked);assert p==select(train,k,mode,seed,masks)
    hits=set().union(*(masks[i] for i in p));rows.append(dict(family=family,k=k,seed=seed,mode=mode,hidden=len(hits&hold),known=len(hits&train)))
summary=[dict(k=k,mode=m,hidden=st.mean(r['hidden'] for r in rows if r['k']==k and r['mode']==m)) for k in (2,4,8) for m in ('random','greedy','input','behavior')]
# negative control: constant trace destroys behavioral discrimination
assert len(set(traces))>1
old=traces[:];traces[:]=[old[0]]*len(old)
assert all(select(set(mutants),4,'behavior',s,masks)==select(set(mutants),4,'greedy',s,masks) for s in range(20));traces[:]=old
out=dict(source_sha256=hashlib.sha256(Path(__file__).with_name('audit_v10.py').read_bytes()).hexdigest(),cases=len(cases),families=families,summary=summary,rows=rows,scope='same-author synthetic program and faults; descriptive, equal test counts, no independent validation; trace includes zero-price output feature',resume='compare trace features with output feature removed; test unseen program from independent author')
Path(__file__).with_name('audit_v11_results.json').write_text(json.dumps(out,indent=2));print(json.dumps(summary));print(len(rows))
