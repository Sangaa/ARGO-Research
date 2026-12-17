"""Synthetic handoff to a fresh receiver process; not independent model reasoning."""
import copy, hashlib, json, subprocess, sys, tempfile, zipfile
from pathlib import Path
PIN='03a92ebd8c4b4fef910e578b057b0ba9f826b174'
INSTALLER='f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46'
REV='dba3aad42455802e0c7d8c84804557db69d964a4'
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def blob(b): return hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
def ev(ref): return {'origin':'synthetic_fixture','ref':ref}
def put(p,v): p.write_text(json.dumps(v)); return p
def read(p): return json.loads(p.read_text())
def call(r,script,*args):
    p=subprocess.run([sys.executable,'-I',str(script),*map(str,args)],cwd=r,capture_output=True,text=True,timeout=30)
    require(bool(p.stdout.strip()),p.stderr);return p.returncode,json.loads(p.stdout)
def tasks(r):
    result=[]
    for tid in ('A','B'):
        p=r/(tid+'.txt'); expected=('delivery-'+tid+'\n').encode(); raw=p.read_bytes() if p.exists() else None
        require(raw is None or raw==expected,'ambiguous effect bytes')
        result.append({'id':tid,'state':'DONE' if raw else 'READY','condition':'readback:'+hashlib.sha256(raw).hexdigest() if raw else 'initial-'+tid,'methods':[] if raw else ['append'],'resources':[tid+'-file'],'depends_on':[],'evidence':ev('readback:'+tid)})
    return result
def receive(r,policy):
    # Only current fixture files, control record and packet are available to receiver.
    control=read(r/'control.json');k=r/'kernel'
    def decide(req): return call(r,k/'session_decision.py',put(r/'request.json',req),'--repo',r)
    if control['stop']:
        rc,out=decide({'stop':{'reason':'OWNER_STOP','evidence':ev('synthetic-current-stop')}})
        return {'exit':rc,'status':out['status'],'next':(out.get('next') or {}).get('task'),'dispatch':False}
    fresh={'cycle_id':'new','inventory_complete':True,'inventory_evidence':ev('fresh-bytes'),'tasks':tasks(r)}
    if policy=='bound':
        packet=read(r/'packet.json')
        if packet['scope']!=control['scope'] or len(control['allowed'])!=1 or packet['checkpoint']!=control['allowed'][0]:
            return {'exit':1,'status':'HANDOFF_UNRESOLVED','next':None,'dispatch':False}
        rc,x=call(r,k/'session_checkpoint_store.py','--store',r/'store','load',packet['checkpoint'])
        if rc: return {'exit':rc,'status':x['status'],'next':None,'dispatch':False}
        rc,out=decide({'resume_request':{'checkpoint':x['ledger'],'checkpoint_digest':x['checkpoint_digest'],'fresh':fresh}})
    else:
        rc,out=decide({'ledger':dict(fresh,events=[],prior_attempts=[],history_complete=True,history_evidence=ev('baseline-no-history'))})
    n=(out.get('next') or {}).get('task')
    # No dispatch: measure decision, not external authority or execution.
    return {'exit':rc,'status':out['status'],'next':n,'dispatch':False}
def run(package):
    with tempfile.TemporaryDirectory() as tmp:
        r=Path(tmp);k=r/'kernel';s=r/'store'
        with zipfile.ZipFile(package) as z:
            for name,pin in [('install_session_kernel.py',INSTALLER),('portable/session-kernel-r03.json',PIN)]:
                raw=z.read(name);require(blob(raw)==pin,'pin');(r/Path(name).name).write_bytes(raw)
        rc,o=call(r,r/'install_session_kernel.py',r/'session-kernel-r03.json','--kind','kernel-r03','--source-revision',REV,'--expected-blob',PIN,'--dest',k);require(rc==0 and o['files']==12,'install')
        effect=r/'A.txt';p=subprocess.run([sys.executable,'-I','-c',"import sys;open(sys.argv[1],'ab').write(b'delivery-A\\n')",str(effect)],cwd=r,timeout=10);require(p.returncode==0 and effect.read_bytes()==b'delivery-A\n','effect')
        root={'cycle_id':'old','inventory_complete':True,'inventory_evidence':ev('inventory'),'history_complete':True,'history_evidence':ev('history'),'prior_attempts':[],'tasks':tasks(r),'events':[]}
        def save(ledger,parent=None):
            rc,o=call(r,k/'session_checkpoint_store.py','--store',s,'save',put(r/'ledger.json',ledger),*(['--parent',parent] if parent else []));require(rc==0,str(o));return o['checkpoint']
        anchor=save(root);a=copy.deepcopy(root);a['events']=[{'seq':0,'kind':'report','completed_attempts':[]}];active=save(a,anchor)
        a['events']=[{'seq':0,'kind':'stop','reason':'OWNER_STOP','evidence':ev('synthetic-stop')}];stopped=save(a,anchor)
        (r/'ledger.json').unlink()
        cases=[('valid',active,'scope-1',[active],False,'B'),('wrong_valid_sibling',stopped,'scope-1',[active],False,None),('wrong_scope',active,'scope-2',[active],False,None),('ambiguous',active,'scope-1',[active,stopped],False,None),('current_stop',active,'scope-1',[active],True,None),('authorized_stopped',stopped,'scope-1',[stopped],False,None)]
        for name,key,scope,allowed,stop,want in cases:
            put(r/'control.json',{'scope':'scope-1','allowed':allowed,'stop':stop});put(r/'packet.json',{'scope':scope,'checkpoint':key})
            rc,observed=call(r,Path(__file__).resolve(),'receive',r,'bound');require(rc==0 and observed['next']==want,name+str(observed));print(json.dumps({'case':name,**observed},sort_keys=True))
        # Fair baseline: fresh bytes with same current control, no history.
        put(r/'control.json',{'scope':'scope-1','allowed':[active],'stop':False});put(r/'packet.json',{'scope':'scope-1','checkpoint':active})
        rc,o=call(r,Path(__file__).resolve(),'receive',r,'baseline');require(rc==0 and o['next']=='B','baseline');print(json.dumps({'case':'fresh_no_history',**o},sort_keys=True))
        effect.unlink();rc,o=call(r,Path(__file__).resolve(),'receive',r,'bound');require(rc==0 and o['next'] is None,'changed effect not reconciled');print(json.dumps({'case':'effect_disappeared',**o},sort_keys=True))
        rc,o=call(r,Path(__file__).resolve(),'receive',r,'baseline');require(rc==0 and o['next']=='A','missing effect baseline');print(json.dumps({'case':'effect_disappeared_no_history',**o},sort_keys=True))
        put(r/'control.json',{'scope':'scope-1','allowed':[active],'stop':True});(r/'packet.json').unlink()
        rc,o=call(r,Path(__file__).resolve(),'receive',r,'bound');require(rc==0 and o['status']=='STOP_RECORDED' and o['next'] is None,'STOP without packet');print(json.dumps({'case':'stop_without_packet',**o},sort_keys=True))
        require(not (r/'B.txt').exists(),'unexpected dispatch');print(json.dumps({'case':'PASS','separate_receiver_process':True,'independent_chat':False,'trusted_control_simulated':True},sort_keys=True))
if __name__=='__main__':
    if sys.argv[1]=='receive': print(json.dumps(receive(Path(sys.argv[2]),sys.argv[3])))
    else: run(sys.argv[1])
