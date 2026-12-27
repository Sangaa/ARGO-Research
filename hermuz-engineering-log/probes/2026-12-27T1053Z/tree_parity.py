import sys,subprocess,pathlib; sys.path.insert(0,sys.argv[1]); import hardcoded_clone_path as h
root=pathlib.Path(sys.argv[2]); tot=0
for p in subprocess.run(["git","ls-files","*.py","*.sh"],cwd=root,capture_output=True,text=True).stdout.split():
    try: t=(root/p).read_text()
    except Exception: continue
    for n,l in h.flagged(p,t): tot+=1; print(p,n,l[:100])
print("TOTAL",tot)
