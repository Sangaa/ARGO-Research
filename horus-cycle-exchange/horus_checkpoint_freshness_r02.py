"""R03 checkpoint freshness versus current observation; no network or dispatch."""
import copy, hashlib, json, subprocess, sys, tempfile, zipfile
from pathlib import Path
PIN = '03a92ebd8c4b4fef910e578b057b0ba9f826b174'
INSTALLER = 'f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46'
REV = 'dba3aad42455802e0c7d8c84804557db69d964a4'
def blob(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
def require(ok, msg):
    if not ok: raise RuntimeError(msg)
def emit(**kw): print(json.dumps(kw, sort_keys=True), flush=True)
def main(package):
    with tempfile.TemporaryDirectory() as tmp:
        r=Path(tmp); k=r/'kernel'; s=r/'store'
        with zipfile.ZipFile(package) as z:
            for name,pin in [('install_session_kernel.py',INSTALLER),('portable/session-kernel-r03.json',PIN)]:
                raw=z.read(name); require(blob(raw)==pin,'source mismatch'); (r/Path(name).name).write_bytes(raw)
        def call(script,*args):
            p=subprocess.run([sys.executable,'-I',str(script),*map(str,args)],cwd=r,capture_output=True,text=True,timeout=30)
            require(bool(p.stdout.strip()),p.stderr); return p.returncode,json.loads(p.stdout)
        def put(obj):
            p=r/'request.json'; p.write_text(json.dumps(obj)); return p
        def ev(ref): return {'origin':'local_fixture','ref':ref}
        rc,o=call(r/'install_session_kernel.py',r/'session-kernel-r03.json','--kind','kernel-r03','--source-revision',REV,'--expected-blob',PIN,'--dest',k)
        require(rc==0 and o['files']==12,'install')
        emit(case='install',files=12,pins=2)
        tasks=[{'id':x,'state':'READY','condition':'initial-'+x,'methods':['append'],'resources':[x+'-file'],'depends_on':[],'evidence':ev('initial-'+x)} for x in ['A','B']]
        root={'cycle_id':'old','inventory_complete':True,'inventory_evidence':ev('initial-inventory'),'history_complete':True,'history_evidence':ev('empty-history'),'prior_attempts':[],'tasks':tasks,'events':[]}
        def save(ledger,parent=None):
            rc,o=call(k/'session_checkpoint_store.py','--store',s,'save',put(ledger),*(['--parent',parent] if parent else []));require(rc==0,str(o));return o['checkpoint']
        def load(key):
            rc,o=call(k/'session_checkpoint_store.py','--store',s,'load',key);require(rc==0,str(o));return o
        old=save(root); attempted=copy.deepcopy(root);attempted['events']=[{'seq':0,'kind':'attempt','id':'a1','task':'A','condition':'initial-A','method':'append'}]; pending=save(attempted,old)
        # Real local child effect, followed by independent byte readback.
        effect=r/'A.txt'; p=subprocess.run([sys.executable,'-I','-c',"import sys; open(sys.argv[1],'ab').write(b'delivery-A\\n')",str(effect)],cwd=r,capture_output=True,timeout=10)
        raw=effect.read_bytes();require(p.returncode==0 and raw==b'delivery-A\n','actual effect')
        h=hashlib.sha256(raw).hexdigest();done=copy.deepcopy(attempted);done['events'].append({'seq':1,'kind':'outcome','attempt':'a1','result':'DONE','evidence':ev('readback:'+h)}); latest=save(done,pending)
        emit(case='effect',exit=p.returncode,rows=1,distinct_checkpoints=len({old,pending,latest}),effect_sha256=h)
        fresh={'cycle_id':'new','inventory_complete':True,'inventory_evidence':ev('current-inventory'),'tasks':copy.deepcopy(tasks)}
        fresh['tasks'][0].update(state='DONE',methods=[],condition='effect:'+h,evidence=ev('readback:'+h))
        stale=copy.deepcopy(fresh);stale['tasks'][0]=copy.deepcopy(tasks[0]);stale['inventory_evidence']=ev('deliberately-stale-control')
        def decide(req): return call(k/'session_decision.py',put(req),'--repo',r)
        def check(name,key,snapshot,expected_next,expected_rc):
            if key is None:
                req={'ledger':dict(snapshot,events=[],prior_attempts=[],history_complete=True,history_evidence=ev('baseline-no-history'))}
            else:
                x=load(key);req={'resume_request':{'checkpoint':x['ledger'],'checkpoint_digest':x['checkpoint_digest'],'fresh':snapshot}}
            rc,o=decide(req);n=(o.get('next') or {}).get('task');require((rc,n)==(expected_rc,expected_next),name+': '+str(o))
            emit(case=name,exit=rc,next=n,status=o['status'],checkpoint=key is not None)
        check('no_checkpoint_current',None,fresh,'B',0)
        check('old_checkpoint_current',old,fresh,'B',0)
        check('latest_checkpoint_current',latest,fresh,'B',0)
        check('old_checkpoint_stale',old,stale,'A',0)
        check('latest_checkpoint_stale',latest,stale,None,1)
        check('pending_checkpoint_current',pending,fresh,None,1)
        # Deliberately lose parent, keep the old root and newest bytes intact.
        (s/(pending+'.json')).unlink()
        rc,o=call(k/'session_checkpoint_store.py','--store',s,'load',latest);require(rc==2,'missing parent accepted')
        emit(case='latest_missing_parent',exit=rc,status=o['status'])
        require(load(old)['checkpoint']==old,'old checkpoint no longer valid');emit(case='old_still_valid',exit=0,status='LOCAL_CHECKPOINT_READ',latest_selected=False)
        require(effect.read_bytes()==raw,'unexpected replay');emit(case='PASS',actual_effect_rows=1,automatic_dispatch=False,independent_session=False)
if __name__=='__main__': main(sys.argv[1])
