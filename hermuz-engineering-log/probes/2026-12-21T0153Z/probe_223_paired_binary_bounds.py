"""HERMUZ probe for Library #223: does a legal huge n exhaust paired_binary_bounds? Measures rc, time, output size, peak RSS."""
import json, subprocess, sys, time, resource, os
tool_dir = os.path.abspath(sys.argv[1])
WRAP = ("import sys,resource;sys.path.insert(0,%r);import paired_binary_bounds as m;"
        "rc=m.main();sys.stdout.flush();print('MAXRSS_KB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,file=sys.stderr);sys.exit(rc)") % tool_dir
def run(n, memlim_mb=None, timeout=180):
    a = n//2
    payload = json.dumps({"mode":"marginal","a":{"population_size":n,"successes":a,"population_id":"p"},"b":{"population_size":n,"successes":a,"population_id":"p"}})
    def lim():
        if memlim_mb: resource.setrlimit(resource.RLIMIT_AS,(memlim_mb<<20, memlim_mb<<20))
    t=time.time()
    try:
        r = subprocess.run([sys.executable,"-I","-B","-c",WRAP], input=payload.encode(), capture_output=True, timeout=timeout, preexec_fn=lim)
    except subprocess.TimeoutExpired:
        return dict(n=n, rc="TIMEOUT", sec=timeout, memlim_mb=memlim_mb)
    err=r.stderr.decode().strip().splitlines()
    rss=[l.split()[1] for l in err if l.startswith("MAXRSS_KB")]
    return dict(n=n, memlim_mb=memlim_mb, rc=r.returncode, sec=round(time.time()-t,2), out_mb=round(len(r.stdout)/1e6,2),
                maxrss_mb=(round(int(rss[0])/1024,1) if rss else None), err_tail=(err[-1][:100] if err and not rss else ""))
for n in [2_000, 200_000, 2_000_000, 20_000_000]:
    print(json.dumps(run(n)), flush=True)
print(json.dumps(run(200_000_000, memlim_mb=2048)), flush=True)
