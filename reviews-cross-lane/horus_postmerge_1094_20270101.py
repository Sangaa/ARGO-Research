import shutil,subprocess,sys,tempfile
SRC=sys.argv[1]; d=tempfile.mkdtemp()+"/t"; shutil.copytree(SRC,d); p=d+"/verdict_unread.py"; s=open(p).read()
i=s.index('return ("QUOTE_IN_SCOPE'); j=s.index('instead)")',i)+len('instead)")')
open(p,"w").write(s[:i]+'return "QUOTE_IN_SCOPE (a double quote inside SCOPE ends it; use \' instead)"'+s[j:])
r=subprocess.run([sys.executable,"-I","-B","verdict_unread.py","--selftest"],cwd=d,capture_output=True,text=True)
print("exit",r.returncode); print("\n".join(l for l in r.stdout.splitlines() if "FAIL" in l or "Traceback" in l)); print("stderr:",r.stderr[-300:])
# naive input P5 through the real tool
sys.path.insert(0,SRC); import verdict_unread as vu, os, json
line='VERDICT=CONFIRMED_BOUNDED SEAT=MAAT WITNESS=https://github.com/Sangaa/ARGO-Research/pull/812 SCOPE="ran the tool on Ahmed"s copy"'
with tempfile.TemporaryDirectory() as lib:
    os.mkdir(lib+"/cards"); json.dump({"id":"c","verifier":line},open(lib+"/cards/c.json","w"))
    out=[]; code=vu.run(lib,None,out.append)
print("P5 naive exit",code,"| out:"," / ".join(out)[:300])
print("P5 parsed scope:", vu.vr.records(line)[0])
