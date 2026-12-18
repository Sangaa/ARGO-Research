"""R08: observed completion versus current dependent input. Local fixture only."""
import copy, hashlib, json, subprocess, sys, tempfile
from pathlib import Path

EXPECTED = b'approved-v1\n'
CHANGED = b'unapproved-v2\n'
WORKER = """from pathlib import Path
import hashlib, sys
s,d=map(Path,sys.argv[1:3]); raw=s.read_bytes()
if sys.argv[3]!='blind' and hashlib.sha256(raw).hexdigest()!=sys.argv[3]: sys.exit(23)
with d.open('xb') as f: f.write(b'derived:'+raw)
"""
def require(ok, message):
    if not ok: raise RuntimeError(message)
def digest(raw): return hashlib.sha256(raw).hexdigest()
def emit(**kw): print(json.dumps(kw,sort_keys=True),flush=True)
def ev(ref): return {'origin':'fixture_readback','ref':ref}

KERNEL_PINS = {'session_decision.py': '5e1c04333d639277c5b60590747acbe346beb4c4', 'session_cycle_guard.py': '7686fd36758a25d71e15087767b90e1ad92ff419', 'session_checkpoint_resume.py': '054de5e0c0bc1c1fee91487fc42b0703e85480cd', 'session_checkpoint_store.py': 'c972a69488ab87b61260ea2c8536abe5d88b0f83', 'session_recovery_route.py': 'ac0460d3e094458e5abcb0961d9b2f55d5826910', 'session_capability_probe.py': '5897244356be2aa96a993307f1d4d2fae4ddcb9c', 'session_experience_applicability.py': '10e9fb589e5119c68a33858776270ddf86e152e0', 'merge_execution_witness.py': 'ed9416b29fefb0decdecd388a6e204de144c4099', 'review_scope_delta.py': '8e73a7cb1a95be1e4f46df732dc129c2685927fa', 'session-decision-example.json': '25a64edf7d9d8d8fd197c2d11b75c6895df81782', 'session_command_receipt.py': 'f716c2d844f713e7673b8d129906193cc9ab74ed', 'session_receipt_review.py': '8e03f5d3c09bc9efcc427e56d53d99a08cbda994'}

def verify_kernel(kernel):
    actual_names = {p.name for p in kernel.iterdir()}
    require(actual_names == set(KERNEL_PINS), "kernel directory membership mismatch: " + ",".join(sorted(actual_names ^ set(KERNEL_PINS))))
    for name, expected in KERNEL_PINS.items():
        path = kernel / name
        require(path.is_file() and not path.is_symlink(), "missing or unsafe kernel file: " + name)
        raw = path.read_bytes()
        actual = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        require(actual == expected, "kernel blob mismatch: " + name)

def main(kernel):
    verify_kernel(kernel)
    with tempfile.TemporaryDirectory() as tmp:
        r=Path(tmp); a=r/'A'; a.write_bytes(EXPECTED)
        observed=a.read_bytes(); pin=digest(observed)
        def run(script, req):
            f=r/'request.json'; f.write_text(json.dumps(req))
            p=subprocess.run([sys.executable,'-I','-B',str(kernel/script),str(f),'--repo',str(r)],capture_output=True,text=True,timeout=10)
            require(bool(p.stdout.strip()),p.stderr); return p.returncode,json.loads(p.stdout)
        rows=[{'id':'A','state':'DONE','condition':pin,'methods':[],'resources':['input-A'],'depends_on':[],'evidence':ev(pin)}, {'id':'B','state':'READY','condition':pin,'methods':['derive'],'resources':['input-A','output-B'],'depends_on':['A'],'evidence':ev('input-observed')}, {'id':'C','state':'READY','condition':'independent','methods':['local'],'resources':['output-C'],'depends_on':[],'evidence':ev('independent-observed')}]
        old={'cycle_id':'prior','inventory_complete':True,'inventory_evidence':ev('old'),'history_complete':True,'history_evidence':ev('history'),'prior_attempts':[],'tasks':rows,'events':[]}
        canonical=json.dumps(old,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
        def decide(tasks,cycle):
            fresh={'cycle_id':cycle,'inventory_complete':True,'inventory_evidence':ev(cycle),'tasks':tasks}
            return run('session_decision.py',{'resume_request':{'checkpoint':old,'checkpoint_digest':digest(canonical),'fresh':fresh}})
        def consume(name,expected):
            dest=r/name
            p=subprocess.run([sys.executable,'-I','-c',WORKER,str(a),str(dest),expected],capture_output=True,timeout=10)
            return p.returncode,dest.read_bytes() if dest.exists() else None
        # A later real child changes the previously observed artifact.
        p=subprocess.run([sys.executable,'-I','-c','from pathlib import Path; import sys; Path(sys.argv[1]).write_bytes(bytes.fromhex(sys.argv[2]))',str(a),CHANGED.hex()],capture_output=True,timeout=10)
        require(p.returncode==0 and a.read_bytes()==CHANGED,'mutation not observed')
        rc,o=decide(copy.deepcopy(rows),'stale')
        require(rc==0 and o['next']['task']=='B','stale decision unexpected')
        emit(case='stale_observation',decision=o['next']['task'],exit=rc,actual_input_matches=False)
        rc,raw=consume('blind-B','blind'); require(rc==0 and raw==b'derived:'+CHANGED,'blind control')
        emit(case='blind_consumer',exit=rc,output_exists=True,contract_matches=raw==b'derived:'+EXPECTED)
        rc,raw=consume('checked-B',pin); require(rc==23 and raw is None,'precondition not enforced')
        emit(case='checked_consumer',exit=rc,output_exists=False)
        fresh=copy.deepcopy(rows); fresh[0].update(state='WAITING',condition=digest(a.read_bytes()),owner='fixture',resume_when='resolve changed input',evidence=ev(digest(a.read_bytes())))
        rc,o=decide(fresh,'fresh-conflict'); candidates=[x['task'] for x in o['recovery']['independent_candidates']]
        require(rc==1 and o['next'] is None and candidates==['C'],'incorrect recovery scope')
        emit(case='fresh_conflict',exit=rc,status=o['status'],next=None,independent_candidates=candidates)
        # Restore expected bytes in the controlled fixture only, then observe again.
        a.write_bytes(EXPECTED); require(digest(a.read_bytes())==pin,'restore')
        rc,o=decide(copy.deepcopy(rows),'restored'); require(rc==0 and o['next']['task']=='B','restored task not eligible')
        rc,raw=consume('restored-B',pin); require(rc==0 and raw==b'derived:'+EXPECTED,'restored delivery')
        emit(case='restored_input',decision='B',worker_exit=rc,contract_matches=True)
        emit(result='PASS',automatic_dispatch=False,independent_chat=False)
if __name__=='__main__': main(Path(sys.argv[1]).resolve())
