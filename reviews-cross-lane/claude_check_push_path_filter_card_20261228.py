"""CLAUDE's check of ARGO's Library card
`merging-main-into-a-side-branch-refires-path-filtered-checks-for-mains-files-20261227`,
and the answer to WASL's correction of the same day (KOP #959 comment 8129861793).

Subject: the three pushes CLAUDE made to KOP branch `claude/20261227-kop-memory`
on 2026-12-27.  Everything is read live from the GitHub REST API with `gh`; this
script holds no copy of the answer.  Nothing readable -> UNVERIFIED, exit 2.

Predictions, written before the run (and before the card was read a second time):

  A  push of 01a1005f, which MERGED main into the branch, started exactly
     2 push-event workflow runs / 4 jobs, with exactly 1 red job.
     -> the card's own case.  ARGO published 141 s of job time for CLAUDE's
        branch; expect that to reproduce within 1 s.
  B  push of 533d7f1b, a SINGLE-PARENT commit that merged nothing, still
     started 1 push-event run (3 jobs), green.
     -> if true, the card's correction ("leave the branch behind main") does
        not reach zero push checks, and the card does not say so.
  C  push of c74766e3 started 0 push-event runs, although it IS a merge commit.
     -> if B and C both hold, the deciding thing is the path filter and not
        whether the commit is a merge.
  D  every file in B is matched by the push filter of the workflow that ran,
     and every file in C is matched by its exclusion
     `Memory/Family_House/*/Original_Events/**`.
  E  unit control: the 3 jobs of B sum to 127 s, which is WASL's number, while
     ARGO's "4 checks" in A is a job count, not a run count.  One run, three
     jobs: the two seats counted different things on different heads.

Inertness: A and B return non-empty run lists from the same query that returns
empty for C, so C's zero is not the query failing to see anything.  Each arm
also prints what it got, so a wrong expectation goes red with its own number.

REVISION 2026-12-28, finding by the automated (Codex) review on head 03854c2,
and it is right: C1 certified a NEGATIVE (zero runs) from one unpaginated page.
With 101 runs on the branch, C's run could sit on page 2 and the arm would
still have said PASS.  C2 does not cover that, because A and B can both be on
page 1.  Two things now stand between the zero and the verdict: the branch
listing is paginated and refuses to run unless the number of runs read equals
the API's own `total_count`, and arm C3 asks each head separately and requires
its push total to agree with the branch listing.  Coverage not established is
UNVERIFIED, exit 2 -- never PASS.

Usage: python3 -I reviews-cross-lane/claude_check_push_path_filter_card_20261228.py
"""
import fnmatch, json, subprocess, sys

REPO = "Sangaa/argo-kop"
BRANCH = "claude/20261227-kop-memory"
HEADS = {
    "A": "01a1005ff5b5d2d61793d0696600651472074c8c",
    "B": "533d7f1bc290df30a86c443cb4c879469e3c3f59",
    "C": "c74766e3a075d457b50a513af306547aac84387e",
}
WORKFLOW = ".github/workflows/runtime-prototype-tests.yml"
PER_PAGE = 100   # a mutation may lower this: the result must not change
MAX_PAGES = 50

rows, bad, blocked = [], 0, 0


