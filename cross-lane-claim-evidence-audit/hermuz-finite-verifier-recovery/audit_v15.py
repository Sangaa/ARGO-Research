import inspect,textwrap,hashlib,json,time,sys,random,itertools,statistics,multiprocessing as mp
from pathlib import Path
import audit_v14 as v
P=Path(__file__).parent
# Fixed V13 selector, with deterministic execution-step budget rather than wall clock for matrix.
class StepLimit(Exception): pass
def evaluate(fn,c,limit=10000):
 s,w,b,d,m=c; obj=textwrap.TextWrapper(width=w,break_long_words=b,drop_whitespace=d,max_lines=m,placeholder='~'); lines=set(); steps=0
 def trace(f,e,a):
  nonlocal steps
  if f.f_code is fn.__code__ and e=='line':
   steps+=1;lines.add(f.f_lineno)
   if steps>limit:raise StepLimit()
  return trace
 sys.settrace(trace)
 try:
  try:r=('ok',fn(obj,obj._split(s)))
  except StepLimit:r=('step_limit',None)
  except Exception as e:r=('error',type(e).__name__)
 finally:sys.settrace(None)
 return r,frozenset(lines),steps
def compilefn(src):
 ns={};exec(textwrap.dedent(src),ns);return ns['_wrap_chunks']
def select(train,k,seed,mode,feat,matrix):
 order=list(range(len(v.cases)));random.Random(seed).shuffle(order);chosen=[];seen=set()
 for t in range(k):
  def score(i):
   gain=len((matrix[i]&train)-seen);d=min((len(feat[i]^feat[j]) for j in chosen),default=0)
   return (d,gain) if mode=='trace' and t%2 else (gain,d if mode=='trace' else 0)
  i=next(i for i in order if i not in chosen) if mode=='random' else max((i for i in order if i not in chosen),key=score)
  chosen.append(i);seen|=matrix[i]&train
 return chosen
if __name__=='__main__':
 start=time.perf_counter();src=v.src;old=json.loads((P/'audit_v14_results.json').read_text());assert hashlib.sha256(src.encode()).hexdigest()==old['target_sha256']
 base=compilefn(src);refs=[evaluate(base,c) for c in v.cases];assert all(r[0][0]=='ok' for r in refs)
 assert all(r[0]==('ok',textwrap.TextWrapper(width=c[1],break_long_words=c[2],drop_whitespace=c[3],max_lines=c[4],placeholder='~')._wrap_chunks(textwrap.TextWrapper()._split(c[0]))) for r,c in zip(refs,v.cases))
 assert evaluate(compilefn('def _wrap_chunks(self,chunks):\n while True: pass'),v.cases[0])[0][0]=='step_limit'
 assert evaluate(compilefn('def _wrap_chunks(self,chunks):\n raise ValueError()'),v.cases[0])[0]==('error','ValueError')
 mutants=[compilefn(src.replace(a,b)) for _,a,b in v.spec];results=[[evaluate(f,c)[0] for f in mutants] for c in v.cases];masks=[{j for j,r in enumerate(row) if r!=refs[i][0]} for i,row in enumerate(results)];feat=[r[1] for r in refs];rows=[]
 for family in sorted({s[0] for s in v.spec}):
  hold={j for j,s in enumerate(v.spec) if s[0]==family};train=set(range(6))-hold;masked=[x&train for x in masks]
  for k,seed in itertools.product((2,4,8),range(20)):
   assert select(train,k,seed,'trace',[frozenset()]*len(feat),masked)==select(train,k,seed,'greedy',feat,masked)
   for mode in ('random','greedy','trace'):
    chosen=select(train,k,seed,mode,feat,masked);assert chosen==select(train,k,seed,mode,feat,masks);hits=set.union(*(masks[i] for i in chosen));rows.append(dict(family=family,k=k,seed=seed,mode=mode,hidden=len(hits&hold),known=len(hits&train)))
 summary=[dict(k=k,mode=m,hidden=statistics.mean(r['hidden'] for r in rows if r['k']==k and r['mode']==m),known=statistics.mean(r['known'] for r in rows if r['k']==k and r['mode']==m)) for k in (2,4,8) for m in ('random','greedy','trace')]
 out=dict(prior_sha256=hashlib.sha256((P/'audit_v14.py').read_bytes()).hexdigest(),target_sha256=old['target_sha256'],cases=len(v.cases),trace_classes=len(set(feat)),mutant_hits=[sum(j in x for x in masks) for j in range(6)],step_limits=[sum(row[j][0]=='step_limit' for row in results) for j in range(6)],summary=summary,rows=rows,elapsed=time.perf_counter()-start,scope='step cap only covers target frame; not general sandbox; self-designed faults; differential oracle; no cost comparison')
 (P/'audit_v15_results.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='rows'}))
