import json
from r14_score import score
from r14_rank import rank_score

def check(ok, msg):
    if not ok:
        raise RuntimeError(msg)

# Exposed synthetic fixture only: same sets, different order; one positive miss.
corpus = ['a','b','c','x','y']
labels = {'p1':['a','b'], 'p2':['c'], 'n':[]}
front = {'p1':['a','x','b'], 'p2':['x'], 'n':[]}
back = {'p1':['x','a','b'], 'p2':['x'], 'n':[]}
check(score(labels, front) == score(labels, back), 'set metrics changed')
for name, run, expected in [('front',front,{'first_relevant_rank':{'p1':1,'p2':None},'mrr_positive':'1/2'}), ('back',back,{'first_relevant_rank':{'p1':2,'p2':None},'mrr_positive':'1/4'})]:
    got = rank_score(labels,run,corpus)
    check(got == expected, 'rank mismatch: '+name)
    print(json.dumps(dict(arm=name,set_metrics=score(labels,run),rank=got),sort_keys=True))
for name, l, r in [('invented_prediction',labels,dict(front,p2=['phantom'])), ('shared_invented_id',dict(labels,p2=['phantom']),dict(front,p2=['phantom']))]:
    try:
        rank_score(l,r,corpus)
    except ValueError as e:
        check(str(e)=='unknown corpus ID','wrong rejection: '+name)
        print(json.dumps(dict(control=name,error=str(e)),sort_keys=True))
    else:
        raise RuntimeError('unknown ID accepted: '+name)
check(rank_score({'n':[]},{'n':[]},corpus)=={'first_relevant_rank':{},'mrr_positive':None},'undefined MRR')
print(json.dumps(dict(result='PASS',scope='rank and corpus membership fixtures'),sort_keys=True))
