import ast, itertools as it, random, statistics as st, json, hashlib
from pathlib import Path
p=Path(__file__).with_name('audit_v11.py'); source=p.read_bytes(); tree=ast.parse(source)
# Load definitions only, avoiding execution of prior experiment.
body=[]
for node in tree.body:
 if isinstance(node,ast.For): break
 body.append(node)
ns={};exec(compile(ast.Module(body=body,type_ignores=[]),str(p),'exec'),ns)
cases, masks, families, mutants, traces, refs=[ns[k] for k in ('cases','masks','families','mutants','traces','refs')]
features={'branch': [x[:-1] for x in traces], 'output_zero':[(x[-1],) for x in traces], 'combined':traces,'constant':[(0,)]*len(cases)}
def select(train,k,seed,feat,matrix):
 order=list(range(len(cases)));random.Random(seed).shuffle(order); chosen=[];seen=set()
 for t in range(k):
  def score(i):
   gain=len((matrix[i]&train)-seen)
   d=min((sum(a!=b for a,b in zip(feat[i],feat[j])) for j in chosen),default=0)
   return (d,gain) if t%2 else (gain,d)
  i=max((i for i in order if i not in chosen),key=score);chosen.append(i);seen|=matrix[i]&train
 return chosen
rows=[]
for family,hidden in families.items():
 hold=set(hidden);train=set(mutants)-hold; masked=[s&train for s in masks]
 for k,seed in it.product((2,4,8),range(20)):
  for mode,feat in features.items():
   chosen=select(train,k,seed,feat,masked)
   assert chosen==select(train,k,seed,feat,masks)
   hits=set().union(*(masks[i] for i in chosen));rows.append(dict(family=family,k=k,seed=seed,mode=mode,hidden=len(hits&hold),known=len(hits&train)))
  assert select(train,k,seed,features['constant'],masked)==ns['select'](train,k,'greedy',seed,masked)
# Verify that ablation actually changes the metric, not merely its label.
changed=sum(sum(a!=b for a,b in zip(traces[i],traces[j]))!=sum(a!=b for a,b in zip(features['branch'][i],features['branch'][j])) for i,j in it.combinations(range(len(cases)),2))
assert changed>0
summary=[dict(k=k,mode=m,hidden=st.mean(r['hidden'] for r in rows if r['k']==k and r['mode']==m),known=st.mean(r['known'] for r in rows if r['k']==k and r['mode']==m)) for k in (2,4,8) for m in features]
prior=json.loads(p.with_name('audit_v11_results.json').read_text())
assert all(r['hidden']==next(s['hidden'] for s in prior['summary'] if s['k']==r['k'] and s['mode']=='behavior') for r in summary if r['mode']=='combined')
out=dict(source_sha256=hashlib.sha256(source).hexdigest(),summary=summary,rows=rows,changed_pair_distances=changed,total_pairs=len(cases)*(len(cases)-1)//2,scope='same synthetic program, retrospective ablation, not independent; equal selected test counts, no runtime comparison',resume='external program and independently specified oracle; freeze feature selection before evaluating held-out faults')
p.with_name('audit_v12_results.json').write_text(json.dumps(out,indent=2));print(json.dumps(summary));print(len(rows),changed,out['total_pairs'])
