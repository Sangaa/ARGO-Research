import inspect,textwrap,itertools,multiprocessing as mp,hashlib,json,time
from pathlib import Path
P=Path(__file__).parent
src=inspect.getsource(textwrap.TextWrapper._wrap_chunks)
cases=list(itertools.product(['a bb ccc','abcdef gh','a-b-c d','  a b  ','a  b c','abcdefgh','a b c d e',''],[3,5,8,12],[False,True],[False,True],[None,1,2]))
spec=[('fit','cur_len + l <= width','cur_len + l < width'),('fit','len(chunks[-1]) > width','len(chunks[-1]) >= width'),('space',"chunks[-1].strip() == '' and lines","chunks[-1].strip() == '' and not lines"),('space',"cur_line[-1].strip() == ''","cur_line[-1].strip() != ''"),('limit','len(lines) + 1 < self.max_lines','len(lines) + 1 <= self.max_lines'),('limit','cur_len + len(self.placeholder) <= width','cur_len + len(self.placeholder) < width')]
def worker(conn,source,c):
 try:
  ns={};exec(textwrap.dedent(source),ns);s,w,b,d,m=c;obj=textwrap.TextWrapper(width=w,break_long_words=b,drop_whitespace=d,max_lines=m,placeholder='~');conn.send(('ok',ns['_wrap_chunks'](obj,obj._split(s))))
 except Exception as e:conn.send(('error',type(e).__name__))
 finally:conn.close()
def isolated(source,c,deadline=.15):
 a,b=mp.Pipe(False);p=mp.Process(target=worker,args=(b,source,c));p.start();b.close()
 try:
  if a.poll(deadline):
   try:return a.recv()
   except EOFError:return ('worker_exit',None)
  return ('timeout',None)
 finally:
  if p.is_alive():p.terminate()
  p.join();a.close()
if __name__=='__main__':
 assert isolated(src,cases[0])[0]=='ok'
 assert isolated('def _wrap_chunks(self,chunks):\n while True: pass',cases[0])[0]=='timeout'
 assert isolated('def _wrap_chunks(self,chunks):\n raise ValueError()',cases[0])==('error','ValueError')
 # Exact-width chunk with strict fit and unchanged long-word guard cannot make progress.
 c=('abc',3,False,True,None);assert isolated(src,c)==('ok',['abc']);bad=src.replace(spec[0][1],spec[0][2]);assert isolated(bad,c,.5)[0]=='timeout'
 rows=[]
 for j,(family,a,b) in enumerate(spec):
  assert src.count(a)==1
  # Bounded diagnostic sample, not a full selection benchmark.
  for i in range(0,len(cases),24):
   ref=isolated(src,cases[i]);got=isolated(src.replace(a,b),cases[i]);rows.append(dict(mutant=j,case=i,reference=ref,result=got))
 out=dict(prior_sha256=hashlib.sha256((P/'audit_v13.py').read_bytes()).hexdigest(),target_sha256=hashlib.sha256(src.encode()).hexdigest(),controls='baseline, deliberate hang, exception, exact-width mutant passed',rows=rows,scope='diagnostic sample only; timeout is not proof of nontermination')
 (P/'audit_v14_results.json').write_text(json.dumps(out,indent=2));print(len(rows),{s:sum(r['result'][0]==s for r in rows) for s in ['ok','error','timeout','worker_exit']})
