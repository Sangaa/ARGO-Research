import json, subprocess, hashlib, pathlib
from claim_check_detection import Plan, Case, Requirement
for name,sha in [('claim_check_detection.py','c624527f2b8da5def0e2b09abda32438344bb2e8'),('r10_rec_01.js','6dfc4df943d0758e6708eacfb6d737bc2c8480f8')]:
    data=pathlib.Path(name).read_bytes(); assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==sha
# Freeze reference labels before evaluating the classifier.
plan=Plan((Requirement('empty_conflict',1,2),),(Case('empty_conflict','empty',True),Case('empty_conflict','singleton',False),Case('empty_conflict','mixed',False)))
wide=Plan((Requirement('source_contract',1,1),),(Case('source_contract','third_source',True),Case('source_contract','known_source',False)))
impossible=Plan((Requirement('empty_conflict',2,2),),plan.cases)
script="""const fs=require('node:fs');eval(fs.readFileSync('r10_rec_01.js','utf8') + `\nconst vals=[0,1,3,7,15];const p=vals.filter(t=>vals.some(u=>(u&1)===1&&((u&1)===0||(t&1)===0))); const known=vals.filter(t=>vals.some(u=>(u&1)===1&&((u&1)===1||(t&1)===1)));console.log(JSON.stringify({empty:fix([])==='CONFLICT',singleton:fix([0])==='CONFLICT',mixed:fix([0,15])==='CONFLICT',third_source:fix(p)==='CONFLICT',known_source:fix(known)==='CONFLICT',projected:p}));`);"""
r=subprocess.run(['node','-e',script],check=True,capture_output=True,text=True);print(r.stdout,end=''); actual=json.loads(r.stdout.splitlines()[-1]);obs=[(c.key,actual[c.key]) for c in plan.cases]
for name,result,expected in [('declared_empty_scope',plan.evaluate(obs),'PASS_DECLARED_FIXTURES'),('missing_observation',plan.evaluate(obs[:-1]),'INCOMPLETE_FIXTURES'),('impossible_plan',impossible.evaluate(obs),'UNSATISFIABLE_PLAN'),('overbroad_source_contract',wide.evaluate([(c.key,actual[c.key]) for c in wide.cases]),'FAIL_FIXTURES')]:
    assert result.status==expected; print(name,result.status,result.exit_code,[(x.tp,x.tn,x.fp,x.fn,x.missing) for x in result.regions])
