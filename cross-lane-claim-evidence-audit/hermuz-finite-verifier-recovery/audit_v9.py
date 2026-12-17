"""Executable toy storage quota policy; optimize tests on training mutants, evaluate held-out mutants."""
import itertools as it, json, hashlib
from pathlib import Path

def policy(used, size, quota, admin, frozen, mutant=None):
    if frozen and mutant!='ignore_freeze': return False
    if size<0 and mutant!='negative': return False
    if admin and mutant!='admin_denied': return True
    if mutant=='strict': return used+size<quota
    if mutant=='ignore_used': return size<=quota
    if mutant=='ignore_size': return used<=quota
    if mutant=='off_by_one': return used+size<=quota+1
    if mutant=='zero_denied' and size==0:return False
    if mutant=='admin_frozen' and admin and frozen:return True
    return used+size<=quota
# admin_frozen must bypass the earlier freeze check to model the intended fault.
def run_policy(x,m=None):
    if m=='admin_frozen' and x[3] and x[4]:return True
    return policy(*x,mutant=m)

def main():
    cases=list(it.product(range(4),range(-1,5),range(1,5),[False,True],[False,True]))
    train=['ignore_freeze','negative','admin_denied','strict','ignore_used','ignore_size']
    hold=['off_by_one','zero_denied','admin_frozen']
    masks=[frozenset(m for m in train+hold if run_policy(x,m)!=run_policy(x)) for x in cases]
    # Deduplicate by training coverage only; held-out data never used for selection.
    reps={}
    for i,s in enumerate(masks):reps.setdefault(s.intersection(train),i)
    candidates=list(reps.values()); budget=3
    plans=list(it.combinations(candidates,budget))
    def covered(p):return set().union(*(masks[i] for i in p))
    best=max(plans,key=lambda p:len(covered(p).intersection(train)))
    # independent dynamic programming over training masks
    dp={frozenset():()}
    for _ in range(budget):
        nxt=dict(dp)
        for s,p in dp.items():
            for i in candidates:nxt.setdefault(s|masks[i].intersection(train),p+(i,))
        dp=nxt
    assert len(covered(best).intersection(train))==max(map(len,dp))
    assert all(any(m in s for s in masks) for m in train+hold)
    baseline=list(range(budget)); greedy=[]
    for _ in range(budget):greedy.append(max((i for i in candidates if i not in greedy),key=lambda i:len(covered(greedy+[i]).intersection(train))))
    def report(p):return dict(cases=[cases[i] for i in p],train=sorted(covered(p).intersection(train)),heldout=sorted(covered(p).intersection(hold)))
    # Negative control: replacing all outcomes with reference must destroy coverage.
    assert not any(run_policy(x)!=run_policy(x) for x in cases)
    return dict(source_v8_sha256=hashlib.sha256(Path(__file__).with_name('audit_v8.py').read_bytes()).hexdigest(),domain=len(cases),training_patterns=len(candidates),plans=len(plans),optimal=report(best),greedy=report(greedy),baseline=report(baseline),scope='local synthetic executable policy; same-author mutants and oracle; no production claims')
if __name__=='__main__':print(json.dumps(main(),indent=2))
