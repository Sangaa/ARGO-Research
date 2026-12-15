"""R10: transfer of a validation verdict versus reuse of an observation."""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

REF = b'{"id":"A","qty":1,"note":"approved"}'
CASES = [
    ('same', REF, True, True),
    ('format', b'{ "note":"approved", "qty":1, "id":"A" }', True, True),
    ('note_changed', b'{"id":"A","qty":1,"note":"draft"}', True, False),
    ('qty_changed', b'{"id":"A","qty":2,"note":"approved"}', False, True),
    ('both_changed', b'{"id":"A","qty":2,"note":"draft"}', False, False),
    ('wrong_id', b'{"id":"B","qty":1,"note":"approved"}', False, False),
]

def check(ok, message):
    if not ok: raise RuntimeError(message)

def digest(raw): return hashlib.sha256(raw).hexdigest()
def emit(**kw): print(json.dumps(kw, sort_keys=True), flush=True)

def unique(pairs):
    result = {}
    for k,v in pairs:
        if k in result: raise ValueError('duplicate key')
        result[k] = v
    return result

def observe(raw):
    x=json.loads(raw, object_pairs_hook=unique)
    check(type(x['id']) is str and type(x['qty']) is int and type(x['note']) is str,'schema')
    return x

def verdict(x, contract):
    if contract == 'stock-v1': return x['id']=='A' and x['qty']==1
    if contract == 'release-v1': return x['id']=='A' and x['note']=='approved'
    raise ValueError('unknown contract')

def worker(src,dst,policy,contract,packet):
    raw=src.read_bytes()
    if policy=='bytes': accepted=raw==REF
    elif policy=='reuse_verdict': accepted=packet['verdict']
    elif policy=='fresh': accepted=verdict(observe(raw),contract)
    elif policy=='reuse_observation':
        if packet['sha256']!=digest(raw): return 24
        accepted=verdict(packet['observation'],contract)
    else: raise ValueError('unknown policy')
    if not accepted: return 23
    with dst.open('xb') as f: f.write(raw)
    return 0

def main():
    script=str(Path(__file__).resolve())
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); src=root/'source'; totals={}
        for policy in ('bytes','reuse_verdict','fresh','reuse_observation'):
            fa=fr=0
            for name,raw,stock,release in CASES:
                src.write_bytes(raw)
                seen=src.read_bytes(); observation=observe(seen)
                old=verdict(observation,'stock-v1')
                packet={'sha256':digest(seen),'observation':observation,'verdict':old}
                check(old==stock,'bad prior oracle')
                dst=root/(policy+'-'+name)
                p=subprocess.run([sys.executable,'-I',script,'worker',str(src),str(dst),policy,'release-v1',json.dumps(packet)],capture_output=True,timeout=10)
                check(p.returncode in (0,23),'worker crash: '+str(p.stderr))
                accepted=p.returncode==0
                check(dst.exists()==accepted,'exit/effect mismatch')
                if accepted: check(dst.read_bytes()==raw,'wrong effect bytes')
                fa+=int(accepted and not release); fr+=int(not accepted and release)
                emit(policy=policy,case=name,prior_stock=old,expected_release=release,exit=p.returncode,output=accepted)
            totals[policy]={'false_accepts':fa,'false_rejects':fr}
        check(totals=={'bytes':{'false_accepts':0,'false_rejects':2},'reuse_verdict':{'false_accepts':1,'false_rejects':1},'fresh':{'false_accepts':0,'false_rejects':0},'reuse_observation':{'false_accepts':0,'false_rejects':0}},'comparison mismatch')
        # Same observed bytes, distinct contracts: a cache keyed only by bytes aliases them.
        raw=CASES[2][1]; observed=observe(raw); key=digest(raw)
        cache={key:verdict(observed,'stock-v1')}
        scoped={(key,'stock-v1'):cache[key]}
        check(cache[key] is True and verdict(observed,'release-v1') is False,'negative control inert')
        check((key,'release-v1') not in scoped,'scoped cache aliases contracts')
        emit(control='verdict_cache',same_digest=True,unscoped_wrong=True,scoped_miss=True)
        # Same observation packet, changed bytes: reject stale reuse before creating output.
        packet={'sha256':digest(REF),'observation':observe(REF),'verdict':True}
        src.write_bytes(CASES[2][1]); dst=root/'stale-packet'
        p=subprocess.run([sys.executable,'-I',script,'worker',str(src),str(dst),'reuse_observation','release-v1',json.dumps(packet)],capture_output=True,timeout=10)
        check(p.returncode==24 and not dst.exists(),'stale packet accepted')
        emit(control='stale_observation',exit=p.returncode,output=False)
        emit(result='PASS',totals=totals,independent_chat=False,kernel_invoked=False)

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker':
        sys.exit(worker(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4],sys.argv[5],json.loads(sys.argv[6])))
    main()
