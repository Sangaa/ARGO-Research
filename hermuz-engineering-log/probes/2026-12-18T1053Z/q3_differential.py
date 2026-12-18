#!/usr/bin/env python3
"""Q3 differential on REACHING inputs: original vs part-removed mutant, run in separate temp copies.
Mutant text comes from CLAUDE's guard_part_arms.without() (same splice the tool measured).
HERMUZ, 2026-12-18. Usage: q3_differential.py <repo>"""
import ast, json, shutil, subprocess, sys, tempfile, copy
from pathlib import Path
repo = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(repo/"tools")); import guard_part_arms as gpa

def mutant(name, line, part_src):
    f = repo/"tools"/(name+".py"); src = f.read_text()
    for g in gpa.guards(ast.parse(src)):
        if g.lineno == line:
            for v in g.values:
                if ast.get_source_segment(src, v) == part_src:
                    m = gpa.without(src, g, v); assert m and m != src; return m
    raise SystemExit("part not found")

def run(name, text, args, stdin=None):
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(repo/"tools", Path(d)/"tools", ignore=shutil.ignore_patterns("__pycache__"))
        if text is not None: (Path(d)/"tools"/(name+".py")).write_text(text)
        p = subprocess.run([sys.executable, "-I", "-B", str(Path(d)/"tools"/(name+".py"))]+args,
                           capture_output=True, text=True, input=stdin)
        return p.returncode, p.stdout

# --- cycle_guard:103, part `event["id"] in ids`: a second attempt REUSES attempt id a1 with a new method
ex = json.loads((repo/"tools"/"session-cycle-example.json").read_text())
ev = ex["events"][:2] + [
  {"seq":2,"kind":"attempt","id":"a1","task":"A","condition":"head-1","method":"api"},
  {"seq":3,"kind":"outcome","attempt":"a1","result":"BLOCKED","evidence":{"origin":"synthetic_fixture","ref":"failure-a1-api"},
   "owner":"integrator","resume_when":"api restored"},
  {"seq":4,"kind":"report","completed_attempts":[]}]
ex["events"] = ev
inp = Path(tempfile.mkdtemp())/"reuse_id.json"; inp.write_text(json.dumps(ex))
m = mutant("session_cycle_guard", 103, 'event["id"] in ids')
for label, text in (("original", None), ("mutant  ", m)):
    rc, out = run("session_cycle_guard", text, [str(inp)])
    try: o = json.loads(out); s = (o.get("status"), o.get("violations"), o.get("next_decision") or o.get("decision"))
    except Exception: s = out[:300]
    print(f"cycle_guard:103 {label} rc={rc} {s}")

# --- recovery_route:88, part `row["state"] != "READY"`: fresh B is not READY, is disjoint, has no prior outcome
import hashlib
def ev_(r): return {"origin":"synthetic","ref":r}
def task(tid, res, state="READY"):
    return {"id":tid,"state":state,"condition":"h1","methods":(["api"] if state=="READY" else []),"evidence":ev_(tid),"resources":[res],"depends_on":[]}
def ledger(cid, tasks, events=()):
    return {"cycle_id":cid,"inventory_complete":True,"inventory_evidence":ev_(cid),"history_complete":True,
            "history_evidence":ev_("history"),"prior_attempts":[],"tasks":tasks,"events":list(events)}
for st in ("WAITING", "DONE", "PROGRESS", "BLOCKED"):
    old = ledger("old", [task("A","repo-A"), task("B","repo-B")],
                 [{"seq":0,"kind":"attempt","id":"a","task":"A","condition":"h1","method":"api"}])
    fresh = ledger("new", [task("A","repo-A"), task("B","repo-B", st)])
    dg = hashlib.sha256(json.dumps(old, sort_keys=True, ensure_ascii=False, separators=(",",":")).encode()).hexdigest()
    f = Path(tempfile.mkdtemp())/f"route_{st}.json"; f.write_text(json.dumps(dict(checkpoint=old, fresh=fresh, checkpoint_digest=dg)))
    m = mutant("session_recovery_route", 88, 'row["state"] != "READY"')
    for label, text in (("original", None), ("mutant  ", m)):
        rc, out = run("session_recovery_route", text, [str(f)])
        try: o = json.loads(out); s = (o.get("status"), [c["task"] for c in o.get("independent_candidates", [])], o.get("error"))
        except Exception: s = out[:300]
        print(f"recovery_route:88 fresh-B={st:8} {label} rc={rc} {s}")
