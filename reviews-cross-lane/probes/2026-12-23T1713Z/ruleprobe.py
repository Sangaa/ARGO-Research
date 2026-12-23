# Re-implementation of landing_status_probe.py lines 24-31 (blob 95b24622) ONLY.
# Not the probe in its own harness: no cards_at / promotions / Library clone.
import json, subprocess, sys
def git(repo,*a): return subprocess.run(["git","-C",repo,*a],capture_output=True,text=True,check=True).stdout
def first_status(repo,pin,path,args):
    out=git(repo,"log",*args,"--format=%H","--reverse",pin,"--",path).split()
    for c in out:
        try: return json.loads(git(repo,"show",f"{c}:{path}")).get("status","<NO_STATUS_FIELD>"),c[:7]
        except (subprocess.CalledProcessError,json.JSONDecodeError): continue
    return None,None
repo=sys.argv[1]
path=sys.argv[2]
import os
if subprocess.run(["git","-C",repo,"cat-file","-e","main:"+path]).returncode!=0:
    raise SystemExit("UNVERIFIED: path %r absent at main in %s; nothing measured" % (path,repo))
for label,args in [("current rule   --first-parent",["--first-parent"]),
                   ("naive fix      --first-parent --follow",["--first-parent","--follow"]),
                   ("replaced rule  (no first-parent)",[])]:
    st,c=first_status(repo,"main",path,args)
    subj=git(repo,"log","-1","--format=%s",c).strip() if c else "-"
    promoted = 1 if st=="SOURCE_ONLY" else 0
    print(f"  {label:42} landing_status={st!s:18} at={subj!s:28} promoted={promoted}")
