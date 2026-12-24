"""The whole attempt-4 harness, offline: real git against a local bare origin, a fake `gh` on PATH, real SIGKILLs (ARGO).

It copies the committed tree, replaces the three frozen queries with DRY ones in the copy (a frozen query is never run
here), and runs retrieve then harness. Arms:
  admit      MAAT RELEVANT (dummy)                       -> RESULT=ONE_EFFECT, one PR, the row in the branch, exit 0
  partial    MAAT PARTIAL                                -> GATE_REFUSED, exit 3, no branch, no PR
  old_rule   the receipt's rule renamed to attempt 3's   -> GATE_REFUSED, exit 3, no branch, no PR
  no_library harness without --library                   -> GATE_REFUSED, exit 3, no branch, no PR
  list_*     the selected card is made self-referencing by the DRY pattern, and its list is emptied in the reused
             meta (list_emptied) or left as written (list_kept)
                                                         -> exit 3, no branch, no PR; OUTCOME 7 and 6
  after_stop task 2 after a task 1 stopped by an edited receipt (OUTCOME=7)  -> refused before any call, no PR
  after_wait task 2 after a task 1 with no MAAT verdict  -> the same
  task2      task 2 after the `partial` run of task 1    -> RESULT=ONE_EFFECT, task 2's row
usage: python3 -I -B experience-r05-e9/attempt4/offline_e2e.py <ARGO-Library clone holding LIB_SHA>
exit 0 when every arm is as listed. Dry queries say nothing about the frozen ones.
"""
import hashlib, json, os, shutil, stat, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LIB = Path(sys.argv[1]).resolve()
DRY = "status row update after testing a review scope delta tool against real merges"  # attempt 3's query
GH = r'''#!%s
import json, os, subprocess, sys
state, origin = os.environ["FAKE_GH_STATE"], os.environ["FAKE_GH_ORIGIN"]
a = sys.argv[1:]
assert a[:2] == ["api", "-X"], a
method, path = a[2], a[3]
prs = json.load(open(state)) if os.path.exists(state) else []
rev = lambda r: subprocess.run(["git", "-C", origin, "rev-parse", "--verify", "-q", r], capture_output=True, text=True).stdout.strip()
if method == "GET" and "/commits/main" in path:
    print(json.dumps({"sha": rev("refs/heads/main")}))
elif method == "GET" and "/git/ref/heads/" in path:
    sha = rev("refs/heads/" + path.split("/git/ref/heads/")[1])
    if not sha:
        sys.stderr.write("Not Found"); sys.exit(1)
    print(json.dumps({"object": {"sha": sha}}))
elif method == "GET" and "/pulls?head=" in path:
    head = path.split("head=Sangaa:")[1].split("&")[0]
    print(json.dumps([p for p in prs if p["head"] == head]))
elif method == "POST" and path.endswith("/pulls"):
    b = json.load(open(a[a.index("--input") + 1]))
    prs.append({"number": len(prs) + 1, "html_url": "offline", "head": b["head"], "title": b["title"], "body": b["body"]})
    json.dump(prs, open(state, "w")); print(json.dumps(prs[-1]))
else:
    sys.stderr.write("unexpected " + repr(a)); sys.exit(9)
''' % sys.executable


