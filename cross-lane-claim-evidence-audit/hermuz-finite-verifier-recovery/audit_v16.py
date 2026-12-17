import audit_v15 as p, audit_v14 as v
import hashlib,json,itertools,random,statistics
from pathlib import Path
P=Path(__file__).parent
# Policy fixed before evaluating held-out outcomes: exploit until known marginal gain vanishes.
def adaptive(train,k,seed,feat,matrix):
 order=list(range(len(feat)));random.Random(seed).shuffle(order);chosen=[];seen=set()
 for _ in range(k):
  def score(i):
   gain=len((matrix[i]&train)-seen);d=min((len(feat[i]^feat[j]) for j in chosen),default=0)
   return gain,d
  i=max((i for i in order if i not in chosen),key=score);chosen.append(i);seen|=matrix[i]&train
 return chosen
if __name__=='__main__':
 old=json.loads((P/'audit_v15_results.json').read_text());assert hashlib.sha256(v.src.encode()).hexdigest()==old['target_sha256']
 refs=[p.evaluate(p.compilefn(v.src),c) for c in v.cases];feat=[r[1] for r in refs];fs=[p.compilefn(v.src.replace(a,b)) for _,a,b in v.spec];masks=[{j for j,f in enumerate(fs) if p.evaluate(f,c)[0]!=refs[i][0]} for i,c in enumerate(v.cases)]
 assert [sum(j in x for x in masks) for j in range(6)]==old['mutant_hits'];rows=[]
 for family in sorted({s[0] for s in v.spec}):
  hold={j for j,s in enumerate(v.spec) if s[0]==family};train=set(range(6))-hold;masked=[x&train for x in masks]
  for k,seed in itertools.product((2,4,8),range(20)):
   chosen=adaptive(train,k,seed,feat,masked);assert chosen==adaptive(train,k,seed,feat,masks);assert adaptive(train,k,seed,[frozenset()]*len(feat),masked)==p.select(train,k,seed,'greedy',feat,masked)
   hits=set.union(*(masks[i] for i in chosen));rows.append(dict(family=family,k=k,seed=seed,hidden=len(hits&hold),known=len(hits&train)))
 out=dict(prior_sha256=hashlib.sha256((P/'audit_v15.py').read_bytes()).hexdigest(),target_sha256=old['target_sha256'],rows=rows,summary=[dict(k=k,hidden=statistics.mean(r['hidden'] for r in rows if r['k']==k),known=statistics.mean(r['known'] for r in rows if r['k']==k)) for k in (2,4,8)],baseline=old['summary'],limits='retrospective same benchmark; not independent holdout; no runtime claim; gain-first with novelty tie-break')
 (P/'audit_v16_results.json').write_text(json.dumps(out,indent=2));print(out['prior_sha256'],out['summary'],out['baseline'])
