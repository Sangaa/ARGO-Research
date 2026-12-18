#!/usr/bin/env python3
"""HERMUZ probe: real-process concurrency and kill tests for tools/session_checkpoint_store.py.

Protocol frozen before running: PROTOCOL_FROZEN.md (same directory).
Usage: python3 -I -B checkpoint_store_concurrency_probe.py --repo <ARGO-Research checkout> --out <json>
Every experiment and control runs on a private copy of tools/ in a fresh temp dir.
SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN.
"""
import argparse, json, os, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path

PY = [sys.executable, "-I", "-B"]
STORE_FILE = "session_checkpoint_store.py"

GATE_RUN = r'''
import os, runpy, sys, time
gate, tools = sys.argv[1], sys.argv[2]
while not os.path.exists(gate):
    time.sleep(0.0005)
sys.argv = [os.path.join(tools, "session_checkpoint_store.py")] + sys.argv[3:]
sys.path.insert(0, tools)
runpy.run_path(sys.argv[0], run_name="__main__")
'''

READER = r'''
import json, os, sys, time
tools, store, key, stop, out = sys.argv[1:6]
sys.path.insert(0, tools)
import session_checkpoint_store as s
c = {"missing": 0, "ok": 0, "torn": 0, "other": 0}
examples = []
while not os.path.exists(stop):
    try:
        s.load(store, key); c["ok"] += 1
    except (ValueError, KeyError, TypeError, OSError) as e:
        m = str(e)
        if "missing or not regular" in m or isinstance(e, FileNotFoundError):
            c["missing"] += 1
        elif "digest mismatch" in m or isinstance(e, json.JSONDecodeError) or "invalid checkpoint record" in m:
            c["torn"] += 1
            if len(examples) < 3: examples.append(m[:120])
        else:
            c["other"] += 1
            if len(examples) < 3: examples.append(m[:120])
json.dump({"counts": c, "examples": examples}, open(out, "w"))
'''

KILL_WRAP = r'''
import os, runpy, sys, time
tools, marker = sys.argv[1], sys.argv[2]
real_link = os.link
def slow_link(a, b, *k, **kw):
    open(marker, "w").write("before-link")
    time.sleep(30)
    return real_link(a, b, *k, **kw)
os.link = slow_link
sys.argv = [os.path.join(tools, "session_checkpoint_store.py")] + sys.argv[3:]
sys.path.insert(0, tools)
runpy.run_path(sys.argv[0], run_name="__main__")
'''

MUTANTS = {
    "C1_inplace_torn_write": (
        "        try:\n            os.link(temp, dest)\n",
        "        import time as _t\n        _d = canonical(record) + b\"\\n\"\n"
        "        with open(dest, \"wb\") as _g:\n            _g.write(_d[:len(_d)//2]); _g.flush(); _t.sleep(0.02); _g.write(_d[len(_d)//2:])\n"
        "        try:\n            pass\n"),
    "C2_no_file_exists_branch": (
        "        except FileExistsError:\n            require(read(store, key) == record, \"existing record mismatch\")\n",
        "        except ZeroDivisionError:\n            pass\n"),
    "C3_publish_before_pause": (
        "        try:\n            os.link(temp, dest)\n",
        "        dest.write_bytes(temp.read_bytes())\n        try:\n            os.link(temp, dest)\n"),
}


def work_tools(repo, tmp, mutant=None):
    t = Path(tmp) / "tools"
    shutil.copytree(Path(repo) / "tools", t, ignore=shutil.ignore_patterns("__pycache__"))
    if mutant:
        old, new = MUTANTS[mutant]
        src = (t / STORE_FILE).read_text()
        assert src.count(old) == 1, ("mutant anchor not unique/absent", mutant)
        (t / STORE_FILE).write_text(src.replace(old, new))
    return t


def ledgers(repo):
    base = json.loads((Path(repo) / "tools/session-cycle-example.json").read_text())
    parent = dict(base, events=[])
    children = [dict(base, events=[{"seq": 0, "kind": "attempt", "id": f"x{i}", "task": "A",
                                     "condition": "head-1", "method": "git"}]) for i in range(8)]
    return base, parent, children


def write(tmp, name, obj):
    p = Path(tmp) / name
    p.write_text(json.dumps(obj))
    return str(p)


def race(tools, tmp, store, args_list):
    gate = Path(tmp) / "gate"
    procs = [subprocess.Popen(PY + ["-c", GATE_RUN, str(gate), str(tools), "--store", store] + a,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) for a in args_list]
    time.sleep(0.4)
    gate.write_text("go")
    res = []
    for p in procs:
        o, e = p.communicate(timeout=120)
        try:
            j = json.loads(o)
        except Exception:
            j = {"raw": o.decode()[:200], "stderr": e.decode()[-200:]}
        res.append((p.returncode, j))
    gate.unlink()
    return res


def store_state(store):
    names = os.listdir(store) if os.path.isdir(store) else []
    return {"records": sorted(n for n in names if n.endswith(".json") and not n.startswith(".")),
            "pending": sorted(n for n in names if n.startswith(".pending-"))}


def e1(repo, mutant=None, rounds=5, n=16):
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        tools = work_tools(repo, tmp, mutant)
        base, _, _ = ledgers(repo)
        lp = write(tmp, "base.json", base)
        for r in range(rounds):
            store = str(Path(tmp) / f"store{r}")
            res = race(tools, tmp, store, [["save", lp]] * n)
            st = store_state(store)
            out.append({"exits": sorted(c for c, _ in res),
                        "keys": sorted({j.get("checkpoint") for c, j in res if c == 0}),
                        "errors": sorted({j.get("error", "")[:80] for c, j in res if c != 0}),
                        "n_records": len(st["records"]), "n_pending": len(st["pending"])})
    ok = all(set(x["exits"]) == {0} and len(x["keys"]) == 1 and x["n_records"] == 1 and x["n_pending"] == 0 for x in out)
    return {"pass": ok, "rounds": out}


