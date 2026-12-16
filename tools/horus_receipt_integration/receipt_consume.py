import sqlite3,tempfile,pathlib,concurrent.futures,hashlib

def consume(path,cycle,ids,fail=False):
    with sqlite3.connect(path,timeout=10) as db:
        db.execute('BEGIN IMMEDIATE')
        try:
            db.executemany('INSERT INTO consumed VALUES (?,?)',[(cycle,i) for i in ids])
            if fail: raise RuntimeError('injected failure')
        except (sqlite3.IntegrityError,RuntimeError):
            db.rollback(); return False
        return True

def rows(path):
    with sqlite3.connect(path) as db: return db.execute('SELECT cycle,id FROM consumed ORDER BY cycle,id').fetchall()
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d)/'state.db'
    with sqlite3.connect(p) as db: db.execute('CREATE TABLE consumed(cycle TEXT NOT NULL,id TEXT NOT NULL,PRIMARY KEY(cycle,id))')
    checks=[]
    checks.append(('first',consume(p,'c1',['A','B'])))
    checks.append(('reopen replay',not consume(p,'c1',['A','B'])))
    checks.append(('partial conflict atomic',not consume(p,'c1',['C','A']) and ('c1','C') not in rows(p)))
    checks.append(('rollback',not consume(p,'c2',['A','B'],True) and not any(c=='c2' for c,i in rows(p))))
    checks.append(('retry after rollback',consume(p,'c2',['A','B'])))
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        got=list(ex.map(lambda _:consume(p,'c3',['A','B']),range(2)))
    checks.append(('concurrent single winner',sorted(got)==[False,True]))
    checks.append(('durable readback',len(rows(p))==6))
    for n,v in checks: print(n,v); assert v
    print('PASS 7/7')
