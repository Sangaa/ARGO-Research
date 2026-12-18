import hashlib,hmac,json,secrets,subprocess,sys,sqlite3,tempfile,pathlib
key=secrets.token_bytes(32)
plan={'A':'print(1)','B':'print(2)'}
def digest(b): return hashlib.sha256(b).hexdigest()
def sign(r): return hmac.new(key,json.dumps(r,sort_keys=True).encode(),hashlib.sha256).hexdigest()
def run(i,c):
 s=plan[i]; p=subprocess.run([sys.executable,'-I','-c',s],capture_output=True)
 r=dict(id=i,cycle=c,source=digest(s.encode()),rc=p.returncode,stdout=digest(p.stdout)); return r,sign(r)
def accept(db,rows,c):
 if sorted(r['id'] for r,t in rows)!=sorted(plan): return False
 if not all(r['cycle']==c and r['rc']==0 and r['source']==digest(plan[r['id']].encode()) and hmac.compare_digest(t,sign(r)) for r,t in rows): return False
 with sqlite3.connect(db) as con:
  try:
   con.execute('BEGIN IMMEDIATE'); con.executemany('INSERT INTO used VALUES (?,?)',[(c,r['id']) for r,t in rows])
  except sqlite3.IntegrityError: con.rollback(); return False
 return True
with tempfile.TemporaryDirectory() as d:
 db=pathlib.Path(d)/'state.db'
 with sqlite3.connect(db) as con: con.execute('CREATE TABLE used(c TEXT,i TEXT,PRIMARY KEY(c,i))')
 a,b=[run(i,'1') for i in plan]; x,y=[run(i,'2') for i in plan]; fake={**y[0],'stdout':'fake'}
 cases=[('tamper',[(fake,y[1]),x],'2',False),('duplicate',[a,a],'1',False),('valid',[a,b],'1',True),('replay',[b,a],'1',False),('cross-cycle',[a,b],'2',False),('trusted signer forgery',[x,(fake,sign(fake))],'2',True)]
 for n,rs,c,w in cases:
  got=accept(db,rs,c); print(n,got); assert got==w
 with sqlite3.connect(db) as con: assert con.execute('SELECT count(*) FROM used').fetchone()[0]==4
 print('PASS 7/7 including durable readback; signer compromise remains')
