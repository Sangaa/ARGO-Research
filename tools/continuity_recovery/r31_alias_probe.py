"""Bounded, instrumented interleaving, not a frequency measurement."""
import hashlib,json,sqlite3,sys,tempfile,threading,fcntl
from pathlib import Path
from contextlib import closing
sys.path.insert(0,str(Path(__file__).resolve().parent))
import hermuz_r31_identity as m
from hermuz_r30 import audit
for name,sha in [('hermuz_r30.py','a219867049ac259f6d4855408bd2d4714b542a96'),('hermuz_r31.py','fb4cbff68e2deb90890d25204c76790efa0fea76'),('hermuz_r31_identity.py','bf4bc038347c9066bfad1dbc9b6a7a4c5218e50c')]:
    b=Path(__file__).with_name(name).read_bytes()
    if hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()!=sha: raise RuntimeError('source mismatch')
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def rows(p):
    with closing(sqlite3.connect(p)) as d:
        return [json.loads(x[0]) for x in d.execute('SELECT event FROM events ORDER BY n')]
# Same-witness filename: prove nonblocking lock conflict. Alias filename: same DB,
# different sidecar lock inode. No timing-dependent negative control.
with tempfile.TemporaryDirectory() as tmp:
    p,w=str(Path(tmp)/'p'),str(Path(tmp)/'w'); m.setup(p,w)
    alias=str(Path(tmp)/'alias'); Path(alias).symlink_to(w)
    need(Path(alias).samefile(w),'alias is not same DB')
    for suffix in ('.request.lock','.lock'):
        with open(w+suffix,'a') as first,open(w+suffix,'a') as same,open(alias+suffix,'a') as other:
            fcntl.flock(first,fcntl.LOCK_EX)
            try: fcntl.flock(same,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError: same_blocked=True
            else: same_blocked=False
            fcntl.flock(other,fcntl.LOCK_EX|fcntl.LOCK_NB)
            need(same_blocked and not Path(w+suffix).samefile(alias+suffix),'lock control failed')
            print(json.dumps({'lock':suffix,'same_path_blocked':same_blocked,'alias_acquired':True,'same_database':True},sort_keys=True))
    orig=m.index; ready=[threading.Event(),threading.Event()]; release=[threading.Event(),threading.Event()]; done=[threading.Event(),threading.Event()]; result={}; errors={}
    def instrumented_index(path):
        snapshot=orig(path); i=int(threading.current_thread().name)
        need(snapshot=={},'expected both callers to see empty index')
        ready[i].set(); need(release[i].wait(10),'release timeout'); return snapshot
    def worker(i,wp):
        try: result[i]=m.request(p,wp,'same','payload')
        except BaseException as e: errors[i]=repr(e)
        finally: done[i].set()
    m.index=instrumented_index
    ts=[threading.Thread(target=worker,args=(i,wp),name=str(i),daemon=True) for i,wp in enumerate((w,alias))]
    try:
        ts[0].start();need(ready[0].wait(5),'first index timeout')
        ts[1].start();need(ready[1].wait(5),'second index timeout')
        release[0].set();need(done[0].wait(5),'first completion timeout')
        release[1].set();need(done[1].wait(5),'second completion timeout')
    finally:
        for e in release:e.set()
        for t in ts:
            if t.ident is not None:t.join(5)
        m.index=orig
    need(not errors and result=={0:'APPLIED',1:'APPLIED'},str((result,errors)))
    actual=rows(p); valid=audit(p,w); retry=m.request(p,w,'same','payload')
    need(actual==[['same','payload']]*2 and valid and retry=='UNKNOWN','unexpected durable effect')
    print(json.dumps({'case':'alias_interleaving','results':result,'rows':actual,'chain_audit':valid,'subsequent_retry':retry,'instrumentation':'index return paused; no returned value changed'},sort_keys=True))
# Positive control: canonical path used by both ordinary uninstrumented requests.
with tempfile.TemporaryDirectory() as tmp:
    p,w=str(Path(tmp)/'p'),str(Path(tmp)/'w'); m.setup(p,w)
    first=m.request(p,w,'same','payload');second=m.request(p,w,'same','payload')
    need((first,second,rows(p),audit(p,w))==('APPLIED','ALREADY_APPLIED',[['same','payload']],True),'control failed')
    print(json.dumps({'case':'same_path_control','results':[first,second],'rows':rows(p),'chain_audit':audit(p,w)},sort_keys=True))
