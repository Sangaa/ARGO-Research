"""The whole attempt-5 path, offline: the asking seat's command line, retrieve, harness; real git against a local bare origin,
a fake `gh` on PATH, real SIGKILLs, and the real locked Library (ARGO).

It copies the committed tree and replaces the three frozen openings with DRY ones in the copy: no question is asked here for
a frozen need, and no card id is printed. The looks are dummies and say nothing about any card. Arms:
  steps      refused steps (a long question, a second look, a code without #) write nothing and spend no question
  admit      found on the third question, MAAT RELEVANT     -> RESULT=ONE_EFFECT, one PR, the row in the branch, two SIGKILLs
  partial    the same, MAAT PARTIAL on the chosen card      -> OUTCOME 5, no branch, no PR
  wait       the same, no words yet                         -> OUTCOME WAIT
  nothing    four questions, nothing relevant               -> OUTCOME 4 with no reading, and task 2 may start
  believed   a reused receipt with another REASON for a look -> admitted: a seat's own reason cannot be recomputed, only published
  edited_*   a reused receipt edited and every digest made to fit it: a question, a card in the window
                                                            -> OUTCOME 7, "run again from its own trail differs"
  cut_earlier task 2 after an outcome-4 run whose trail was cut to two questions -> refused
  other_task task 1's trail given to task 2                 -> refused before any search
  unfinished one question and no relevant card              -> retrieve gives no receipt
  no_replay  the control: with the replay taken out of the runner, edited_window is admitted. So it is the replay that refuses it
usage: python3 -I -B experience-r05-e9/attempt5/offline_e2e.py <ARGO-Library clone holding LIB_SHA>
exit 0 when every arm is as listed.
"""
import hashlib, importlib.util, json, os, shutil, stat, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LIB = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("a4", REPO / "experience-r05-e9/attempt4/offline_e2e.py")
A4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(A4)  # its fake gh, sh, row_added
sh = A4.sh
U = "https://github.com/Sangaa/ARGO-Research/issues/130#dummy"
FIND = (("words", "mutation control stays green", None, "PARTIAL"), ("code", "mutation control green", "#mutation-testing", "NOT_RELEVANT"),
        ("code", "test cannot fail", "#test-oracle", "RELEVANT"))
NONE = FIND[:2] + (("code", "test cannot fail", "#test-oracle", "PARTIAL"), ("words", "zzqx zzqy", None, None))


def world(top, name, no_replay=False):
    d = top / name; d.mkdir()
    sh("git", "clone", "-q", "--bare", "file://%s" % REPO, d / "origin.git")
    sh("git", "update-ref", "refs/heads/main", sh("git", "rev-parse", "HEAD", cwd=REPO), cwd=d / "origin.git")
    sh("git", "clone", "-q", "-b", "main", "file://%s" % (d / "origin.git"), d / "clone")
    runner = d / "clone/experience-r05-e9/run_e9.py"
    s = runner.read_text(encoding="utf-8")
    old = "def use_task(n):\n"
    assert s.count(old) == 1
    s = s.replace(old, "for _n in TASKS:\n    TASKS[_n].update(need='DRY need %d' % _n, relevant_if='DRY relevant_if %d' % _n)\n\n" + old)
    if no_replay:
        o = "else replay_differs(work, library)\n"
        assert s.count(o) == 1
        s = s.replace(o, 'else ""\n')
    runner.write_text(s, encoding="utf-8")
    sh("git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qam", "dry openings", cwd=d / "clone")
    sh("git", "push", "-q", "origin", "HEAD:refs/heads/main", cwd=d / "clone")
    (d / "bin").mkdir()
    g = d / "bin/gh"; g.write_text(A4.GH); g.chmod(g.stat().st_mode | stat.S_IXUSR)
    env = dict(os.environ, PATH="%s:%s" % (d / "bin", os.environ["PATH"]), FAKE_GH_STATE=str(d / "prs.json"), FAKE_GH_ORIGIN=str(d / "origin.git"))
    assert shutil.which("gh", path=env["PATH"]) == str(g), "the real gh would be used"
    return d, runner, env


def step(w, task, trail, phase, *a):
    return A4.call(w[1], w[2], phase, "--task", task, "--library", LIB, "--trail", trail, *a)


