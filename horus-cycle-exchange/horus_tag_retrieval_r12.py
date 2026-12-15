"""Development pilot: same pinned engine, disposable tag overlays, no live edits."""
import json, hashlib, tempfile, zipfile, sys, importlib.util
from pathlib import Path

def blob(b): return hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
def check(x,msg):
    if not x: raise RuntimeError(msg)
# Labels and tags authored by the same researcher; NOT held-out evaluation.
TAGS={
'author-owned-closure-through-cross-seat-reuse-20261214':['مراجعة خلصت والدمج متوقف','فروع جاهزة لم تدمج','merge reviewed branch','إغلاق طلب الدمج'],
'bind-protection-evidence-to-target-repository-20261203':['صلاحيات الدمج في مستودع مختلف','قواعد حماية فرع مستودع آخر','repository-specific branch protection','merge gate target repository'],
'bind-scheduled-execution-to-work-capable-session-20261201':['مجدولة تعمل في جلسة بدون أدوات','جلسة محادثة لا تنفذ أوامر','scheduled task execution environment','جدولة جلسة تنفيذية'],
'handoff-readback-is-not-behavioral-transfer-20261128':['قرأ الخبرة ولم يطبقها','استلام الخبرة بدون تغيير القرار','acknowledgment without behavior change','تطبيق الخبرة في قرار جديد'],
'reported-run-is-not-execution-evidence-until-observed-20261129':['بيقول شغلت الاختبار من غير مخرجات','تقرير تشغيل بدون دليل تنفيذ','reported test without actual output','إثبات تنفيذ الأمر'],
'research-route-checkpoint-precision-20261127-r04':['رابط البحث في الفهرس غلط','وقت التقرير غير موثق','research index broken link','checkpoint timestamp precision'],
'scheduled-chat-session-without-work-evidence-20261201':['المهمة المجدولة ردت كلام من غير شغل','المجدولة اشتغلت بدون أثر تنفيذ','scheduled chat no demonstrated work','دليل تنفيذ مهمة مجدولة'],
'unactivated-learning-program-is-not-outcome-evidence-20261128':['برنامج التعلم لم يبدأ','تجربة تعلم بدون قياس نتيجة','learning plan without measured outcomes','تقييم تعلم قبل بدء التجربة'],
}
ids=list(TAGS)
# Manually assigned relevance is provisional; multiple relevant cards allowed.
CASES=[('الدمج واقف رغم أن مراجعة الفرع خلصت',[0]),('هل قواعد حماية فرع مستودع آخر تنطبق هنا',[1]),('المجدولة بترد كلام من غير شغل فعلي',[2,6]),('جلسة محادثة مجدولة لا تنفذ أوامر',[2,6]),('قرأ الخبرة لكن القرار لم يتغير',[3]),('بيقول شغلت الاختبار بس مفيش مخرجات',[4]),('رابط البحث في الفهرس مش شغال',[5]),('برنامج التعلم لم يبدأ أصلا إزاي نقيس النتيجة',[7]),('reviewed branch merge still pending',[0]),('branch protection in another repository',[1]),('acknowledgment but no behavior change',[3]),('reported test with no actual output',[4]),('research index broken link',[5]),('learning plan without measured outcomes',[7]),('نجاح اختبار',[ ]),('test results source',[ ]),('طريقة زراعة النعناع',[ ]),('سعر الذهب اليوم',[ ])]

def main(package):
    with zipfile.ZipFile(package) as z: raw=z.read('portable/library-runtime-r01.json')
    check(blob(raw)=='15362a18da2c425d3e92cda83ca51d16c5aea8d9','runtime identity')
    f={x['path']:x for x in json.loads(raw)['files']}
    eng=f['tools/search.py']; sel=f['portable/session-experience-selected-r01.json']
    check(blob(eng['source'].encode())==eng['blob']=='6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a','engine identity')
    check(blob(sel['source'].encode())==sel['blob']=='e7514c4617d4494039af87cd8a0d1c19228dfe77','corpus identity')
    cards={}
    for c in json.loads(sel['source'])['cards']:
        check(blob(c['source'].encode())==c['blob'],'card identity'); x=json.loads(c['source']); cards[x['id']]=x
    check(set(cards)==set(TAGS),'card coverage')
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); ep=root/'search.py'; ep.write_text(eng['source'],encoding='utf-8')
        spec=importlib.util.spec_from_file_location('pinned_search',ep); s=importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
        for arm in ['baseline','flat_tags']:
            sub=root/arm/'cards'; sub.mkdir(parents=True)
            for k,c in cards.items():
                x=dict(c)
                if arm=='flat_tags': x['mechanisms']=c['mechanisms']+TAGS[k]
                (sub/(k+'.json')).write_text(json.dumps(x,ensure_ascii=False),encoding='utf-8')
        # No global aliases, no fallback disguised as a confident tag result.
        def tokens(q): return s.content(s.tokens(q,('norm','article','stop')),('norm','article','stop'))
        def phrase(q,excluded=None):
            qt=tokens(q); scored=[]
            for k,ts in TAGS.items():
                if k==excluded: continue
                best=0
                for t in ts:
                    tt=tokens(t); n=len(qt & tt)
                    if n>=2 and n/len(tt)>=0.6: best=max(best,n/len(tt)+n/100)
                if best: scored.append((best,k))
            return [k for _,k in sorted(scored,key=lambda x:(-x[0],x[1]))[:3]]
        totals={a:dict(queries=0,hit=0,positive=0,irrelevant=0,returned=0,negative=0,abstained_negative=0,recall_sum=0.0) for a in ('baseline','flat_tags','phrase_tags')}
        for n,(q,relevant) in enumerate(CASES):
            wanted={ids[i] for i in relevant}
            results={a:[c['id'] for _,c in s.search(q,root=root/a,limit=3)] for a in ('baseline','flat_tags')}; results['phrase_tags']=phrase(q)
            print(json.dumps(dict(case=n,query=q,relevant=sorted(wanted),hits=results),ensure_ascii=False,sort_keys=True))
            for a,hs in results.items():
                m=totals[a]; overlap=len(wanted&set(hs)); m['queries']+=1;m['returned']+=len(hs);m['irrelevant']+=len(hs)-overlap
                if wanted: m['positive']+=1;m['hit']+=bool(overlap);m['recall_sum']+=overlap/len(wanted)
                else: m['negative']+=1;m['abstained_negative']+=not hs
        for m in totals.values():
            m['precision_returned']=round((m['returned']-m['irrelevant'])/max(1,m['returned']),4);m['mean_recall_at3']=round(m.pop('recall_sum')/m['positive'],4)
        print(json.dumps(dict(totals=totals,scope='8 pinned cards, 18 exposed development queries',independent=False),sort_keys=True))
        # Remove intended card; still return any actual matching distractor; no invention.
        q=CASES[4][0]; check(ids[3] in phrase(q),'present target missing'); hits=phrase(q,ids[3]);check(hits==[],'unexpected candidate for removed-target fixture');print(json.dumps(dict(control='remove_target',query=q,hits=hits),ensure_ascii=False))
if __name__=='__main__': main(Path(sys.argv[1]))
