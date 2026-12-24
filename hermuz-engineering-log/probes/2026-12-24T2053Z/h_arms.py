import subprocess,sys
from pathlib import Path
root=Path(sys.argv[1]); lib=sys.argv[2]; f=root/'experience-r05-e9/relevance-measure/measure.py'; src=f.read_text()
arms={'control':('',''),
'H1 reader-author filter off':('\n              and not re.search(r"\\b%s\\b" % READER, authors[c])]',']'),
'H2 selfref filter off':(' and not R.SELFREF_RE.search(low[c].lower())',''),
'H3 own-tool filter off':('usable = [c for c in strong if c not in owned and','usable = [c for c in strong if'),
'H4 hash order off':('            cards.sort(key=lambda kc: hashlib','            0 and cards.sort(key=lambda kc: hashlib'),
'H5 mask CONFIRMED_BOUNDED alt off':('|CONFIRMED_BOUNDED',''),
'H6 own-tool controls uncapped':('controls < MAX_CONTROLS','True'),
}
for n,(a,b) in arms.items():
    if n!='control': assert src.count(a)==1,(n,src.count(a))
    f.write_text(src.replace(a,b) if a else src)
    p=subprocess.run([sys.executable,'-I','-B',str(f.parent/'test_measure.py'),'--library',lib],capture_output=True,text=True)
    print(n,'| exit',p.returncode,[l[5:70] for l in p.stdout.splitlines() if l.startswith('FAIL')],p.stderr.strip().splitlines()[-1:])
f.write_text(src)
