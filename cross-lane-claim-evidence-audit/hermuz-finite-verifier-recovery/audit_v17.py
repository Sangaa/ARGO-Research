import inspect,ipaddress,textwrap,sys,hashlib,json,itertools,random,statistics
from pathlib import Path
from audit_v16 import adaptive
P=Path(__file__).parent
src=textwrap.dedent(inspect.getsource(ipaddress._BaseV4._parse_octet)).replace('@classmethod\n','',1)
# Fixed design before evaluation; six mutations in three families.
spec=[('syntax','not octet_str','False'),('syntax','octet_str.isascii() and octet_str.isdigit()','octet_str.isdigit()'),('length','len(octet_str) > 3','len(octet_str) > 2'),('length',"octet_str != '0' and octet_str[0] == '0'","False"),('range','octet_int > 255','octet_int >= 255'),('range','octet_int > 255','octet_int > 256')]
cases=list(dict.fromkeys([str(i) for i in range(270)]+['','-1','+1',' 1','1 ','a','١','１２','²','00','01','001','0000','1234','9999']))
def compilefn(s):
 n={};exec(s,n);return n['_parse_octet']
def ev(f,s):
 lines=set()
 def trace(fr,e,a):
  if fr.f_code is f.__code__ and e=='line':lines.add(fr.f_lineno)
  return trace
 sys.settrace(trace)
 try:
  try:r=('ok',f(None,s))
  except Exception as e:r=('error',type(e).__name__)
 finally:sys.settrace(None)
 return r,frozenset(lines)
def baseline(train,k,seed,feat,matrix,mode):
 order=list(range(len(feat)));random.Random(seed).shuffle(order);chosen=[];seen=set()
 for t in range(k):
  def score(i):
   g=len((matrix[i]&train)-seen);d=min((len(feat[i]^feat[j]) for j in chosen),default=0)
   return (d,g) if mode=='trace' and t%2 else (g,d if mode=='trace' else 0)
  i=next(i for i in order if i not in chosen) if mode=='random' else max((i for i in order if i not in chosen),key=score)
  chosen.append(i);seen|=matrix[i]&train
 return chosen
if __name__=='__main__':
 f=compilefn(src);refs=[ev(f,s) for s in cases];feat=[r[1] for r in refs]
 def oracle(s):
  try:return ('ok',ipaddress._BaseV4._parse_octet(s))
  except Exception as e:return ('error',type(e).__name__)
 assert all(r[0]==oracle(s) for r,s in zip(refs,cases))
 fs=[]
 for _,a,b in spec:
  assert src.count(a)==1;fs.append(compilefn(src.replace(a,b)))
 masks=[{j for j,m in enumerate(fs) if ev(m,s)[0]!=refs[i][0]} for i,s in enumerate(cases)]
 hits=[sum(j in x for x in masks) for j in range(6)]
 rows=[]
 for family in sorted({s[0] for s in spec}):
  hold={j for j,s in enumerate(spec) if s[0]==family};train=set(range(6))-hold;masked=[x&train for x in masks]
  for k,seed in itertools.product((2,4,8),range(20)):
   a=adaptive(train,k,seed,feat,masked);assert a==adaptive(train,k,seed,feat,masks);assert adaptive(train,k,seed,[frozenset()]*len(feat),masked)==baseline(train,k,seed,feat,masked,'greedy')
   for mode in ('random','greedy','trace','adaptive'):
    chosen=a if mode=='adaptive' else baseline(train,k,seed,feat,masked,mode);h=set.union(*(masks[i] for i in chosen));rows.append(dict(family=family,k=k,seed=seed,mode=mode,hidden=len(h&hold),known=len(h&train)))
 summary=[dict(k=k,mode=m,hidden=statistics.mean(r['hidden'] for r in rows if r['k']==k and r['mode']==m),known=statistics.mean(r['known'] for r in rows if r['k']==k and r['mode']==m)) for k in (2,4,8) for m in ('random','greedy','trace','adaptive')]
 out=dict(prior_sha256=hashlib.sha256((P/'audit_v16.py').read_bytes()).hexdigest(),target_sha256=hashlib.sha256(src.encode()).hexdigest(),cases=len(cases),hits=hits,trace_classes=len(set(feat)),summary=summary,rows=rows)
 (P/'audit_v17_results.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k!='rows'})
