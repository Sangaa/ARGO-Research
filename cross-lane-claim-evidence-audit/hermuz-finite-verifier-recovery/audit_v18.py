import audit_v17 as v
import hashlib,json,itertools
from pathlib import Path
P=Path(__file__).parent
# Separate contract oracle, no calls to ipaddress or copied branches.
def contract(s):
 return ('ok',int(s)) if s in VALID else ('error','ValueError')
VALID={str(i) for i in range(256)}
def observe(f,s,detail=False):
 try:return ('ok',f(None,s))
 except Exception as e:return ('error',type(e).__name__,str(e)) if detail else ('error',type(e).__name__)
f=v.compilefn(v.src); fs=[v.compilefn(v.src.replace(a,b)) for _,a,b in v.spec]
assert all(observe(f,s)==contract(s) for s in v.cases)
coarse=[sum(observe(m,s)!=observe(f,s) for s in v.cases) for m in fs]
fine=[sum(observe(m,s,True)!=observe(f,s,True) for s in v.cases) for m in fs]
assert coarse==json.loads((P/'audit_v17_results.json').read_text())['hits']
assert all(a<=b for a,b in zip(coarse,fine));assert coarse[0]==0 and fine[0]==1
# Dependency propagation: edges from input to consumer; independent oracle unaffected.
edges={'observer':{'matrix','reference_check'},'matrix':{'plans','hits'},'plans':{'summary'},'hits':{'interpretation'},'summary':{'interpretation'},'contract':{'independent_check'}}
def impact(root,edges):
 seen={root};todo=[root]
 while todo:
  for x in edges.get(todo.pop(),()):
   if x not in seen:seen.add(x);todo.append(x)
 return seen
# independent brute-force reachability oracle on every directed 4-node graph, including cycles.
nodes=range(4);pairs=list(itertools.permutations(nodes,2));count=0
for bits in range(1<<len(pairs)):
 e={i:set() for i in nodes}
 for j,(a,b) in enumerate(pairs):
  if bits>>j&1:e[a].add(b)
 for root in nodes:
  reach={root}
  for _ in nodes:reach|={b for a in reach for b in e[a]}
  assert impact(root,e)==reach;count+=1
assert impact('observer',edges)-{'observer'}=={'matrix','reference_check','plans','hits','summary','interpretation'}
assert 'summary' not in impact('observer',{**edges,'plans':set()}) # missing-edge negative control
out={'source_sha256':hashlib.sha256(v.src.encode()).hexdigest(),'v17_sha256':hashlib.sha256((P/'audit_v17.py').read_bytes()).hexdigest(),'coarse':coarse,'fine':fine,'contract_cases':len(v.cases),'graph_checks':count,'impact':sorted(impact('observer',edges)),'limits':'manual dependency graph; missing edges can hide impact; message change not necessarily contract violation'}
(P/'audit_v18_results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
