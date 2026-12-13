import sqlite3, tempfile, pathlib, threading, concurrent.futures, itertools

def run(mode, faults):
 with tempfile.TemporaryDirectory() as d:
  p=pathlib.Path(d); local=p/'local'; remote=p/'remote'
  with sqlite3.connect(local) as c: c.execute('create table job(done integer)'); c.execute('insert into job values(0)')
  with sqlite3.connect(remote) as c: c.execute('create table effect(id text'+(' primary key' if mode=='atomic' else '')+')')
  def wave(fault):
   barrier=threading.Barrier(2)
   def worker():
    with sqlite3.connect(local) as a, sqlite3.connect(remote) as b:
     done=a.execute('select done from job').fetchone()[0]
     seen=b.execute('select 1 from effect where id=?',('job1',)).fetchone()
     barrier.wait(timeout=10)
     if done or fault==0:return
     if mode=='atomic': b.execute('insert into effect values(?) on conflict(id) do nothing',('job1',)); b.commit()
     elif not seen: b.execute('insert into effect values(?)',('job1',)); b.commit()
     if fault==1:return
     a.execute('update job set done=1'); a.commit()
   with concurrent.futures.ThreadPoolExecutor(2) as pool: list(pool.map(lambda _:worker(),range(2)))
  for f in faults: wave(f)
  wave(None)
  with sqlite3.connect(remote) as b, sqlite3.connect(local) as a: return b.execute('select count(*) from effect').fetchone()[0],a.execute('select done from job').fetchone()[0]
if __name__=='__main__':
 for mode in ('read','atomic'):
  results=[run(mode,f) for f in itertools.product((0,1,None),repeat=3)]
  print(mode, {r:results.count(r) for r in set(results)})
  assert all(r==((1 if mode=='atomic' else 2),1) for r in results)
