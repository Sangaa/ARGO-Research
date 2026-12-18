"""R09: task equivalence and binding validation to consumed bytes. Synthetic local fixture."""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

BASE = b'{"id":"A","qty":1,"note":"old"}'
CASES = [
    ('exact', BASE, True),
    ('format', b'{ "qty": 1, "note": "old", "id": "A" }', True),
    ('irrelevant', b'{"id":"A","qty":1,"note":"new"}', True),
    ('changed', b'{"id":"A","qty":2,"note":"old"}', False),
    ('boolean', b'{"id":"A","qty":true,"note":"old"}', False),
    ('duplicate', b'{"id":"A","qty":2,"qty":1,"note":"old"}', False),
]

def require(ok, msg):
    if not ok: raise RuntimeError(msg)

def emit(**kw): print(json.dumps(kw, sort_keys=True), flush=True)

def unique(pairs):
    out = {}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate key')
        out[k] = v
    return out

def project(raw, strict):
    x = json.loads(raw, object_pairs_hook=unique if strict else None)
    if strict and (type(x['id']) is not str or type(x['qty']) is not int):
        raise ValueError('wrong type')
    return (x['id'], x['qty'])

def worker(src, dst, policy):
    raw = src.read_bytes()
    try:
        if policy == 'byte': accepted = hashlib.sha256(raw).digest() == hashlib.sha256(BASE).digest()
        else: accepted = project(raw, policy != 'naive') == ('A',1)
    except (ValueError, KeyError, TypeError): accepted = False
    if not accepted: return 23
    if policy in ('split','bound'):
        print('CHECKED', flush=True)
        if sys.stdin.readline().strip() != 'GO': return 24
        if policy == 'split': raw = src.read_bytes()
    with dst.open('xb') as f: f.write(raw)
    return 0

def main():
    with tempfile.TemporaryDirectory() as tmp:
        r = Path(tmp); src = r/'input'; totals = {}
        script = str(Path(__file__).resolve())
        for policy in ('byte','naive','strict'):
            fp=fn=accepted=0
            for name,raw,valid in CASES:
                src.write_bytes(raw); dst=r/(policy+'-'+name)
                p=subprocess.run([sys.executable,'-I',script,'worker',str(src),str(dst),policy],capture_output=True,timeout=10)
                ok=p.returncode==0
                require(p.returncode in (0,23) and dst.exists()==ok,'worker/effect mismatch')
                if ok: require(dst.read_bytes()==raw,'wrong consumed bytes')
                fp+=int(ok and not valid); fn+=int(not ok and valid); accepted+=int(ok)
                emit(policy=policy,case=name,expected_valid=valid,exit=p.returncode,effect=ok)
            totals[policy]={'accepted':accepted,'false_accepts':fp,'false_rejects':fn}
        require(totals=={'byte':{'accepted':1,'false_accepts':0,'false_rejects':2},'naive':{'accepted':5,'false_accepts':2,'false_rejects':0},'strict':{'accepted':3,'false_accepts':0,'false_rejects':0}},'classification mismatch')
        for policy in ('split','bound'):
            src.write_bytes(BASE); dst=r/policy
            with subprocess.Popen([sys.executable,'-I',script,'worker',str(src),str(dst),policy],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as p:
                require(p.stdout.readline().strip()=='CHECKED','handshake')
                other=subprocess.run([sys.executable,'-I','-c','from pathlib import Path; import sys; Path(sys.argv[1]).write_bytes(bytes.fromhex(sys.argv[2]))',str(src),CASES[3][1].hex()],capture_output=True,timeout=10)
                require(other.returncode==0 and src.read_bytes()==CASES[3][1],'mutation')
                p.communicate('GO\n',timeout=10)
                require(p.returncode==0,'worker failed')
            valid=project(dst.read_bytes(),True)==('A',1)
            require(valid==(policy=='bound'),'TOCTOU mismatch')
            if policy=='bound': require(dst.read_bytes()==BASE,'bound worker did not preserve checked bytes')
            emit(policy=policy,case='change_after_check',exit=p.returncode,competitor_exit=other.returncode,consumed_valid=valid,current_input_valid=False)
        emit(result='PASS',totals=totals,independent_chat=False,kernel_modified=False)

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker': sys.exit(worker(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4]))
    main()
