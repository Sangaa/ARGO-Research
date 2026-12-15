"""R06: task-relevant retry conditions, not general semantic understanding."""
import hashlib, json, subprocess, sys, tempfile, zipfile
from pathlib import Path

PINS = {'install_session_kernel.py':'f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46', 'portable/session-kernel-r03.json':'03a92ebd8c4b4fef910e578b057b0ba9f826b174'}
REV = 'dba3aad42455802e0c7d8c84804557db69d964a4'
PAYLOAD = b'fixture-delivery-v1\n'
WORKER = """from pathlib import Path
import sys
s,d=map(Path,sys.argv[1:])
if not s.is_file(): sys.exit(7)
b=s.read_bytes()
if b != b'fixture-delivery-v1\\n': sys.exit(9)
with d.open('xb') as f: f.write(b)
"""
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def emit(**kw): print(json.dumps(kw,sort_keys=True),flush=True)
def blob(b): return hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
def ev(ref): return {'origin':'local_fixture_observation','ref':ref}
def main(package):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); kernel=root/'kernel'
        with zipfile.ZipFile(package) as z:
            for name,pin in PINS.items():
                raw=z.read(name); require(blob(raw)==pin,'wrong source'); p=root/Path(name).name; p.write_bytes(raw)
        p=subprocess.run([sys.executable,'-I',str(root/'install_session_kernel.py'),str(root/'session-kernel-r03.json'),'--kind','kernel-r03','--source-revision',REV,'--expected-blob',PINS['portable/session-kernel-r03.json'],'--dest',str(kernel)],capture_output=True,text=True,timeout=15)
        require(p.returncode==0 and json.loads(p.stdout)['files']==12,'installation failed')
        emit(stage='install',files=12,pins=2)
        totals={}
        for policy in ('snapshot_hash','constant','task_predicate'):
            r=root/policy; r.mkdir(); s=r/'source'; d=r/'delivery'; noise=r/'unrelated'; noise.write_bytes(b'zero')
            history=[]; exits=[]; decisions=[]
            for idx,stage in enumerate(('missing','irrelevant_edit','wrong_payload','correct_payload')):
                if stage=='irrelevant_edit': noise.write_bytes(b'one')
                if stage=='wrong_payload': s.write_bytes(b'wrong\n')
                if stage=='correct_payload': s.write_bytes(PAYLOAD)
                raw=s.read_bytes() if s.is_file() else None
                valid=raw==PAYLOAD
                observation={'source':None if raw is None else hashlib.sha256(raw).hexdigest(),'noise':hashlib.sha256(noise.read_bytes()).hexdigest(),'source_matches_expected':valid}
                observed=hashlib.sha256(json.dumps(observation,sort_keys=True).encode()).hexdigest()
                condition={'snapshot_hash':observed,'constant':'unchanged','task_predicate':'source-matches' if valid else 'source-not-matching'}[policy]
                task={'id':'A','state':'READY','condition':condition,'methods':['copy'],'evidence':ev('observation-'+observed)}
                ledger={'cycle_id':policy+'-'+str(idx),'inventory_complete':True,'inventory_evidence':ev('inventory-'+observed),'history_complete':True,'history_evidence':ev('history-'+str(idx)),'prior_attempts':history,'tasks':[task],'events':[]}
                f=root/'ledger.json'; f.write_text(json.dumps(ledger))
                p=subprocess.run([sys.executable,'-I',str(kernel/'session_cycle_guard.py'),str(f)],capture_output=True,text=True,timeout=10)
                require(p.returncode==0,'guard failed'); out=json.loads(p.stdout); selected=bool(out['next_actions']); decisions.append(selected)
                rc=None
                if selected:
                    p=subprocess.run([sys.executable,'-I','-c',WORKER,str(s),str(d)],capture_output=True,timeout=10); rc=p.returncode; exits.append(rc)
                    require(rc==(0 if valid else 7 if raw is None else 9),'unexpected worker result')
                    history.append({'id':policy+'-'+str(idx),'task':'A','condition':condition,'method':'copy','evidence':ev('worker-exit-'+str(idx)+'-'+str(rc))})
                    require(d.is_file()==(rc==0),'effect/exit mismatch')
                emit(policy=policy,stage=stage,source_valid=valid,selected=selected,worker_exit=rc,status=out['status'],effect=d.is_file())
            expected={'snapshot_hash':([True,True,True,True],[7,7,9,0]),'constant':([True,False,False,False],[7]),'task_predicate':([True,False,False,True],[7,0])}[policy]
            require((decisions,exits)==expected,'policy failed: '+policy)
            require((d.read_bytes()==PAYLOAD if d.exists() else False)==(policy!='constant'),'effect verification')
            totals[policy]={'attempts':len(exits),'failures':sum(x!=0 for x in exits),'delivered':d.exists()}
        emit(stage='PASS',totals=totals,automatic_dispatch=False,independent_chat=False)
if __name__=='__main__': main(Path(sys.argv[1]))
