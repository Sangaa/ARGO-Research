import sqlite3, tempfile, subprocess, sys, pathlib, itertools, json, os

def worker(path, payload, crash, strict):
    c=sqlite3.connect(path, timeout=10)
    c.execute('BEGIN IMMEDIATE')
    old=c.execute('SELECT payload FROM effects WHERE id=1').fetchone()
    if old is None:
        c.execute('INSERT INTO effects VALUES (1,?)',(payload,)); result='CREATED'
    else: result='CONFLICT' if strict and old[0]!=payload else 'REPLAY'
    if crash=='before': os._exit(71)
    c.commit()
    if crash=='after': os._exit(72)
    print(result)

def run():
    totals={}
    for strict in (False,True):
        counts={'cases':0,'false_replay':0,'conflicts':0,'wrong_effect':0}
        for a,b,crash in itertools.product('AB','AB',('before','after','none')):
            with tempfile.TemporaryDirectory() as d:
                p=str(pathlib.Path(d)/'db')
                c=sqlite3.connect(p); c.execute('CREATE TABLE effects(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)'); c.close()
                def launch(x,phase): return subprocess.run([sys.executable,__file__,'worker',p,x,phase,str(int(strict))],capture_output=True,text=True)
                first=launch(a,crash); assert first.returncode=={'before':71,'after':72,'none':0}[crash]
                retry=launch(a,'none'); assert retry.returncode==0
                other=launch(b,'none'); assert other.returncode==0
                with sqlite3.connect(p) as c: rows=c.execute('SELECT * FROM effects').fetchall()
                counts['cases']+=1; counts['wrong_effect']+=rows!=[(1,a)]
                counts['false_replay']+=a!=b and other.stdout.strip()=='REPLAY'
                counts['conflicts']+=other.stdout.strip()=='CONFLICT'
                assert retry.stdout.strip()==('CREATED' if crash=='before' else 'REPLAY')
                assert other.stdout.strip()==('CONFLICT' if strict and a!=b else 'REPLAY')
        totals[strict]=counts
    assert totals[False]['false_replay']==6 and totals[True]['false_replay']==0 and totals[True]['conflicts']==6
    assert not any(x['wrong_effect'] for x in totals.values())
    print(json.dumps(totals,indent=2))
if __name__=='__main__':
    if len(sys.argv)>1: worker(sys.argv[2],sys.argv[3],sys.argv[4],bool(int(sys.argv[5])))
    else: run()
