import ast, inspect, textwrap, hashlib, itertools, random, sys, json, statistics
from pathlib import Path
P=Path(__file__).parent
# Frozen protocol: branch/line trace only, alternating known gain and novelty; no held-out scores used in selection.
src=inspect.getsource(textwrap.TextWrapper._wrap_chunks)
cases=list(itertools.product(['a bb ccc','abcdef gh','a-b-c d','  a b  ','a  b c','abcdefgh','a b c d e',''],[3,5,8,12],[False,True],[False,True],[None,1,2]))
def run(fn,c,trace=False):
 s,w,b,d,m=c; obj=textwrap.TextWrapper(width=w,break_long_words=b,drop_whitespace=d,max_lines=m,placeholder='~'); chunks=obj._split(s); lines=set()
 def tracer(frame,event,arg):
  if frame.f_code is fn.__code__ and event=='line': lines.add(frame.f_lineno)
  return tracer
 if trace: sys.settrace(tracer)
 try:
  try: result=('ok',tuple(fn(obj,chunks)))
  except Exception as e: result=('error',type(e).__name__)
 finally:
  if trace: sys.settrace(None)
 return result,frozenset(lines)
base=textwrap.TextWrapper._wrap_chunks
refs=[run(base,c,True) for c in cases]
# Source mutations grouped by semantic family; local copies only.
spec=[('fit','cur_len + l <= width','cur_len + l < width'),('fit','len(chunks[-1]) > width','len(chunks[-1]) >= width'),('space',"chunks[-1].strip() == '' and lines","chunks[-1].strip() == '' and not lines"),('space',"cur_line[-1].strip() == ''","cur_line[-1].strip() != ''"),('limit','len(lines) + 1 < self.max_lines','len(lines) + 1 <= self.max_lines'),('limit','cur_len + len(self.placeholder) <= width','cur_len + len(self.placeholder) < width')]
import textwrap as tw
mut=[]
for family,a,b in spec:
 assert src.count(a)==1,(a,src.count(a)); ns={};exec(tw.dedent(src.replace(a,b)),ns); mut.append(ns['_wrap_chunks'])
masks=[{j for j,f in enumerate(mut) if run(f,c)[0]!=refs[i][0]} for i,c in enumerate(cases)]
assert set.union(*masks)==set(range(len(mut)))
features=[r[1] for r in refs]
def select(train,k,seed,mode,feat,matrix):
 order=list(range(len(cases)));random.Random(seed).shuffle(order); chosen=[];seen=set()
 for t in range(k):
  def score(i):
   gain=len((matrix[i]&train)-seen); d=min((len(feat[i]^feat[j]) for j in chosen),default=0)
   return (d,gain) if mode=='trace' and t%2 else (gain,d if mode=='trace' else 0)
  i=next(i for i in order if i not in chosen) if mode=='random' else max((i for i in order if i not in chosen),key=score)
  chosen.append(i);seen|=matrix[i]&train
 return chosen
rows=[]
for family in sorted({s[0] for s in spec}):
 hold={j for j,s in enumerate(spec) if s[0]==family}; train=set(range(len(mut)))-hold; masked=[x&train for x in masks]
 for k,seed in itertools.product((2,4,8),range(20)):
  assert select(train,k,seed,'trace',[frozenset()]*len(cases),masked)==select(train,k,seed,'greedy',features,masked)
  for mode in ('random','greedy','trace'):
   chosen=select(train,k,seed,mode,features,masked);assert chosen==select(train,k,seed,mode,features,masks)
   hits=set.union(*(masks[i] for i in chosen));rows.append(dict(family=family,k=k,seed=seed,mode=mode,hidden=len(hits&hold),known=len(hits&train)))
summary=[dict(k=k,mode=m,hidden=statistics.mean(r['hidden'] for r in rows if r['k']==k and r['mode']==m),known=statistics.mean(r['known'] for r in rows if r['k']==k and r['mode']==m)) for k in (2,4,8) for m in ('random','greedy','trace')]
out=dict(prior_sha256=hashlib.sha256((P/'audit_v12.py').read_bytes()).hexdigest(),target_sha256=hashlib.sha256(src.encode()).hexdigest(),python=sys.version,cases=len(cases),trace_classes=len(set(features)),mutant_hits=[sum(j in x for x in masks) for j in range(len(mut))],summary=summary,rows=rows,scope='stdlib target, self-designed mutations and differential oracle, line sets not branch traces; no runtime comparison',resume='measure instrumentation cost and use independently sourced fault corpus')
(P/'audit_v13_results.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
