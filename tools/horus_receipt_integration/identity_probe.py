from collections import Counter
required=('A','B')
def gate(observed):
    a,b=Counter(required),Counter(observed)
    return dict(missing=dict(a-b),unexpected=dict(b-a),ok=a==b)
for observed,want in [(('A','B'),True),(('B','A'),True),(('A','C'),False),(('A','A'),False),(('A',),False),(('A','B','C'),False)]:
    result=gate(observed)
    print(observed,len(observed)==len(required),result)
    assert result['ok']==want
print('PASS 6/6')
