import subprocess, json, os, shutil, sys, tempfile
def g(repo,*a,check=True):
    r=subprocess.run(["git","-C",repo,*a],capture_output=True,text=True)
    if check and r.returncode: raise subprocess.CalledProcessError(r.returncode,a,r.stdout,r.stderr)
    return r
def card(lines,status):
    if lines==1: return json.dumps({"id":"x-card","status":status})+"\n"
    d={"id":"x-card","status":status}; d.update({f"f{i}":f"stable text number {i} of the card body" for i in range(10)})
    return json.dumps(d,indent=1)+"\n"
def build(kind):
    t=tempfile.mkdtemp(); g(t,"init","-q","-b","main"); g(t,"config","user.email","m@x"); g(t,"config","user.name","m")
    open(f"{t}/README","w").write("r\n"); g(t,"add","-A"); g(t,"commit","-qm","root")
    lines=1 if kind=="N" else 12
    g(t,"checkout","-qb","pr1"); os.makedirs(f"{t}/cards",exist_ok=True)
    open(f"{t}/cards/old.json","w").write(card(lines,"SOURCE_ONLY")); g(t,"add","-A"); g(t,"commit","-qm","add card")
    g(t,"checkout","-q","main"); g(t,"merge","-q","--no-ff","pr1","-m","merge pr1")
    g(t,"checkout","-qb","pr2")
    cur="cards/old.json"
    if kind in "RN":
        g(t,"mv","cards/old.json","cards/new.json"); g(t,"commit","-qm","rename only"); cur="cards/new.json"
    open(f"{t}/{cur}","w").write(card(lines,"VERIFIED_BOUNDED")); g(t,"add","-A"); g(t,"commit","-qm","promote")
    g(t,"checkout","-q","main"); g(t,"merge","-q","--no-ff","pr2","-m","merge pr2")
    return t,cur
def status(repo,c,p):
    return json.loads(g(repo,"show",f"{c}:{p}").stdout)["status"]
def old_rule(repo,cur):
    out=g(repo,"log","--first-parent","--follow","--name-status","--format=C %H","--",cur).stdout.split("\n")
    blocks=[]; 
    for l in out:
        if l.startswith("C "): blocks.append([l[2:],None])
        elif l.strip() and blocks: blocks[-1][1]=l.split("\t")[-1]
    c,name=blocks[-1]; skips=0
    try: s=status(repo,c,name)
    except (subprocess.CalledProcessError,json.JSONDecodeError): skips+=1; s=None
    kp=0
    for cc,_ in blocks:
        try: status(repo,cc,cur)
        except (subprocess.CalledProcessError,json.JSONDecodeError): kp+=1
    return [g(repo,"log","-1","--format=%s",b[0]).stdout.strip() for b in blocks], s, skips, kp
def id_map(repo):
    for c in g(repo,"rev-list","--first-parent","--reverse","main").stdout.split():
        for p in g(repo,"ls-tree","--name-only",c,"cards/").stdout.split():
            try:
                d=json.loads(g(repo,"show",f"{c}:{p}").stdout)
                if d.get("id")=="x-card": return d["status"]
            except Exception: pass
for kind in "RND":
    t,cur=build(kind)
    ns=g(t,"diff","-M","--name-status","HEAD^1","HEAD").stdout.strip().replace("\n"," ; ")
    curst=status(t,"HEAD",cur)
    lst,land,skips,kp=old_rule(t,cur)
    im=id_map(t)
    pr=lambda s:int(s=="SOURCE_ONLY" and curst=="VERIFIED_BOUNDED")
    print(f"{kind}: first-parent name-status [{ns}] | follow-list {lst} | old_rule landing={land} promoted={pr(land)} skips={skips} | known-positive (current path at each listed commit) failed_reads={kp} | id_map landing={im} promoted={pr(im)}")
    shutil.rmtree(t)
print(subprocess.run(["git","--version"],capture_output=True,text=True).stdout.strip(), sys.version.split()[0])
