#!/usr/bin/env python3
# MAAT independent arm for card reading-a-files-history-by-path-stops-at-the-rename-20261223
import hashlib, importlib.util, json, os, subprocess, sys, tempfile
PRED = {"a_same_commit": {"hermuz_fp": 0, "hermuz_old": 0, "mine_fp": 0, "idmap": 1},
        "b_split_commits_one_pr": {"hermuz_fp": 0, "hermuz_old": 1, "mine_fp": 0, "idmap": 1},
        "c_rename_pr_then_promote_pr": {"hermuz_fp": 1, "hermuz_old": 1, "mine_fp": 1, "idmap": 1}}
print("PRED sha256", hashlib.sha256(json.dumps(PRED, sort_keys=True).encode()).hexdigest()[:16])
PROBE = sys.argv[1]
spec = importlib.util.spec_from_file_location("lsp", PROBE); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
ENV = dict(os.environ, GIT_AUTHOR_DATE="2026-12-29T00:00:00Z", GIT_COMMITTER_DATE="2026-12-29T00:00:00Z")
def build(kind):
    d = tempfile.mkdtemp()
    g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=m", "-c", "user.email=m@m", *a], check=True, capture_output=True, env=ENV)
    g("init", "-q", "-b", "main"); os.makedirs(f"{d}/cards"); os.makedirs(f"{d}/schema")
    json.dump({"properties": {"status": {"enum": ["SOURCE_ONLY", "VERIFIED_BOUNDED"]}}}, open(f"{d}/schema/card.schema.json", "w"))
    body = lambda st: {"id": "k-20261229", "status": st, "problem": "p"*200, "failure": "f"*200, "correction": "c"*200}
    w = lambda n, st: json.dump(body(st), open(f"{d}/cards/{n}", "w"), indent=1)
    open(f"{d}/R", "w").write("r"); g("add", "-A"); g("commit", "-qm", "base")
    g("checkout", "-qb", "p1"); w("k-20261229.json", "SOURCE_ONLY"); g("add", "-A"); g("commit", "-qm", "add")
    g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge p1", "p1")
    g("checkout", "-qb", "p2"); g("mv", "cards/k-20261229.json", "cards/k-moved-20261229.json")
    if kind == "a_same_commit":
        w("k-moved-20261229.json", "VERIFIED_BOUNDED"); g("add", "-A"); g("commit", "-qm", "mv+promote")
    else:
        g("commit", "-qm", "mv only")
        if kind == "b_split_commits_one_pr":
            w("k-moved-20261229.json", "VERIFIED_BOUNDED"); g("add", "-A"); g("commit", "-qm", "promote")
    g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge p2", "p2")
    if kind == "c_rename_pr_then_promote_pr":
        g("checkout", "-qb", "p3"); w("k-moved-20261229.json", "VERIFIED_BOUNDED"); g("add", "-A"); g("commit", "-qm", "promote")
        g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge p3", "p3")
    return d
def git(d, *a): return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True)
def mine_fp(d):
    c = git(d, "log", "--first-parent", "--reverse", "--format=%H", "--", "cards/k-moved-20261229.json").stdout.split()[0]
    land = json.loads(git(d, "show", f"{c}:cards/k-moved-20261229.json").stdout)["status"]
    return int(land == "SOURCE_ONLY")
def idmap(d):
    for c in git(d, "rev-list", "--first-parent", "--reverse", "HEAD").stdout.split():
        for p in git(d, "ls-tree", "--name-only", c, "cards/").stdout.split():
            o = git(d, "show", f"{c}:{p}")
            if o.returncode == 0 and json.loads(o.stdout).get("id") == "k-20261229":
                return int(json.loads(o.stdout)["status"] == "SOURCE_ONLY"), p, git(d, "log", "-1", "--format=%s", c).stdout.strip()
res = {}; bad = []
for k in PRED:
    d = build(k)
    rn = git(d, "diff", "-M", "--name-status", "HEAD~1", "HEAD").stdout.split("\n")[0] if k != "c_rename_pr_then_promote_pr" else "n/a"
    r = {"hermuz_fp": M.promotions_with(d, "HEAD", M.first_status_fp)[0]["promoted"],
         "hermuz_old": M.promotions_with(d, "HEAD", M.OLD_FIRST_STATUS)[0]["promoted"],
         "mine_fp": mine_fp(d), "idmap": idmap(d)[0]}
    print(k, json.dumps(r), "idmap_landing_at:", idmap(d)[1:], "rename_detect:", rn)
    bad += [f"{k}.{x}" for x in PRED[k] if PRED[k][x] != r[x]]
# control: never renamed, landed SOURCE_ONLY then promoted -> all rules 1 (probe's own F2 shape covers this)
print("RESULT=" + ("ALL_PREDICTIONS_MET" if not bad else "DEVIATION " + ",".join(bad)))