def e2(repo):
    with tempfile.TemporaryDirectory() as tmp:
        tools = work_tools(repo, tmp)
        _, parent, children = ledgers(repo)
        store = str(Path(tmp) / "store")
        pp = write(tmp, "parent.json", parent)
        r = subprocess.run(PY + [str(tools / STORE_FILE), "--store", store, "save", pp], capture_output=True)
        pkey = json.loads(r.stdout)["checkpoint"]
        cps = [write(tmp, f"c{i}.json", c) for i, c in enumerate(children)]
        res = race(tools, tmp, store, [["save", c, "--parent", pkey] for c in cps])
        st = store_state(store)
        loaded = [subprocess.run(PY + [str(tools / STORE_FILE), "--store", store, "load", j["checkpoint"]],
                                 capture_output=True).returncode for c, j in res if c == 0]
    return {"exits": [c for c, _ in res], "children_stored": len(st["records"]) - 1,
            "children_loadable_exit0": loaded.count(0), "parent": pkey,
            "silent_forks_of_one_parent": len({j.get("checkpoint") for c, j in res if c == 0}),
            "pass_as_designed": all(c == 0 for c, _ in res) and len(st["records"]) == 9}


def e3(repo, mutant=None, rounds=5, n=16, readers=4):
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        tools = work_tools(repo, tmp, mutant)
        base, _, _ = ledgers(repo)
        lp = write(tmp, "base.json", base)
        # key is content-defined; compute it from a throwaway store
        r = subprocess.run(PY + [str(tools / STORE_FILE), "--store", str(Path(tmp) / "k"), "save", lp], capture_output=True)
        key = json.loads(r.stdout)["checkpoint"]
        for rd in range(rounds):
            store = str(Path(tmp) / f"store{rd}")
            os.makedirs(store)
            stop = Path(tmp) / "stop"
            rs = [subprocess.Popen(PY + ["-c", READER, str(tools), store, key, str(stop), str(Path(tmp) / f"r{i}.json")])
                  for i in range(readers)]
            res = race(tools, tmp, store, [["save", lp]] * n)
            time.sleep(0.2)
            stop.write_text("x")
            for p in rs: p.wait(timeout=60)
            stop.unlink()
            tot = {"missing": 0, "ok": 0, "torn": 0, "other": 0}; ex = []
            for i in range(readers):
                j = json.load(open(Path(tmp) / f"r{i}.json"))
                for k in tot: tot[k] += j["counts"][k]
                ex += j["examples"]
            out.append({"reads": tot, "examples": ex[:3], "writer_exits": sorted(set(c for c, _ in res))})
    return {"pass": all(x["reads"]["torn"] == 0 and x["reads"]["other"] == 0 for x in out), "rounds": out}


def e4(repo, mutant=None):
    with tempfile.TemporaryDirectory() as tmp:
        tools = work_tools(repo, tmp, mutant)
        base, _, _ = ledgers(repo)
        lp = write(tmp, "base.json", base)
        store = str(Path(tmp) / "store")
        marker = Path(tmp) / "marker"
        p = subprocess.Popen(PY + ["-c", KILL_WRAP, str(tools), str(marker), "--store", store, "save", lp],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        t0 = time.time()
        while not marker.exists():
            if time.time() - t0 > 30 or p.poll() is not None:
                break
            time.sleep(0.01)
        reached = marker.exists()
        p.send_signal(signal.SIGKILL); p.wait()
        after_kill = store_state(store)
        r = subprocess.run(PY + [str(tools / STORE_FILE), "--store", store, "save", lp], capture_output=True)
        after_resave = store_state(store)
    return {"reached_before_link": reached, "kill_returncode": p.returncode,
            "after_kill": {"n_records": len(after_kill["records"]), "n_pending": len(after_kill["pending"])},
            "resave_exit": r.returncode,
            "after_resave": {"n_records": len(after_resave["records"]), "n_pending": len(after_resave["pending"])},
            "pass": reached and len(after_kill["records"]) == 0 and r.returncode == 0}


def main():
    a = argparse.ArgumentParser(); a.add_argument("--repo", required=True); a.add_argument("--out", required=True)
    a = a.parse_args()
    res = {"E1_same_ledger_race": e1(a.repo), "E2_forks_one_parent": e2(a.repo),
           "E3_readers_during_race": e3(a.repo), "E4_sigkill_before_link": e4(a.repo),
           "C1_inplace_torn_write_vs_E3": e3(a.repo, "C1_inplace_torn_write"),
           "C2_no_file_exists_branch_vs_E1": e1(a.repo, "C2_no_file_exists_branch"),
           "C3_publish_before_pause_vs_E4": e4(a.repo, "C3_publish_before_pause")}
    summary = {
        "E1": res["E1_same_ledger_race"]["pass"], "E2_as_designed": res["E2_forks_one_parent"]["pass_as_designed"],
        "E3": res["E3_readers_during_race"]["pass"], "E4": res["E4_sigkill_before_link"]["pass"],
        "C1_red": not res["C1_inplace_torn_write_vs_E3"]["pass"],
        "C2_red": not res["C2_no_file_exists_branch_vs_E1"]["pass"],
        "C3_red": not res["C3_publish_before_pause_vs_E4"]["pass"]}
    res["summary"] = summary
    Path(a.out).write_text(json.dumps(res, indent=1, sort_keys=True))
    print(json.dumps(summary, sort_keys=True))
    return 0 if all(summary.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
