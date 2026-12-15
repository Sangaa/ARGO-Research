"""Selected mixed-corpus retrieval, not a blind relevance or learning test."""
import hashlib, importlib.util, json, sys, tempfile, zipfile
from pathlib import Path

TARGET = 'equivalent-projection-is-not-consumed-byte-identity-20261215'
QUERIES = [
    ('natural_en', 'The output looks right but did we really use the original file?', TARGET),
    ('natural_ar', 'النتيجة طلعت صح بس ممكن يكون البرنامج اشتغل على نسخة تانية', TARGET),
    ('mechanism_en', 'snapshot identity semantic equivalence consumed bytes', TARGET),
    ('mechanism_ar', 'تحقق من نفس البيانات المستخدمة البصمة تغير المعنى', TARGET),
    ('other_task', 'scheduled conversation task runs without demonstrated work', 'scheduled-chat-session-without-work-evidence-20261201'),
    ('unrelated', 'orchid pollination hummingbirds', None),
]
def require(ok, msg):
    if not ok: raise RuntimeError(msg)
def blob(raw): return hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()
def main(package, new_card):
    with zipfile.ZipFile(package) as z:
        raw=z.read('portable/library-runtime-r01.json')
    require(blob(raw)=='15362a18da2c425d3e92cda83ca51d16c5aea8d9','runtime pin')
    files={x['path']:x for x in json.loads(raw)['files']}
    engine=files['tools/search.py']; selected=files['portable/session-experience-selected-r01.json']
    for x in (engine,selected): require(blob(x['source'].encode())==x['blob'],'member pin')
    require(engine['blob']=='6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a','engine pin')
    require(selected['blob']=='e7514c4617d4494039af87cd8a0d1c19228dfe77','corpus pin')
    cards=json.loads(selected['source'])['cards']; require(len(cards)==8,'scope')
    data=new_card.read_bytes(); require(blob(data)=='89229d257b53135d606a94ce9cac7cf7d454cf20','new card pin')
    require(json.loads(data)['id']==TARGET,'target identity')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); (root/'cards').mkdir(); eng=root/'search.py'; eng.write_bytes(engine['source'].encode())
        for c in cards:
            b=c['source'].encode(); require(blob(b)==c['blob'],'card pin'); (root/c['path']).write_bytes(b)
        p=root/'cards'/(TARGET+'.json'); p.write_bytes(data)
        spec=importlib.util.spec_from_file_location('pinned_search',eng); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        for scope in ('mixed9','target_removed8'):
            if scope=='target_removed8': p.unlink()
            for name,query,expected in QUERIES:
                hits=mod.search(query,root=root,limit=3,with_concepts=True)
                rows=[{'id':c['id'],'score':s,'matched':m} for s,c,m in hits]
                rank=next((i+1 for i,x in enumerate(rows) if x['id']==expected),None)
                print(json.dumps({'scope':scope,'case':name,'query':query,'designated_target':expected,'rank':rank,'hits':rows},sort_keys=True,ensure_ascii=False))
        print(json.dumps({'result':'PASS','scope':'eight frozen selected cards plus one newer pinned card; target removal control','query_author':'same researcher; not blind','semantic_relevance_adjudicated':False,'independent_chat':False},sort_keys=True))
if __name__=='__main__': main(Path(sys.argv[1]),Path(sys.argv[2]))