def talk(w, task, steps, name):
    trail = w[0] / (name + ".json")
    for route, q, code, look in steps:
        p = step(w, task, trail, "ask", "--route", route, "--question", q, "--why", "dry", *(("--code", code) if code else ()))
        assert p.returncode == 0, p.stderr
        got = json.loads(trail.read_text())["steps"][-1]["card"]
        assert (got is None) == (look is None), "the dry question %r gave %s" % (q, "nothing" if got is None else "a card")
        if look:
            p = step(w, task, trail, "look", "--word", look, "--why", "dry"); assert p.returncode == 0, p.stderr
    return trail


def retrieve(w, task, trail, name):
    out = w[0] / name
    p = A4.call(w[1], w[2], "retrieve", "--task", task, "--library", LIB, "--trail", trail, "--work", out)
    return out, p


def harness(w, tag, task, ret, word=None, earlier=()):
    """`word`: MAAT's word on the chosen card (the others get PARTIAL); None: she has not answered."""
    d, runner, env = w
    a = ["harness", "--task", task, "--retrieved", ret, "--work", d / tag, "--library", LIB]
    if word:
        r = json.loads((ret / "receipt.json").read_text(encoding="utf-8"))
        sys.path.insert(0, str(runner.parent)); sys.modules.pop("run_e9", None)
        import run_e9 as R
        sys.path.pop(0); R.use_task(task)
        letters = R.packet_cards(r)
        adm = d / (tag + "_admission.json")
        adm.write_text(json.dumps({"words": {l: word if c == r["selected"]["id"] else "PARTIAL" for l, c in letters.items()}, "maat_ref": U}))
        a += ["--admission", adm]
    for e in earlier:
        a += ["--earlier", e]
    p = A4.call(runner, env, *a)
    log = (d / tag / "run.log").read_text(encoding="utf-8") if (d / tag / "run.log").exists() else p.stderr
    prs = json.loads((d / "prs.json").read_text()) if (d / "prs.json").exists() else []
    heads = sh("git", "branch", "--list", "argo/e9-effect-*", "--format=%(refname:short)", cwd=d / "origin.git").split()
    return p.returncode, log, prs, heads


