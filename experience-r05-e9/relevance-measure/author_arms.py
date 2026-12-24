"""Single-edit arms on measure.py: each must turn test_measure.py red, and the control must stay green.
usage: python3 -I -B author_arms.py <throwaway copy of this repo> <ARGO-Library clone holding LIB_SHA>
"""
import subprocess,sys
from pathlib import Path
root=Path(sys.argv[1]); lib=sys.argv[2]; f=root/'experience-r05-e9/relevance-measure/measure.py'; src=f.read_text()
arms={'control':('',''),
'need5->4':('NEED = 5 ','NEED = 4 '),
'mask off':('return MASK_RE.sub("[masked]", text)','return text'),
'show verifier':('"correction", "transfer")','"correction", "transfer", "verifier")'),
'accept check off':('if a.mode == "build" and not','if False and not'),
'follow-ups in':('tool.startswith("↳") or ',''),
'used rows in':('tool.startswith(USED) or ',''),
's ignores engine choice':('for q in key if q["engine_selected_e1"])','for q in key)'),
'coverage check off':('if sorted(words) != sorted(labels) or any','if any'),
'swap e n':('(("B_ELIGIBILITY", n), ("C_WINDOW", e))','(("B_ELIGIBILITY", e), ("C_WINDOW", n))')}
for n,(a,b) in arms.items():
    assert n=='control' or src.count(a)==1,(n,src.count(a))
    f.write_text(src.replace(a,b) if a else src)
    p=subprocess.run([sys.executable,'-I','-B',str(f.parent/'test_measure.py'),'--library',lib],capture_output=True,text=True)
    print(n,'exit',p.returncode,[l[5:60] for l in p.stdout.splitlines() if l.startswith('FAIL')],p.stderr.strip().splitlines()[-1:])
