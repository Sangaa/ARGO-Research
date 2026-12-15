"""R07: synchronized competing delivery; no network or live repository writes."""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

PAYLOAD = b'delivery-v1\n'
WORKER = """from pathlib import Path
import sys
s,d=map(Path,sys.argv[1:]); raw=s.read_bytes()
if d.exists(): sys.exit(16)
print('PRECHECK_ABSENT',flush=True)
if sys.stdin.readline().strip()!='GO': sys.exit(18)
try:
    with d.open('xb') as f: f.write(raw)
except FileExistsError: sys.exit(17)
"""
COMPETITOR = "from pathlib import Path; import sys; Path(sys.argv[1]).open('xb').write(bytes.fromhex(sys.argv[2]))"

def require(ok,msg):
    if not ok: raise RuntimeError(msg)

def emit(**kw): print(json.dumps(kw,sort_keys=True),flush=True)

def main(kernel):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for name,other,want_rc,want_state in [('solo',None,0,'DONE'),('equivalent',PAYLOAD,17,'DONE'),('conflict',b'foreign\n',17,'WAITING')]:
            r=root/name; r.mkdir(); src=r/'source'; dst=r/'destination'; src.write_bytes(PAYLOAD)
            with subprocess.Popen([sys.executable,'-I','-c',WORKER,str(src),str(dst)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as p:
                try:
                    require(p.stdout.readline().strip()=='PRECHECK_ABSENT' and not dst.exists(),'precheck')
                    competitor_exit=None
                    if other is not None:
                        c=subprocess.run([sys.executable,'-I','-c',COMPETITOR,str(dst),other.hex()],capture_output=True,timeout=10)
                        competitor_exit=c.returncode; require(competitor_exit==0 and dst.read_bytes()==other,'competitor effect')
                    _,stderr=p.communicate('GO\n',timeout=10)
                finally:
                    if p.poll() is None: p.kill(); p.wait()
                require(p.returncode==want_rc,'worker: '+stderr)
                rc=p.returncode
            raw=dst.read_bytes(); require(raw==(PAYLOAD if other is None else other),'unexpected overwrite')
            state='DONE' if raw==PAYLOAD else 'WAITING'
            require(state==want_state,'wrong observed state')
            def ev(ref): return {'origin':'local_fixture','ref':ref}
            task={'id':'A','state':state,'condition':'sha256:'+hashlib.sha256(raw).hexdigest(),'methods':[],'evidence':ev('readback')}
            if state=='WAITING': task.update(owner='fixture',resume_when='resolve conflicting destination without overwrite')
            ledger={'cycle_id':name,'inventory_complete':True,'inventory_evidence':ev('inventory'),'history_complete':True,'history_evidence':ev('history'),'prior_attempts':[{'id':'a1','task':'A','method':'exclusive-copy','condition':'precheck-absent','evidence':ev('worker-exit-'+str(rc))}],'tasks':[task],'events':[]}
            inp=r/'ledger.json'; inp.write_text(json.dumps(ledger))
            g=subprocess.run([sys.executable,'-I',str(kernel/'session_cycle_guard.py'),str(inp)],capture_output=True,text=True,timeout=10)
            out=json.loads(g.stdout); require(g.returncode==0 and not out['next_actions'] and out['status']=='END_OR_WAIT_CONSISTENT','unexpected guard decision')
            emit(case=name,worker_exit=rc,competitor_exit=competitor_exit,exit_only_done=rc==0,observed_state=state,guard_status=out['status'],retry_offered=bool(out['next_actions']),effect_owner='worker' if other is None else 'competitor',destination_preserved=True)
        emit(result='PASS',actual_race=True,automatic_dispatch=False,independent_chat=False)
if __name__=='__main__': main(Path(sys.argv[1]).resolve())
