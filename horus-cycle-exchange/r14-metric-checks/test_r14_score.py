import json
from r14_score import score

def check(ok, msg):
    if not ok: raise RuntimeError(msg)

# Synthetic labels: no R14 questions, card IDs or answer key.
labels = {'p1':['a','b'], 'p2':['c'], 'n1':[], 'n2':[]}
arms = {
    'empty': dict(p1=[],p2=[],n1=[],n2=[]),
    'selective': dict(p1=['a'],p2=[],n1=[],n2=[]),
    'broad': dict(p1=['a','b','x'],p2=['c','y','z'],n1=['x'],n2=[]),
}
expected = {
    'empty': ('0','0',None,'0',0,2,'1'),
    'selective': ('1/2','1/4','1','1/12',0,1,'1'),
    'broad': ('1','1','3/7','1/4',4,0,'1/2'),
}
keys = ('hit_rate','mean_recall','precision_returned','precision_fixed_k','irrelevant','missed_positive','negative_abstention')
for name, rows in arms.items():
    m = score(labels, rows)
    check(tuple(m[k] for k in keys) == expected[name], 'metric mismatch: '+name)
    print(json.dumps(dict(arm=name, metrics=m), sort_keys=True))
for name, bad in [('missing',dict(p1=[],p2=[],n1=[])), ('duplicate',dict(arms['empty'],p1=['a','a'])), ('overflow',dict(arms['empty'],p1=['a','b','c','d']))]:
    try: score(labels,bad)
    except ValueError as e: print(json.dumps(dict(control=name,rejected=True,error=str(e)),sort_keys=True))
    else: raise RuntimeError('accepted invalid input: '+name)
check(score({'n':[]},{'n':[]})['mean_recall'] is None,'undefined recall')
check(score({'p':['a']},{'p':['a']})['negative_abstention'] is None,'undefined abstention')
print(json.dumps(dict(result='PASS',scope='synthetic scorer checks; not retrieval or learning evaluation'),sort_keys=True))
