"""R24 bounded rerun: preserve original worker, isolate cases and deadlines."""
import concurrent.futures, itertools, json, pathlib, sqlite3, subprocess, sys, tempfile
SOURCE = pathlib.Path(__file__).with_name('thoth_r24.py')

def case(spec):
    strict,a,b,crash=spec
    with tempfile.TemporaryDirectory() as d:
        p=str(pathlib.Path(d)/'db')
        c=sqlite3.connect(p)
        c.execute('CREATE TABLE effects(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)')
        c.close()
        def launch(x,phase):
            r=subprocess.run([sys.executable,'-I',str(SOURCE),'worker',p,x,phase,str(int(strict))],capture_output=True,text=True,timeout=12)
            return r.returncode,r.stdout.strip()
        first=launch(a,crash)
        retry=launch(a,'none')
        other=launch(b,'none')
        c=sqlite3.connect(p); rows=c.execute('SELECT * FROM effects').fetchall(); c.close()
        assert first[0]=={'before':71,'after':72,'none':0}[crash],first
        assert retry==(0,'CREATED' if crash=='before' else 'REPLAY'),retry
        assert other==(0,'CONFLICT' if strict and a!=b else 'REPLAY'),other
        assert rows==[(1,a)],rows
        return dict(strict=strict,a=a,b=b,crash=crash,first=first,retry=retry,other=other,rows=rows)

if __name__=='__main__':
    specs=list(itertools.product((False,True),'AB','AB',('before','after','none')))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        records=list(pool.map(case,specs))
    totals={}
    for strict in (False,True):
        r=[x for x in records if x['strict']==strict]
        totals[str(strict)]={'cases':len(r),'false_replay':sum(x['a']!=x['b'] and x['other'][1]=='REPLAY' for x in r),'conflicts':sum(x['other'][1]=='CONFLICT' for x in r)}
    assert totals=={'False':{'cases':12,'false_replay':6,'conflicts':0},'True':{'cases':12,'false_replay':0,'conflicts':6}},totals
    print(json.dumps({'totals':totals,'records':records},indent=2))
