"""Three-cycle carried-history control; actual failed synthetic commands, no dispatch by kernel."""
import copy, json, subprocess, sys, tempfile, shutil
from pathlib import Path

def require(ok, msg):
    if not ok: raise RuntimeError(msg)
def emit(**kw): print(json.dumps(kw,sort_keys=True))
def ev(ref): return {'origin':'fixture','ref':ref}
def main(kernel):
    with tempfile.TemporaryDirectory() as tmp:
        r=Path(tmp)
        def call(k,name,req,*args):
            f=r/'input.json'; f.write_text(json.dumps(req))
            p=subprocess.run([sys.executable,'-I',str(k/name),str(f),*args],capture_output=True,text=True,timeout=10)
            require(bool(p.stdout.strip()),p.stderr); return p.returncode,json.loads(p.stdout)
        def snapshot(cid,condition='unchanged'):
            return {'cycle_id':cid,'inventory_complete':True,'inventory_evidence':ev(cid),'tasks':[{'id':'A','state':'READY','condition':condition,'methods':['git','api'],'evidence':ev('observed-'+cid)}]}
        def attempt(ledger,aid,method,exitcode):
            p=subprocess.run([sys.executable,'-I','-c',f'raise SystemExit({exitcode})'],capture_output=True,timeout=10)
            require(p.returncode==exitcode,'child status')
            ledger=copy.deepcopy(ledger); ledger['events']=[{'seq':0,'kind':'attempt','id':aid,'task':'A','method':method,'condition':'unchanged'},{'seq':1,'kind':'outcome','attempt':aid,'result':'BLOCKED','resume_when':'changed condition','owner':'fixture','evidence':ev(aid+'-exit-'+str(p.returncode))}]
            rc,o=call(kernel,'session_cycle_guard.py',ledger);require(rc==0 and o['status']!='VIOLATION','invalid ledger');return ledger
        def resume(k,old,fresh):
            f=r/'digest.json';f.write_text(json.dumps(old));p=subprocess.run([sys.executable,'-I',str(k/'session_checkpoint_resume.py'),str(f),'--digest-only'],capture_output=True,text=True,timeout=10);require(p.returncode==0,'digest failed')
            rc,o=call(k,'session_checkpoint_resume.py',{'checkpoint':old,'checkpoint_digest':p.stdout.strip(),'fresh':fresh});require(rc==0 and o['status']=='RESUME_LEDGER_PREPARED',str(o));return o['ledger'],o['guard']
        first=dict(snapshot('c1'),history_complete=True,history_evidence=ev('initial'),prior_attempts=[],events=[])
        first=attempt(first,'a1','git',7)
        second,g=resume(kernel,first,snapshot('c2'));require([x['method'] for x in g['next_actions']]==['api'],'first alternative');emit(cycle=2,prior=[x['id'] for x in second['prior_attempts']],methods=[x['method'] for x in g['next_actions']])
        second=attempt(second,'a2','api',9)
        third,g=resume(kernel,second,snapshot('c3'));require([x['id'] for x in third['prior_attempts']]==['a1','a2'] and not g['next_actions'] and g['status']=='REFRESH_TASK_OBSERVATION','carried history lost');emit(cycle=3,prior=[x['id'] for x in third['prior_attempts']],status=g['status'],methods=[])
        fourth,g=resume(kernel,third,snapshot('c4','changed'));require(len(fourth['prior_attempts'])==2 and [x['method'] for x in g['next_actions']]==['git','api'],'changed condition suppressed');emit(cycle=4,prior=[x['id'] for x in fourth['prior_attempts']],methods=[x['method'] for x in g['next_actions']])
        mutant=r/'mutant';shutil.copytree(kernel,mutant);f=mutant/'session_checkpoint_resume.py';src=f.read_text();old='prior = [dict(x) for x in old["prior_attempts"]]';require(src.count(old)==1,'mutation anchor');f.write_text(src.replace(old,'prior = []'))
        broken,g=resume(mutant,second,snapshot('c3'));require([x['id'] for x in broken['prior_attempts']]==['a2'] and [x['method'] for x in g['next_actions']]==['git'],'mutation did not discriminate');emit(control='drop_carried_history',prior=[x['id'] for x in broken['prior_attempts']],methods=[x['method'] for x in g['next_actions']],mutant_detected=True)
        emit(result='PASS',actual_child_exits=[7,9],independent_chat=False,automatic_dispatch=False)
if __name__=='__main__': main(Path(sys.argv[1]).resolve())
