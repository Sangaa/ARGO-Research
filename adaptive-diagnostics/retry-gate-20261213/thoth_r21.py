from itertools import combinations
from collections import Counter
import sqlite3, tempfile, threading
from concurrent.futures import ThreadPoolExecutor

def schedules():
    for positions in combinations(range(6),3):
        yield [int(i not in positions) for i in range(6)]

def simulate(order,atomic):
    used=False; checked=[False]*2; won=[False]*2; pc=[0]*2; effects=0
    for i in order:
        step=pc[i]; pc[i]+=1
        if step==0: checked[i]=not used
        elif step==1:
            won[i]=checked[i] and (not used if atomic else True)
            if won[i]: used=True
        elif won[i]: effects+=1
    return effects

def trial(path,atomic):
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE IF NOT EXISTS token (id INTEGER PRIMARY KEY, used INTEGER)')
        db.execute('DELETE FROM token'); db.execute('INSERT INTO token VALUES (1,0)')
    barrier=threading.Barrier(2)
    def worker():
        with sqlite3.connect(path,timeout=10) as db:
            checked=db.execute('SELECT used FROM token WHERE id=1').fetchone()[0]==0
            barrier.wait(timeout=10)
            if not checked: return 0
            return db.execute('UPDATE token SET used=1 WHERE id=1'+(' AND used=0' if atomic else '')).rowcount
    with ThreadPoolExecutor(2) as pool: return sum(pool.map(lambda _:worker(),range(2)))

def main():
    for atomic in (False,True):
        counts=Counter(simulate(s,atomic) for s in schedules()); print('model',atomic,counts)
        assert counts==({1:20} if atomic else {1:8,2:12})
    with tempfile.TemporaryDirectory() as d:
        for atomic in (False,True):
            counts=Counter(trial(d+'/gate.db',atomic) for _ in range(30)); print('sqlite',atomic,counts)
            assert counts==({1:30} if atomic else {2:30})
if __name__=='__main__': main()
