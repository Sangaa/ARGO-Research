"""Bounded R03 process interruption experiment; synthetic non-idempotent append.
Run: python3 -I horus_interruption_r01.py <R03 delivery ZIP>
POSIX only. No network, no repository writes, no real Chat-session restart.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

PINS = {
    'install_session_kernel.py': 'f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46',
    'portable/session-kernel-r03.json': '03a92ebd8c4b4fef910e578b057b0ba9f826b174',
    'portable/library-runtime-r01.json': '15362a18da2c425d3e92cda83ca51d16c5aea8d9',
}
REV = 'dba3aad42455802e0c7d8c84804557db69d964a4'
LIB_REV = '06dfbe38f4bebfa498e8179bbea8928ca57b3ef1'
CARD_REV = '2333cacc09164b8bc37a9be9e8fc2950c3d0a40d'
CARD_BLOB = 'e7514c4617d4494039af87cd8a0d1c19228dfe77'


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def emit(stage, **fields):
    print(json.dumps({'stage': stage, **fields}, sort_keys=True), flush=True)


def run(package):
    require(os.name == 'posix', 'POSIX required for interruption fixture')
    with tempfile.TemporaryDirectory(prefix='horus-interruption-') as tmp:
        root = Path(tmp)
        with zipfile.ZipFile(package) as z:
            require(set(z.namelist()) == set(PINS), 'unexpected ZIP contents')
            for name, pin in PINS.items():
                raw = z.read(name)
                require(blob(raw) == pin, 'wrong blob: '+name)
                dst = root/name
                dst.parent.mkdir(exist_ok=True)
                dst.write_bytes(raw)
        kernel, lib = root/'kernel', root/'library'
        def cli(script, *args, parse=True):
            p = subprocess.run([sys.executable, '-I', str(script), *map(str,args)], cwd=root,
                               capture_output=True, text=True, timeout=30)
            return p.returncode, json.loads(p.stdout) if parse else p.stdout
        def put(name, obj):
            p = root/name
            p.write_text(json.dumps(obj), encoding='utf-8')
            return p
        def ev(ref):
            return {'origin': 'local_fixture_observation', 'ref': ref}
        for kind, bundle, rev, dest, count in [('kernel-r03','portable/session-kernel-r03.json',REV,kernel,12),('library','portable/library-runtime-r01.json',LIB_REV,lib,4)]:
            code, o = cli(root/'install_session_kernel.py',root/bundle,'--kind',kind,'--source-revision',rev,'--expected-blob',PINS[bundle],'--dest',dest)
            require((code,o['files'])==(0,count),'installation failed')
        emit('install', pins_matched=3, kernel_files=12, library_files=4)
        spec={'query':'interrupted attempt evidence checkpoint resume','revision':CARD_REV,'own_authors':['HORUS'],'own_cards':[]}
        tasks=[{'id':tid,'state':'READY','condition':'initial-'+tid,'methods':['append'], 'resources':[tid+'-file'],'depends_on':[],'evidence':ev('initial-'+tid),'experience':spec} for tid in ['A','B']]
        initial={'cycle_id':'cycle-1','inventory_complete':True,'inventory_evidence':ev('inventory-1'),'history_complete':True,'history_evidence':ev('history-1'),'prior_attempts':[],'tasks':tasks,'events':[{'seq':0,'kind':'attempt','id':'a1','task':'A','condition':'initial-A','method':'append'}]}
        store=root/'store'; receipts=root/'receipts'; receipts.mkdir()
        def save(ledger,parent=None):
            args=['--store',store,'save',put('ledger.json',ledger)]
            if parent: args+=['--parent',parent]
            code,out=cli(kernel/'session_checkpoint_store.py',*args)
            require(code==0,'save failed: '+str(out))
            return out['checkpoint']
        def load(key):
            code,out=cli(kernel/'session_checkpoint_store.py','--store',store,'load',key)
            require(code==0,'load failed')
            return out
        def decide(data):
            return cli(kernel/'session_decision.py',put('request.json',data),'--repo',root,'--library',lib,'--library-capsule',lib/'portable/session-experience-selected-r01.json','--expected-library-capsule-blob',CARD_BLOB,'--receipt-root',receipts)
        checkpoint=save(initial)
        # Child changes A then terminates ONLY its own recorder parent before receipt publication.
        effect=root/'A.txt'
        command="import os,signal,sys; f=open(sys.argv[1],'ab'); f.write(b'delivery-A\\n'); f.flush(); os.fsync(f.fileno()); f.close(); os.kill(os.getppid(),signal.SIGKILL)"
        binding=['--cycle','cycle-1','--attempt','a1','--task','A','--method','append','--condition','initial-A']
        code,_=cli(kernel/'session_command_receipt.py','run','--dest',receipts/'a1','--cwd',root,*binding,'--',sys.executable,'-I','-c',command,effect,parse=False)
        require(code==-9 and effect.read_bytes()==b'delivery-A\n','interruption not reproduced')
        require((receipts/'a1/intent.json').is_file() and not (receipts/'a1/receipt.json').exists(),'wrong receipt state')
        emit('interrupted', recorder_exit=code, intent=True, receipt=False, effect_rows=1)
        # All recovery decisions use fresh CLI processes and saved checkpoints.
        resumed=load(checkpoint)
        fresh={'cycle_id':'cycle-2','inventory_complete':True,'inventory_evidence':ev('fresh-inventory'),'tasks':copy.deepcopy(tasks)}
        code,out=decide({'resume_request':{'checkpoint':resumed['ledger'],'checkpoint_digest':resumed['checkpoint_digest'],'fresh':fresh}})
        candidates=out['recovery']['independent_candidates']
        require(code==1 and out['next'] is None and [x['task'] for x in candidates]==['B'],'unsafe recovery route')
        emit('resume_unresolved',exit=code,status=out['status'],next=out['next'],independent=[x['task'] for x in candidates])
        code,out=cli(kernel/'session_command_receipt.py','verify','--dest',receipts/'a1',*binding,'--expected-receipt-sha256','0'*64)
        require(code==1 and out['status']=='ATTEMPT_EFFECT_UNRESOLVED','missing receipt falsely verified')
        emit('receipt_review',exit=code,status=out['status'])
        # A separate observer reads actual effect bytes, not the worker report.
        raw=effect.read_bytes(); require(raw==b'delivery-A\n','unexpected effect')
        observed=hashlib.sha256(raw).hexdigest()
        old=copy.deepcopy(resumed['ledger']); old['events'].append({'seq':1,'kind':'outcome','attempt':'a1','result':'DONE','evidence':ev('readback-sha256:'+observed)})
        reconciled=save(old,checkpoint); saved=load(reconciled)
        fresh['tasks'][0].update(state='DONE',methods=[],condition='effect-sha256:'+observed,evidence=ev('fresh-readback:'+observed))
        code,out=decide({'resume_request':{'checkpoint':saved['ledger'],'checkpoint_digest':saved['checkpoint_digest'],'fresh':fresh}})
        require(code==0 and out['next']['task']=='B','resume did not select independent task')
        prepared=out['recovery']['reconciliation']['ledger']
        require([a['id'] for a in prepared['prior_attempts']]==['a1'],'history lost')
        next_key=save(prepared,reconciled); load(next_key)
        emit('resume_reconciled',exit=code,status=out['status'],next=out['next']['task'],prior_attempts=len(prepared['prior_attempts']),effect_sha256=observed,receipt_still_missing=not (receipts/'a1/receipt.json').exists())
        # Matched stale-input negative control, no checkpoint: both A and B READY.
        naive=dict(initial,cycle_id='baseline',events=[])
        code,out=decide({'ledger':naive})
        require(code==0 and out['next']['task']=='A','baseline unexpected')
        baseline=root/'baseline-A.txt'; baseline.write_bytes(raw)
        with baseline.open('ab') as f: f.write(b'delivery-A\n')
        require(baseline.read_bytes()==raw*2 and effect.read_bytes()==raw,'duplicate-control mismatch')
        emit('stale_input_control',baseline_next='A',baseline_rows=2,recovered_rows=1,causal_scope='matched constructed stale ledger only')
        # Operator, not kernel, executes the selected B once and checks actual output.
        b=root/'B.txt'; b.write_bytes(b'delivery-B\n'); require(b.read_bytes()==b'delivery-B\n','B effect missing')
        emit('operator_effect',A_rows=1,B_rows=1,automatic_dispatch=False)
        emit('PASS',separate_processes=True,real_chat_restart=False,scientific_learning_claim=False)


if __name__=='__main__':
    run(sys.argv[1])
