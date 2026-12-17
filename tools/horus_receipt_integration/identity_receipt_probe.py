import hashlib,json,subprocess,sys
from collections import Counter
required={'A':'print(1)','B':'print(2)'}
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def run(k,src):
 r=subprocess.run([sys.executable,'-I','-c',src],capture_output=True)
 return (k,digest(src),r.returncode,hashlib.sha256(r.stdout).hexdigest())
def gate(rows):
 return Counter(x[0] for x in rows)==Counter(required.keys()) and all(k in required and h==digest(required[k]) and rc==0 for k,h,rc,out in rows)
a,b=[run(k,v) for k,v in required.items()]
for name,rows,want in [('clean',[a,b],True),('reordered',[b,a],True),('duplicate',[a,a],False),('wrong source',[a,run('B','print(3)')],False),('failed',[a,run('B','raise SystemExit(7)')],False),('forged receipt',[a,('B',digest(required['B']),0,'fake')],True)]:
 got=gate(rows); print(name,got); assert got==want
print('PASS 6/6; forged receipt remains accepted')