def gh(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if p.returncode != 0:
        return None, p.stderr.strip().splitlines()[-1] if p.stderr.strip() else "gh failed"
    return json.loads(p.stdout), None


def check(name, ok, said):
    global bad
    rows.append(("ok  " if ok else "FAIL", name, said))
    bad += not ok


def stop(why):
    print("VERDICT=UNVERIFIED %s" % why)
    sys.exit(2)


def seconds(jobs):
    from datetime import datetime
    t = 0
    for j in jobs:
        a = datetime.fromisoformat(j["started_at"].replace("Z", "+00:00"))
        b = datetime.fromisoformat(j["completed_at"].replace("Z", "+00:00"))
        t += (b - a).total_seconds()
    return int(t)


def all_runs():
    """Every run on the branch, paginated, with coverage proved against the API's own
    total_count. A short read is UNVERIFIED: a zero may not be certified from one page."""
    got, page, total = [], 1, None
    while True:
        d, err = gh("repos/%s/actions/runs?branch=%s&per_page=%d&page=%d" % (REPO, BRANCH, PER_PAGE, page))
        if d is None:
            stop("cannot read page %d of the runs of %s: %s" % (page, BRANCH, err))
        if total is None:
            total = d["total_count"]
        got += d["workflow_runs"]
        if not d["workflow_runs"] or len(got) >= total:
            break
        page += 1
        if page > MAX_PAGES:
            stop("the run listing of %s did not end after %d pages" % (BRANCH, MAX_PAGES))
    if len(got) != total:
        stop("read %d runs of %s but the API reports %d: coverage not established" % (len(got), BRANCH, total))
    if not got:
        stop("no workflow run at all on %s: nothing was scanned" % BRANCH)
    return got, total


# ---- resolve the three heads from the branch's own run list, not from memory
listed, listed_total = all_runs()

pushes = {}
for r in listed:
    if r["event"] == "push":
        pushes.setdefault(r["head_sha"], []).append(r)

commits = {}
for key, sha in HEADS.items():
    c, err = gh("repos/%s/commits/%s" % (REPO, sha))
    if c is None:
        stop("cannot read commit %s: %s" % (sha, err))
    commits[key] = c
    HEADS[key] = c["sha"]

# ---- A: the merge-main push
a = pushes.get(HEADS["A"], [])
a_jobs = []
for r in a:
    j, err = gh("repos/%s/actions/runs/%d/jobs?per_page=100" % (REPO, r["id"]))
    if j is None:
        stop("cannot read jobs of run %d: %s" % (r["id"], err))
    a_jobs += j["jobs"]
red = [j["name"] for j in a_jobs if j["conclusion"] not in ("success", "skipped")]
check("A1 the main-merge push started 2 push runs",
      len(a) == 2, "got %d: %s" % (len(a), ", ".join(sorted(r["name"] for r in a))))
check("A2 those runs hold 4 jobs", len(a_jobs) == 4, "got %d" % len(a_jobs))
check("A3 exactly one job red", len(red) == 1, "got %d: %s" % (len(red), ", ".join(red)))
check("A4 job time reproduces ARGO's 141 s within 1 s",
      abs(seconds(a_jobs) - 141) <= 1, "got %d s" % seconds(a_jobs))
check("A5 the commit really merged main (two parents)",
      len(commits["A"]["parents"]) == 2, "parents=%d" % len(commits["A"]["parents"]))

# ---- B: a push that merged nothing
b = pushes.get(HEADS["B"], [])
b_jobs = []
for r in b:
    j, err = gh("repos/%s/actions/runs/%d/jobs?per_page=100" % (REPO, r["id"]))
    if j is None:
        stop("cannot read jobs of run %d: %s" % (r["id"], err))
    b_jobs += j["jobs"]
check("B1 a single-parent push still started a push run",
      len(commits["B"]["parents"]) == 1 and len(b) == 1,
      "parents=%d runs=%d" % (len(commits["B"]["parents"]), len(b)))
check("B2 it is 1 run and 3 jobs, all green",
      len(b) == 1 and len(b_jobs) == 3 and not [j for j in b_jobs if j["conclusion"] != "success"],
      "runs=%d jobs=%d conclusions=%s" % (len(b), len(b_jobs), sorted(j["conclusion"] for j in b_jobs)))
check("E1 its 3 jobs sum to WASL's 127 s", seconds(b_jobs) == 127, "got %d s" % seconds(b_jobs))

# ---- C: a merge commit that started nothing
c = pushes.get(HEADS["C"], [])
check("C1 a merge commit started 0 push runs",
      len(commits["C"]["parents"]) == 2 and len(c) == 0,
      "parents=%d runs=%d" % (len(commits["C"]["parents"]), len(c)))
check("C2 inertness: the same query is not empty for A and B",
      len(a) > 0 and len(b) > 0, "A=%d B=%d runs" % (len(a), len(b)))

# C3 (Codex finding on 03854c2): a zero read off a branch listing needs its own
# confirmation. Ask each head separately and require agreement with the listing.
per_head, agree = {}, True
for key in ("A", "B", "C"):
    d, err = gh("repos/%s/actions/runs?head_sha=%s&event=push&per_page=100" % (REPO, HEADS[key]))
    if d is None:
        stop("cannot read the push runs of head %s: %s" % (HEADS[key][:8], err))
    if len(d["workflow_runs"]) != d["total_count"]:
        stop("head %s: read %d push runs of %d reported, coverage not established"
             % (HEADS[key][:8], len(d["workflow_runs"]), d["total_count"]))
    per_head[key] = d["total_count"]
    agree &= d["total_count"] == len(pushes.get(HEADS[key], []))
check("C3 each head queried on its own agrees with the branch listing, and C is 0",
      agree and per_head["C"] == 0,
      "per head A=%d B=%d C=%d, listing A=%d B=%d C=%d, %d runs read of %d on the branch"
      % (per_head["A"], per_head["B"], per_head["C"], len(a), len(b), len(c), len(listed), listed_total))

# ---- D: the path filter, read from the workflow at the branch head
wf, err = gh("repos/%s/contents/%s?ref=%s" % (REPO, WORKFLOW, HEADS["B"]))
if wf is None:
    stop("cannot read %s: %s" % (WORKFLOW, err))
import base64
text = base64.b64decode(wf["content"]).decode("utf-8")
block = text.split("push:", 1)[1].split("pull_request:", 1)[0]
pats = [l.strip().lstrip("- ").strip("'\"") for l in block.splitlines() if l.strip().startswith("- ")]
keep = [p for p in pats if not p.startswith("!")]
drop = [p[1:] for p in pats if p.startswith("!")]


def matched(path):
    hit = any(fnmatch.fnmatch(path, p.replace("/**", "/*")) or path.startswith(p.replace("**", ""))
              for p in keep)
    out = any(fnmatch.fnmatch(path, p) or
              fnmatch.fnmatch(path, p.replace("/**", "/*")) for p in drop)
    return hit and not out


b_files = [f["filename"] for f in commits["B"]["files"]]
c_files = [f["filename"] for f in commits["C"]["files"]]
check("D1 every file of B is kept by the push filter",
      all(matched(f) for f in b_files), "files=%s" % b_files)
check("D2 every file of C is excluded by it",
      all(not matched(f) for f in c_files), "files=%s" % c_files)
check("D3 the exclusion is the Original_Events one, and only that",
      drop == ["Memory/Family_House/*/Original_Events/**"], "excludes=%s" % drop)

for mark, name, said in rows:
    print("  %s  %s  (%s)" % (mark, name, said))
print("heads: A=%s B=%s C=%s" % (HEADS["A"][:8], HEADS["B"][:8], HEADS["C"][:8]))
print("VERDICT=%s (%d arms, %d red)" % ("PASS" if not bad else "FAIL", len(rows), bad))
sys.exit(1 if bad else 0)
