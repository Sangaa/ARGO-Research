import sqlite3,itertools,tempfile,pathlib
# Crash at each boundary; restart once with no further faults.
def run(mode, crash):
 with tempfile.TemporaryDirectory() as d:
  p=pathlib.Path(d); a=sqlite3.connect(p/'local'); b=sqlite3.connect(p/'remote')
  a.executescript('create table job (state text); insert into job values ("new");'); b.execute('create table effect (id text)'); b.commit()
  def attempt(fault):
   state=a.execute('select state from job').fetchone()[0]
   if state=='done': return
   if state=='new':
    a.execute('update job set state=?',('done' if mode=='consume' else 'pending',)); a.commit()
   if fault==0:return
   if mode!='dedup' or not b.execute('select 1 from effect where id="job1"').fetchone():
    b.execute('insert into effect values ("job1")'); b.commit()
   if fault==1:return
   a.execute('update job set state="done"'); a.commit()
  attempt(crash); a.close(); b.close()
  a=sqlite3.connect(p/'local'); b=sqlite3.connect(p/'remote'); attempt(None)
  n=b.execute('select count(*) from effect').fetchone()[0]; a.close(); b.close(); return n
if __name__=='__main__':
 expected={'consume':[0,1,1],'outbox':[1,2,1],'dedup':[1,1,1]}
 for m in expected:
  r=[run(m,c) for c in (0,1,None)]; print(m,r); assert r==expected[m]
