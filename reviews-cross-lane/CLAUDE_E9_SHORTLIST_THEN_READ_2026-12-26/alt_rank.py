"""Ranks of the cards WASL read as RELEVANT, under two other text rankings. No card id is printed. Needs scikit-learn."""
import json,subprocess,glob,os,statistics as st
from sklearn.feature_extraction.text import TfidfVectorizer
import sys
R,LIB=sys.argv[1],sys.argv[2]  # Research clone, directory with the cards of Library f197f809
def show(p): return subprocess.run(['git','-C',R,'show','d6a0eb00:experience-r05-e9/'+p],capture_output=True,text=True,check=True).stdout
def txt(o):
    if isinstance(o,str): return o
    if isinstance(o,dict): return ' '.join(txt(v) for v in o.values())
    if isinstance(o,list): return ' '.join(txt(v) for v in o)
    return ''
ids=[];full=[]
for f in sorted(glob.glob(LIB+'/cards/*.json')):
    d=json.load(open(f)); ids.append(d.get('id') or os.path.basename(f)[:-5]); full.append(txt(d))
print(len(ids))
V={'word tf-idf':TfidfVectorizer(sublinear_tf=True,token_pattern=r'(?u)\b\w\w+\b'),'char 3-5 tf-idf':TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True,min_df=2)}
M={k:(v,v.fit_transform(full)) for k,v in V.items()}
for m in ('relevance-measure','relevance-measure-2'):
    key=json.loads(show(m+'/packet/key.json')); w=dict(l.split()[:2] for l in show(m+'/packet/words.txt').splitlines() if l.strip())
    print('==',m)
    for q in key:
        text=q.get('query') or q['case']['question']
        for slot,c in q['cards'].items():
            if w[slot]!='RELEVANT' : continue
            out=[]
            for k,(v,X) in M.items():
                s=(X@v.transform([text]).T).toarray().ravel(); i=ids.index(c['id']); out.append(f"{k}: rank {int((s>s[i]).sum())+1}")
            print(slot,c['kind'],'|',' | '.join(out))
