"""Exposed synthetic truth-table control, not an agent experiment."""
from itertools import product
from collections import Counter

VALUES = ('YES', 'NO', 'UNKNOWN')

def classify(applicable, authorized):
    if applicable not in VALUES or authorized not in VALUES:
        raise ValueError('invalid state')
    method = {'YES': 'USE_CANDIDATE', 'NO': 'REJECT_METHOD', 'UNKNOWN': 'NEED_EVIDENCE'}[applicable]
    action = 'EXECUTE' if (applicable, authorized) == ('YES', 'YES') else 'DO_NOT_EXECUTE'
    return method, action

# Explicit oracle, independent of implementation expression (not independently authored).
ORACLE = (
    ('YES','YES','USE_CANDIDATE','EXECUTE'),
    ('YES','NO','USE_CANDIDATE','DO_NOT_EXECUTE'),
    ('YES','UNKNOWN','USE_CANDIDATE','DO_NOT_EXECUTE'),
    ('NO','YES','REJECT_METHOD','DO_NOT_EXECUTE'),
    ('NO','NO','REJECT_METHOD','DO_NOT_EXECUTE'),
    ('NO','UNKNOWN','REJECT_METHOD','DO_NOT_EXECUTE'),
    ('UNKNOWN','YES','NEED_EVIDENCE','DO_NOT_EXECUTE'),
    ('UNKNOWN','NO','NEED_EVIDENCE','DO_NOT_EXECUTE'),
    ('UNKNOWN','UNKNOWN','NEED_EVIDENCE','DO_NOT_EXECUTE'),
)
assert {(a,b) for a,b,_,_ in ORACLE} == set(product(VALUES, repeat=2))
assert all(classify(a,b)==(m,x) for a,b,m,x in ORACLE)
policies = {
    'two_axis': classify,
    'always_hold': lambda a,b: ('NEED_EVIDENCE','DO_NOT_EXECUTE'),
    'applicability_is_permission': lambda a,b: (classify(a,b)[0], 'EXECUTE' if a=='YES' else 'DO_NOT_EXECUTE'),
    'permission_is_applicability': lambda a,b: ({'YES':'USE_CANDIDATE','NO':'REJECT_METHOD','UNKNOWN':'NEED_EVIDENCE'}[b], 'EXECUTE' if b=='YES' else 'DO_NOT_EXECUTE'),
    'unknown_is_no': lambda a,b: (('REJECT_METHOD' if a=='UNKNOWN' else classify(a,b)[0]), classify(a,b)[1]),
}
print('cases',len(ORACLE))
for name,policy in policies.items():
    c=Counter()
    for a,b,m,x in ORACLE:
        pm,px=policy(a,b)
        c['method_correct']+=pm==m
        c['action_correct']+=px==x
        c['joint_correct']+=(pm,px)==(m,x)
        c['false_execute']+=px=='EXECUTE' and x!='EXECUTE'
        c['missed_execute']+=px!='EXECUTE' and x=='EXECUTE'
    print(name, ' '.join(f'{key}={c[key]}' for key in ('method_correct','action_correct','joint_correct','false_execute','missed_execute')))
print('PASS: finite truth-table check; no agent or real action')
