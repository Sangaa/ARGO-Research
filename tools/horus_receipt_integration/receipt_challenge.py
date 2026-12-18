import hashlib,hmac,json,secrets,subprocess,sys
key=secrets.token_bytes(32)
plan={'A':'print(1)','B':'print(2)'}
def sign(row): return hmac.new(key,json.dumps(row,sort_keys=True).encode(),hashlib.sha256).hexdigest()
def run(k,nonce):
 s=plan[k]; r=subprocess.run([sys.executable,'-I','-c',s],capture_output=True)
 row=dict(id=k,nonce=nonce,source=hashlib.sha256(s.encode()).hexdigest(),rc=r.returncode,stdout=hashlib.sha256(r.stdout).hexdigest())
 return row,sign(row)
def gate(rows,nonce):
 return sorted(r['id'] for r,t in rows)==sorted(plan) and all(r['nonce']==nonce and r['rc']==0 and r['source']==hashlib.sha256(plan[r['id']].encode()).hexdigest() and hmac.compare_digest(t,sign(r)) for r,t in rows)
a,b=[run(k,'cycle1') for k in plan]
for name,rows,nonce,want in [('clean',[a,b],'cycle1',True),('reorder',[b,a],'cycle1',True),('duplicate',[a,a],'cycle1',False),('tamper',[a,({**b[0],'stdout':'fake'},b[1])],'cycle1',False),('replay',[a,b],'cycle2',False),('same-cycle replay',[a,b],'cycle1',True),('signer compromise',[a,({**b[0],'stdout':'fake'},sign({**b[0],'stdout':'fake'}))],'cycle1',True)]:
 got=gate(rows,nonce); print(name,got); assert got==want
print('PASS 7/7; same-cycle replay and signer compromise remain')
