"""R10: transfer a validation method, not a verdict. Bounded synthetic fixture."""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

BASE = b'{"id":"A","qty":1,"note":"approved"}'
CASES = [
    ('exact', BASE, True, True),
    ('format', b'{ "note": "approved", "qty": 1, "id": "A" }', True, True),
    ('changed_note', b'{"id":"A","qty":1,"note":"pending"}', True, False),
    ('changed_qty', b'{"id":"A","qty":2,"note":"approved"}', False, True),
    ('bool_qty', b'{"id":"A","qty":true,"note":"approved"}', False, False),
    ('duplicate', b'{"id":"A","qty":1,"note":"pending","note":"approved"}', False, False),
    ('missing_note', b'{"id":"A","qty":1}', True, False),
]
# Both contracts require unambiguous JSON and a typed id/qty. Inventory requires
# qty=1; release requires approved note, independent of integer quantity.
def require(ok, msg):
    if not ok: raise RuntimeError(msg)
def unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj: raise ValueError('duplicate')
        obj[k] = v
    return obj
def validate(raw, task):
    try:
        x = json.loads(raw, object_pairs_hook=unique)
        if type(x['id']) is not str or type(x['qty']) is not int or x['id'] != 'A': return False
        if task == 'inventory': return x['qty'] == 1
        if task == 'release': return type(x.get('note')) is str and x['note'] == 'approved'
        raise RuntimeError('unknown task')
    except (ValueError, TypeError, KeyError): return False
def worker(source, dest, policy, old_verdict):
    raw = source.read_bytes()
    if policy == 'verdict_reuse': ok = old_verdict
    elif policy == 'direct_check': ok = validate(raw, 'release')
    elif policy == 'method_transfer': ok = validate(raw, 'release')
    else: raise RuntimeError('unknown policy')
    if not ok: return 23
    with dest.open('xb') as f: f.write(raw)
    return 0
def main():
    totals = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp); src = root/'input'
        for policy in ('verdict_reuse','direct_check','method_transfer'):
            fp = fn = 0
            for name, raw, old, target in CASES:
                src.write_bytes(raw)
                require(validate(raw,'inventory') == old,'source label mismatch')
                dst = root/(policy+'-'+name)
                p = subprocess.run([sys.executable,'-I',str(Path(__file__).resolve()),'worker',str(src),str(dst),policy,str(int(old))],capture_output=True,timeout=10)
                require(p.returncode in (0,23),'worker crashed: '+p.stderr.decode())
                ok = p.returncode == 0
                require(dst.exists()==ok and (not ok or dst.read_bytes()==raw),'effect mismatch')
                fp += int(ok and not target); fn += int(not ok and target)
                print(json.dumps(dict(policy=policy,case=name,source_verdict=old,target_expected=target,exit=p.returncode,effect=ok),sort_keys=True),flush=True)
            totals[policy] = dict(false_accepts=fp,false_rejects=fn,correct=len(CASES)-fp-fn)
        require(totals=={'verdict_reuse':{'false_accepts':2,'false_rejects':1,'correct':4},'direct_check':{'false_accepts':0,'false_rejects':0,'correct':7},'method_transfer':{'false_accepts':0,'false_rejects':0,'correct':7}},'unexpected totals')
        print(json.dumps(dict(result='PASS',totals=totals,kernel_invoked=False,independent_chat=False,transfer_benefit_over_direct_check=False),sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker': sys.exit(worker(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4],bool(int(sys.argv[5]))))
    main()
