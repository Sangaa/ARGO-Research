"""R03: valid sibling checkpoints, differing STOP states. Local fixture only."""
import copy, hashlib, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
PIN = '03a92ebd8c4b4fef910e578b057b0ba9f826b174'
INSTALLER = 'f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46'
REV = 'dba3aad42455802e0c7d8c84804557db69d964a4'
def blob(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
def require(ok, msg):
    if not ok: raise RuntimeError(msg)
def emit(**kw): print(json.dumps(kw, sort_keys=True), flush=True)
def call(r, script, *args):
    p = subprocess.run([sys.executable,'-I',str(script),*map(str,args)],cwd=r,capture_output=True,text=True,timeout=30)
    require(bool(p.stdout.strip()),p.stderr); return p.returncode,json.loads(p.stdout)
def put(r, obj):
    p=r/'request.json'; p.write_text(json.dumps(obj)); return p
def ev(ref): return {'origin':'synthetic_fixture','ref':ref}
def main(package):
    with tempfile.TemporaryDirectory() as tmp:
        r=Path(tmp); k=r/'kernel'; s=r/'store'
        with zipfile.ZipFile(package) as z:
            for name,pin in [('install_session_kernel.py',INSTALLER),('portable/session-kernel-r03.json',PIN)]:
                raw=z.read(name); require(blob(raw)==pin,'source mismatch'); (r/Path(name).name).write_bytes(raw)
        rc,o=call(r,r/'install_session_kernel.py',r/'session-kernel-r03.json','--kind','kernel-r03','--source-revision',REV,'--expected-blob',PIN,'--dest',k)
        require(rc==0 and o['files']==12,'install')
        effect=r/'A.txt'
        p=subprocess.run([sys.executable,'-I','-c',"import sys; open(sys.argv[1],'ab').write(b'delivery-A\\n')",str(effect)],cwd=r,capture_output=True,timeout=10)
        raw=effect.read_bytes(); require(p.returncode==0 and raw==b'delivery-A\n','effect')
        digest=hashlib.sha256(raw).hexdigest()
        tasks=[{'id':'A','state':'DONE','condition':'readback:'+digest,'methods':[],'resources':['A-file'],'depends_on':[],'evidence':ev('actual-readback:'+digest)}, {'id':'B','state':'READY','condition':'initial-B','methods':['append'],'resources':['B-file'],'depends_on':[],'evidence':ev('B-ready')}]
        root={'cycle_id':'old','inventory_complete':True,'inventory_evidence':ev('inventory'),'history_complete':True,'history_evidence':ev('history'),'prior_attempts':[],'tasks':tasks,'events':[]}
        def save(ledger,parent=None):
            rc,o=call(r,k/'session_checkpoint_store.py','--store',s,'save',put(r,ledger),*(['--parent',parent] if parent else []));require(rc==0,str(o));return o['checkpoint']
        def load(key):
            rc,o=call(r,k/'session_checkpoint_store.py','--store',s,'load',key);require(rc==0,str(o));return o
        anchor=save(root)
        stopped=copy.deepcopy(root); stopped['events']=[{'seq':0,'kind':'stop','reason':'OWNER_STOP','evidence':ev('simulated-stop-only')}]
        active=copy.deepcopy(root); active['events']=[{'seq':0,'kind':'report','completed_attempts':[]}]
        stop_key=save(stopped,anchor); active_key=save(active,anchor)
        heads=[stop_key,active_key]
        loaded=[load(key) for key in heads]; require(len(set(heads))==2 and all(x['parent']==anchor for x in loaded),'not a fork')
        emit(case='valid_sibling_heads',valid=2,same_parent=True,actual_A_rows=1)
        fresh={'cycle_id':'new','inventory_complete':True,'inventory_evidence':ev('fresh-inventory'),'tasks':copy.deepcopy(tasks)}
        def decide(key,stop=False):
            x=load(key); req={'resume_request':{'checkpoint':x['ledger'],'checkpoint_digest':x['checkpoint_digest'],'fresh':fresh}}
            if stop: req['stop']={'reason':'OWNER_STOP','evidence':ev('simulated-live-stop-only')}
            rc,o=call(r,k/'session_decision.py',put(r,req),'--repo',r);return rc,o['status'],(o.get('next') or {}).get('task')
        a=decide(active_key); b=decide(stop_key)
        require(a==(0,'CONTINUE_ELIGIBLE_WORK','B') and b[0]==1 and b[2] is None,'different decisions not observed: '+str((a,b)))
        emit(case='active_pointer',exit=a[0],status=a[1],next=a[2]);emit(case='stop_pointer',exit=b[0],status=b[1],next=b[2])
        def newest(): return max(heads,key=lambda h:(s/(h+'.json')).stat().st_mtime_ns)
        for newest_key,older_key in [(active_key,stop_key),(stop_key,active_key)]:
            os.utime(s/(older_key+'.json'),ns=(1000000000,1000000000));os.utime(s/(newest_key+'.json'),ns=(2000000000,2000000000))
            require(newest()==newest_key,'mtime fixture'); d=decide(newest());emit(case='timestamp_heuristic',selected='active' if newest_key==active_key else 'stop',next=d[2],status=d[1])
        require(all(load(h)['checkpoint']==h for h in heads),'timestamps changed content identity')
        # A direct, synthetic current STOP is passed to the existing kernel.
        d=decide(active_key,stop=True);require(d==(0,'STOP_RECORDED',None),'live stop overridden: '+str(d));emit(case='current_stop_overrides_active_pointer',exit=d[0],status=d[1],next=d[2])
        # No authoritative selection supplied in the conflicting-head fixture.
        # This abstention is the caller's decision, not a kernel discovery feature.
        emit(case='ambiguous_authority',caller_decision='RECONCILE_POINTER',kernel_dispatch=False)
        require(effect.read_bytes()==raw and not (r/'B.txt').exists(),'unexpected effect');emit(case='PASS',actual_A_rows=1,B_dispatched=False,real_owner_stop=False,independent_chat=False)
if __name__=='__main__': main(sys.argv[1])