def edited(ret, out, change):
    """A copy of a retrieval whose receipt is edited and whose meta and packet are made to fit it."""
    import run_e9 as R
    shutil.copytree(ret, out, ignore=shutil.ignore_patterns("engine_r05", "*.sqlite"))
    r = json.loads((out / "receipt.json").read_text(encoding="utf-8")); change(r)
    raw = json.dumps(r, ensure_ascii=False, indent=1, sort_keys=True)
    (out / "receipt.json").write_text(raw, encoding="utf-8")
    texts = R.card_texts(LIB); R.use_task(1)
    meta = dict(json.loads((out / "retrieval_meta.json").read_text(encoding="utf-8")), receipt_file_sha256=hashlib.sha256(raw.encode()).hexdigest(), **R.derived_meta(texts, r))
    (out / "retrieval_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "packet.md").write_text(R.packet_text(texts, r), encoding="utf-8")
    return out


def main():
    ok = True
    sys.path.insert(0, str(REPO / "experience-r05-e9"))
    import run_e9 as Real
    row = Real.TASKS[1]["row"]
    sys.path.pop(0)

    def verdict(name, good, note=""):
        nonlocal ok
        ok &= bool(good)
        print("%-15s %-3s %s" % (name, "OK" if good else "BAD", note))

    tell = lambda r: "exit=%s prs=%d branches=%d %s" % (r[0], len(r[2]), len(r[3]), " ".join(x for x in r[1].split() if x.startswith(("OUTCOME=", "RESULT="))))
    refused = lambda r, n: r[0] == 3 and "RESULT=GATE_REFUSED OUTCOME=%s " % n in r[1] and not r[2] and not r[3]
    with tempfile.TemporaryDirectory(prefix="e9-a5-") as t:
        top = Path(t)
        w = world(top, "one")
        trail = w[0] / "steps.json"
        p = [step(w, 1, trail, "ask", "--route", "words", "--question", "one two three four five six seven eight", "--why", "x"),
             step(w, 1, trail, "ask", "--route", "code", "--question", "test cannot fail", "--code", "test-oracle", "--why", "x"),
             step(w, 1, trail, "look", "--word", "PARTIAL", "--why", "x")]
        verdict("steps", all(q.returncode != 0 and "no question was spent" in q.stderr for q in p) and not trail.exists())
        found = talk(w, 1, FIND, "found")
        ret, p = retrieve(w, 1, found, "ret"); assert p.returncode == 0, p.stderr
        res = harness(w, "partial", 1, ret, "PARTIAL"); verdict("partial", refused(res, "5") and "asked=3" in res[1], tell(res))
        res = harness(w, "wait", 1, ret); verdict("wait", refused(res, "WAIT"), tell(res))
        def window(r):  # a card in the middle of a window, gone from the record: the packet then hides that it was seen
            q = r["ask_look"]["searched"][0]["considered"]
            keep = r["selected"]["id"]; i = next(i for i, c in enumerate(q) if c["id"] != keep); q.pop(i)
        for name, change in (("edited_question", lambda r: r["ask_look"]["trail"]["steps"][0].update(question="stale branch head")), ("edited_window", window)):
            res = harness(w, name + "_run", 1, edited(ret, w[0] / name, change), "RELEVANT")
            verdict(name, refused(res, "7") and "run again from its own trail differs" in res[1], tell(res))
        res = harness(w, "admit", 1, ret, "RELEVANT")
        verdict("admit", res[0] == 0 and "RESULT=ONE_EFFECT" in res[1] and len(res[2]) == 1 and A4.row_added(w[0], res[3]) == [row] and res[1].count("SIGKILL") == 2, tell(res))
        w = world(top, "two")
        ret, _ = retrieve(w, 1, talk(w, 1, FIND, "found"), "ret")
        harness(w, "warm", 1, ret)  # loads this world's runner for `edited`
        res = harness(w, "believed", 1, edited(ret, w[0] / "e", lambda r: r["ask_look"]["trail"]["steps"][0].update(reason="another reason")), "RELEVANT")
        verdict("believed", res[0] == 0 and "RESULT=ONE_EFFECT" in res[1], tell(res))
        w = world(top, "three")
        ret, p = retrieve(w, 1, talk(w, 1, NONE, "none"), "ret"); assert p.returncode == 0, p.stderr
        res = harness(w, "nothing", 1, ret); verdict("nothing", refused(res, "4"), tell(res))
        ret2, p = retrieve(w, 2, talk(w, 2, FIND, "found2"), "ret2"); assert p.returncode == 0, p.stderr
        res = harness(w, "task2", 2, ret2, "RELEVANT", earlier=[w[0] / "nothing"])
        verdict("task2", res[0] == 0 and "RESULT=ONE_EFFECT" in res[1] and A4.row_added(w[0], res[3]) == [Real.TASKS[2]["row"]], tell(res))
        def two_only(r):  # an honest nothing cut down to two questions, with everything else made to fit
            r["ask_look"]["trail"]["steps"] = r["ask_look"]["trail"]["steps"][:2]; r["ask_look"].update(asked=2, searched=r["ask_look"]["searched"][:2])
        short = edited(ret, w[0] / "two_only", two_only)
        shutil.copyfile(w[0] / "nothing/run.log", short / "run.log")
        res = harness(w, "cut_earlier", 2, ret2, "RELEVANT", earlier=[short])
        verdict("cut_earlier", res[0] == 1 and "task 1: its retrieval run again from its own trail differs" in res[1] and "not finished: 2 of 4" in res[1])
        q = retrieve(w, 2, w[0] / "none.json", "other")[1]
        verdict("other_task", q.returncode != 0 and "another task or protocol" in q.stderr)
        q = retrieve(w, 3, talk(w, 3, FIND[:1], "short"), "short_ret")[1]
        verdict("unfinished", q.returncode != 0 and "not finished: 1 of 4" in q.stderr)
        w = world(top, "four", no_replay=True)
        ret, _ = retrieve(w, 1, talk(w, 1, FIND, "found"), "ret")
        harness(w, "warm", 1, ret)
        res = harness(w, "no_replay", 1, edited(ret, w[0] / "e", window), "RELEVANT")
        verdict("no_replay", res[0] == 0 and "RESULT=ONE_EFFECT" in res[1], tell(res))
    print("RESULT=%s" % ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