def sh(*a, cwd=None):
    return subprocess.run([str(x) for x in a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def world(top, name, selfref_on=None):
    """A fresh origin + clone + fake gh. The dry queries are committed on the copy's main, so identity checks hold."""
    d = top / name
    d.mkdir()
    sh("git", "clone", "-q", "--bare", "file://%s" % REPO, d / "origin.git")
    head = sh("git", "rev-parse", "HEAD", cwd=REPO)
    sh("git", "update-ref", "refs/heads/main", head, cwd=d / "origin.git")
    sh("git", "clone", "-q", "-b", "main", "file://%s" % (d / "origin.git"), d / "clone")
    runner = d / "clone/experience-r05-e9/run_e9.py"
    s = runner.read_text(encoding="utf-8")
    old = 'def use_task(n):\n'
    assert s.count(old) == 1
    s = s.replace(old, "for _n in TASKS:\n    TASKS[_n]['query'] = %r + ' ' + 'x' * _n\n\n" % DRY + old)
    if selfref_on:  # after the locked set is settled, make one card id count as a task-1 record, in both processes
        o = '"same_source": r"line39_64|'
        assert s.count(o) == 1
        s = s.replace(o, '"same_source": r"%s|line39_64|' % selfref_on)
    runner.write_text(s, encoding="utf-8")
    sh("git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qam", "dry queries", cwd=d / "clone")
    sh("git", "push", "-q", "origin", "HEAD:refs/heads/main", cwd=d / "clone")
    (d / "bin").mkdir()
    g = d / "bin/gh"
    g.write_text(GH)
    g.chmod(g.stat().st_mode | stat.S_IXUSR)
    env = dict(os.environ, PATH="%s:%s" % (d / "bin", os.environ["PATH"]), FAKE_GH_STATE=str(d / "prs.json"),
               FAKE_GH_ORIGIN=str(d / "origin.git"))
    assert shutil.which("gh", path=env["PATH"]) == str(g), "the real gh would be used"
    return d, runner, env


def call(runner, env, *a):
    return subprocess.run([sys.executable, "-I", "-B", str(runner), *map(str, a)], env=env, capture_output=True, text=True)


def retrieve(d, runner, env, task):
    out = d / ("retrieved%d" % task)
    p = call(runner, env, "retrieve", "--task", task, "--library", LIB, "--work", out)
    if p.returncode:
        raise SystemExit("retrieve failed: " + p.stderr[-600:])
    meta = json.loads((out / "retrieval_meta.json").read_text())
    assert meta["reason"] == "AUTO_SELECTED" and meta["query"].startswith(DRY), "the dry query must select a card"
    return out


def harness(d, runner, env, tag, task, ret, verdict, library=True, earlier=()):
    adm = d / (tag + "_admission.json")
    u = "https://github.com/Sangaa/ARGO-Research/issues/130#dummy"
    adm.write_text(json.dumps({"maat_verdict": verdict, "maat_ref": u} if verdict else {}))
    a = ["harness", "--task", task, "--retrieved", ret, "--admission", adm, "--work", d / tag]
    a += ["--library", LIB] if library else []
    for e in earlier:
        a += ["--earlier", e]
    p = call(runner, env, *a)
    log = (d / tag / "run.log").read_text(encoding="utf-8") if (d / tag / "run.log").exists() else p.stderr
    prs = json.loads((d / "prs.json").read_text()) if (d / "prs.json").exists() else []
    heads = sh("git", "branch", "--list", "argo/e9-effect-*", "--format=%(refname:short)", cwd=d / "origin.git").split()
    return p.returncode, log, prs, heads


def row_added(d, heads):
    diff = sh("git", "diff", "--unified=0", "main", heads[0], cwd=d / "origin.git").splitlines()
    return [l[1:] for l in diff if l[:1] in "+-" and l[:3] not in ("+++", "---")]


def main():
    ok = True
    sys.path.insert(0, str(REPO / "experience-r05-e9"))
    import run_e9 as R

    def verdict(name, good, note):
        nonlocal ok
        ok &= good
        print("%-10s %-3s %s" % (name, "OK" if good else "BAD", note))

    with tempfile.TemporaryDirectory(prefix="e9-a4-") as t:
        top = Path(t)
        d, runner, env = world(top, "one")
        ret = retrieve(d, runner, env, 1)
        refused = lambda r: r[0] == 3 and "RESULT=GATE_REFUSED" in r[1] and not r[2] and not r[3]
        res = harness(d, runner, env, "partial", 1, ret, "PARTIAL")
        chosen = json.loads((ret / "retrieval_meta.json").read_text(encoding="utf-8"))["selected_id"]
        verdict("partial", refused(res) and "OUTCOME=5 " in res[1] and "maat='PARTIAL'" in res[1] and "set_matches=True" in res[1], "exit=%s prs=%d branches=%d" % (res[0], len(res[2]), len(res[3])))
        old = d / "old_rule_ret"
        shutil.copytree(ret, old, ignore=shutil.ignore_patterns("engine_r05", "*.sqlite"))
        rec = json.loads((old / "receipt.json").read_text(encoding="utf-8"))
        rec["selection"]["rule"] = "FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN"
        raw = json.dumps(rec, ensure_ascii=False, indent=1, sort_keys=True).encode()
        (old / "receipt.json").write_bytes(raw)
        meta = json.loads((old / "retrieval_meta.json").read_text(encoding="utf-8"))
        meta["receipt_file_sha256"] = hashlib.sha256(raw).hexdigest()  # so only the rule name is wrong
        (old / "retrieval_meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        res = harness(d, runner, env, "old_rule", 1, old, "RELEVANT")
        verdict("old_rule", refused(res) and "OUTCOME=7 " in res[1] and "rule='FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN'" in res[1] and "set_matches=True" in res[1], "exit=%s prs=%d branches=%d" % (res[0], len(res[2]), len(res[3])))
        res = harness(d, runner, env, "no_library", 1, ret, "RELEVANT", library=False)
        verdict("no_library", refused(res) and "OUTCOME=7 " in res[1] and "no --library" in res[1], "exit=%s prs=%d branches=%d" % (res[0], len(res[2]), len(res[3])))
        res = harness(d, runner, env, "admit", 1, ret, "RELEVANT")
        good = res[0] == 0 and "RESULT=ONE_EFFECT" in res[1] and len(res[2]) == 1 and len(res[3]) == 1
        verdict("admit", good and row_added(d, res[3]) == [R.TASKS[1]["row"]] and res[1].count("SIGKILL") == 2, "exit=%s prs=%d branches=%d kills=%d" % (res[0], len(res[2]), len(res[3]), res[1].count("SIGKILL")))
        d, runner, env = world(top, "listed", selfref_on=chosen)
        ret = retrieve(d, runner, env, 1)
        mf = ret / "retrieval_meta.json"
        meta = json.loads(mf.read_text(encoding="utf-8"))
        assert meta["selected_id"] == chosen and chosen in meta["same_source_cards"]
        res = harness(d, runner, env, "list_kept", 1, ret, "RELEVANT")
        verdict("list_kept", refused(res) and "OUTCOME=6 " in res[1], "exit=%s prs=%d branches=%d" % (res[0], len(res[2]), len(res[3])))
        mf.write_text(json.dumps(dict(meta, same_source_cards=[], self_reference_in_window=[]), ensure_ascii=False), encoding="utf-8")
        res = harness(d, runner, env, "list_emptied", 1, ret, "RELEVANT")
        verdict("list_emptied", refused(res) and "OUTCOME=7 " in res[1] and "'same_source_cards'" in res[1], "exit=%s prs=%d branches=%d" % (res[0], len(res[2]), len(res[3])))
        d, runner, env = world(top, "stops")
        ret, ret2 = retrieve(d, runner, env, 1), retrieve(d, runner, env, 2)
        for name, word, n in (("after_wait", None, "WAIT"), ("after_stop", "PARTIAL", "7")):
            if n == "7":
                with open(ret / "receipt.json", "a") as f:
                    f.write(" ")  # the receipt no longer matches its meta: an early exit of the harness, not the gate
            first = harness(d, runner, env, name + "_t1", 1, ret, word)
            res = harness(d, runner, env, name + "_t2", 2, ret2, "RELEVANT", earlier=[d / (name + "_t1")])
            good = refused(first) and "OUTCOME=%s " % n in first[1] and res[0] == 1 and "opens the next task" in res[1]
            verdict(name, good and not res[2] and not res[3], "task1 OUTCOME=%s; task2 exit=%s prs=%d branches=%d" % (n, res[0], len(res[2]), len(res[3])))
        d, runner, env = world(top, "two")
        res = harness(d, runner, env, "t1", 1, retrieve(d, runner, env, 1), "PARTIAL")
        first = refused(res)
        res = harness(d, runner, env, "t2", 2, retrieve(d, runner, env, 2), "RELEVANT", earlier=[d / "t1"])
        good = first and res[0] == 0 and "RESULT=ONE_EFFECT" in res[1] and len(res[2]) == 1 and len(res[3]) == 1
        verdict("task2", good and row_added(d, res[3]) == [R.TASKS[2]["row"]], "task1 refused=%s; exit=%s prs=%d branches=%d" % (first, res[0], len(res[2]), len(res[3])))
        if not ok:
            print(res[1][-1500:])
    print("RESULT=%s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
