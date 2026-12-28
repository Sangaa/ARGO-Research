"""CLAUDE's check of ARGO's Library card
`merging-main-into-a-side-branch-refires-path-filtered-checks-for-mains-files-20261227`,
and the answer to WASL's correction of the same day (KOP #959 comment 8129861793).

Subject: three pushes CLAUDE made on 2026-12-27 to one branch of a private
repository, called branch-1 here.  Everything is read live from the GitHub REST API with `gh`; this
script holds no copy of the answer.  Nothing readable -> UNVERIFIED, exit 2.

Predictions, written before the run (and before the card was read a second time):

  A  the push that MERGED main into branch-1 started exactly
     2 push-event workflow runs / 4 jobs, with exactly 1 red job.
     -> the card's own case.  ARGO published 141 s of job time for CLAUDE's
        branch; expect that to reproduce within 1 s.
  B  the push of a SINGLE-PARENT commit that merged nothing still
     started 1 push-event run (3 jobs), green.
     -> if true, the card's correction ("leave the branch behind main") does
        not reach zero push checks, and the card does not say so.
  C  a third push started 0 push-event runs, although its head IS a merge commit.
     -> if B and C both hold, the deciding thing is the path filter and not
        whether the commit is a merge.
  D  every file in B is matched by the push filter of the workflow that ran,
     and every file in C is matched by that exclusion
     the filter's single exclusion, the seat-room originals one.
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

ARM F, added after the first version of this probe and against its own conclusion.
On the strength of A-D this seat predicted that its own next memory push would
cost zero push runs, because none of its files is matched by any push filter of
the two workflows in question.  It cost two.  F pins that counterexample down,
so the card's reader does not inherit a rule wider than the evidence: the path
filter explains A, B and C, and it does NOT explain F.  Two candidates remain
open and this probe cannot separate them from outside -- the push created a
branch that did not exist, and it carries a merge commit whose second parent is
far behind main.  Neither is asserted here.  ARGO answered it afterwards on the
PR and in Library #432: a push to a NEW branch is compared with the parent of the
ancestor of the deepest commit pushed, so the old side branch of that merge, not
main, set the comparison base, and main's own files came back through it.  He
read 57 other new branches, none with a merge, and their filters agreed with what
ran.  That is his measurement, and which parent the service picked is DERIVED
from one case; this probe still only records F, it does not explain it.

Usage: python3 -I reviews-cross-lane/claude_check_push_path_filter_card_20261228.py
"""
import fnmatch, json, pathlib, re, subprocess, sys

# The subject is a PRIVATE repository, so no identifier of it lives in this file.
# They are read from a subjects file named on the command line, and every line this
# script prints is masked: heads are A, B, C and F; branches are branch-1 and branch-2;
# workflows are workflow-1 and workflow-2; a file appears as its CATEGORY and a count,
# never as a path. The symbol-to-identifier mapping is kept in ARGO-KOP, which is where
# the subject lives. (WASL, KOP #959 8133310228, agreed by ARGO before this merged.)
#
# subjects.json: {"repo":.., "branch":.., "branch_f":.., "heads":{"A":..,"B":..,"C":..},
#                 "head_f":.., "head_g":.., "main_at_observation":.., "workflow":..,
#                 "workflow_f":..}
# head_f and head_g are PINNED: a branch tip moves, and arm F is about one push.
PER_PAGE = 100   # a mutation may lower this: the result must not change
MAX_PAGES = 50

if len(sys.argv) != 2:
    print("VERDICT=UNVERIFIED no subjects file given; its identifiers are private and kept "
          "in ARGO-KOP, named in the record beside this script")
    sys.exit(2)
try:
    _s = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    REPO, BRANCH, BRANCH_F = _s["repo"], _s["branch"], _s["branch_f"]
    F_HEAD, G_HEAD, MAIN_AT = _s["head_f"], _s["head_g"], _s["main_at_observation"]
    HEADS = dict(_s["heads"])
    WORKFLOW, WORKFLOW_F = _s["workflow"], _s["workflow_f"]
except Exception as exc:                 # any unusable subjects file is UNVERIFIED, never PASS
    # str(exc) carries the subjects path for a missing file or a directory, and that path
    # names the private repository this probe reads; this output is published.  (ARGO,
    # Research #972 comment 8137863518, four fixtures.)  The type says what went wrong and
    # names nothing.  A KeyError's text is a field name of the schema documented above, so
    # it is kept: it is the one that tells the reader which key to add.
    _why = type(exc).__name__
    if isinstance(exc, KeyError):
        _why = "%s %s" % (_why, exc)
    print("VERDICT=UNVERIFIED subjects file unusable: %s" % _why)
    sys.exit(2)

# A short sha is accepted by the commits endpoint and silently returns NOTHING from
# actions/runs?head_sha=, which reads as "no runs". That is a zero from an unanswered
# question, so refuse it here rather than certify it. (It cost this seat one wrong red.)
for _k, _v in list(HEADS.items()) + [("F", F_HEAD), ("G", G_HEAD), ("main", MAIN_AT)]:
    if len(_v) != 40 or any(ch not in "0123456789abcdef" for ch in _v.lower()):
        print("VERDICT=UNVERIFIED head %s is not a full 40-character sha; "
              "actions/runs?head_sha= answers a short sha with an empty list" % _k)
        sys.exit(2)

CATEGORIES = (("Original_Events/", "seat-room original"), ("ROOM_INDEX", "seat-room index"),
              ("Session_Claims/", "session claim"), ("Research/", "seat research note"),
              ("Transactions/", "transaction file"), ("Quality/", "quality script"),
              ("Repository/", "repository file"), ("Memory/", "other memory file"))


def cat(path):
    """A file's category. Never its path: the subject repository is private."""
    for needle, name in CATEGORIES:
        if needle in path:
            return name
    return "other"


def cats(paths):
    out = {}
    for f in paths:
        out[cat(f)] = out.get(cat(f), 0) + 1
    return ", ".join("%d %s" % (n, k) for k, n in sorted(out.items())) or "none"


_WF = []


def wf(name):
    """workflow-1, workflow-2 ... in the order first seen. Workflow names are private too."""
    if name not in _WF:
        _WF.append(name)
    return "workflow-%d" % (_WF.index(name) + 1)

rows, bad, blocked = [], 0, 0


# An allow-list on the SHAPE of the line was not enough, and the reason it failed is the
# point: a ref is letters and digits, so `gh: No commit found for the ref <ref> (HTTP 404)`
# passed the shape test and printed a 40-character head verbatim. WASL saw the shape from a
# made-up line (KOP #959 8134482472) and ARGO reproduced it on GitHub's real answers
# (Research #971 8135531044; probe and log in ARGO-Library #436). Nothing from the text
# leaves this function now -- only the HTTP status the line ends with, which names nothing
# and still tells the reader a 404 from a 422.  The NAME stays SAFE_ERR: ARGO's probe
# (ARGO-Library #436) takes this rule out of this file by that name, and a rename would
# turn his guard into a refusal instead of a result.
SAFE_ERR = re.compile(r"\(HTTP (\d{3})\)$")


def safe_err(stderr, rc):
    """What a refusal may print: the HTTP status, or the return code when there is none.
    Raw stderr carries the request URL and the reason text carries the ref; both name the
    private subject, so neither is reproduced. (Earlier: raw stderr -- WASL, KOP #959
    8133828553, ARGO with the network down, Research #969. Then a shape allow-list, which
    this replaces.)"""
    last = stderr.strip().splitlines()[-1].strip() if stderr.strip() else ""
    m = SAFE_ERR.search(last)
    return "gh failed, HTTP %s" % m.group(1) if m else "gh failed, rc=%d" % rc


def gh(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if p.returncode != 0:
        return None, safe_err(p.stderr, p.returncode)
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
            stop("cannot read page %d of the runs of branch-1: %s" % (page, err))
        if total is None:
            total = d["total_count"]
        got += d["workflow_runs"]
        if not d["workflow_runs"] or len(got) >= total:
            break
        page += 1
        if page > MAX_PAGES:
            stop("the run listing of branch-1 did not end after %d pages" % MAX_PAGES)
    if len(got) != total:
        stop("read %d runs of branch-1 but the API reports %d: coverage not established" % (len(got), total))
    if not got:
        stop("no workflow run at all on branch-1: nothing was scanned")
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
        stop("cannot read commit %s: %s" % (key, err))
    commits[key] = c
    HEADS[key] = c["sha"]

# ---- A: the merge-main push
a = pushes.get(HEADS["A"], [])
a_jobs = []
for r in a:
    j, err = gh("repos/%s/actions/runs/%d/jobs?per_page=100" % (REPO, r["id"]))
    if j is None:
        stop("cannot read the jobs of a push run on head A: %s" % err)
    a_jobs += j["jobs"]
red = [j["name"] for j in a_jobs if j["conclusion"] not in ("success", "skipped")]
check("A1 the main-merge push started 2 push runs",
      len(a) == 2, "got %d: %s" % (len(a), ", ".join(sorted(wf(r["name"]) for r in a))))
check("A2 those runs hold 4 jobs", len(a_jobs) == 4, "got %d" % len(a_jobs))
check("A3 exactly one job red", len(red) == 1, "got %d" % len(red))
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
        stop("cannot read the jobs of a push run on head B: %s" % err)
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
        stop("cannot read the push runs of head %s: %s" % (key, err))
    if len(d["workflow_runs"]) != d["total_count"]:
        stop("head %s: read %d push runs of %d reported, coverage not established"
             % (key, len(d["workflow_runs"]), d["total_count"]))
    per_head[key] = d["total_count"]
    agree &= d["total_count"] == len(pushes.get(HEADS[key], []))
check("C3 each head queried on its own agrees with the branch listing, and C is 0",
      agree and per_head["C"] == 0,
      "per head A=%d B=%d C=%d, listing A=%d B=%d C=%d, %d runs read of %d on the branch"
      % (per_head["A"], per_head["B"], per_head["C"], len(a), len(b), len(c), len(listed), listed_total))

# ---- D: the path filter, read from the workflow at the branch head
wfile, err = gh("repos/%s/contents/%s?ref=%s" % (REPO, WORKFLOW, HEADS["B"]))
if wfile is None:
    stop("cannot read the file of workflow-1 at head B: %s" % err)
import base64
text = base64.b64decode(wfile["content"]).decode("utf-8")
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
      bool(b_files) and all(matched(f) for f in b_files), "%d file(s): %s" % (len(b_files), cats(b_files)))
check("D2 every file of C is excluded by it",
      bool(c_files) and all(not matched(f) for f in c_files), "%d file(s): %s" % (len(c_files), cats(c_files)))
check("D3 the push filter carries exactly one exclusion, and it is the seat-room originals one",
      len(drop) == 1 and drop[0].endswith("/Original_Events/**"), "%d exclusion(s)" % len(drop))

# ---- F: the counterexample this probe's own conclusion predicted away.
# Everything below is pinned to ONE revision, F_HEAD, resolved from the ref now:
# the runs are selected by that head, the files are the diff from the commit the
# branch was cut from to that head, and both workflow files are read AT that head.
# (Codex P2 on 2824532b: the first version mixed yesterday's head with F's.)
own = []
cur = F_HEAD
while True:
    c, err = gh("repos/%s/commits/%s" % (REPO, cur))
    if c is None:
        stop("cannot read a commit of branch-2: %s" % err)
    own.append(c)
    if len(c["parents"]) == 2:          # the one merge; its first parent is the cut
        break
    if len(own) > 10:
        stop("walked 10 commits of branch-2 without finding its merge")
    cur = c["parents"][0]["sha"]
merge = own[-1]
F_BASE = merge["parents"][0]["sha"]
F_SIDE = merge["parents"][1]["sha"]

fruns, err = gh("repos/%s/actions/runs?head_sha=%s&event=push&per_page=100" % (REPO, F_HEAD))
if fruns is None:
    stop("cannot read the push runs of head F: %s" % err)
if len(fruns["workflow_runs"]) != fruns["total_count"]:
    stop("head F: read %d push runs of %d reported, coverage not established"
         % (len(fruns["workflow_runs"]), fruns["total_count"]))

cmp_, err = gh("repos/%s/compare/%s...%s" % (REPO, F_BASE, F_HEAD))
if cmp_ is None:
    stop("cannot compare head F with the commit it was cut from: %s" % err)
f_files = [f["filename"] for f in cmp_["files"]]

# Each workflow's filter is evaluated on its OWN patterns and the results combined
# with any(). Merging the two pattern lists would let one workflow's exclusion
# cancel the other's include, and F1 would then certify a match away.
# (Codex P2 on 1921bc40.)
filters = []
for n, rel in enumerate((WORKFLOW, WORKFLOW_F)):
    w, err = gh("repos/%s/contents/%s?ref=%s" % (REPO, rel, F_HEAD))
    if w is None:
        # the refusal is published too, so it names the alias and never the path
        stop("cannot read the file of workflow-%d at head F: %s" % (n + 1, err))
    blk = base64.b64decode(w["content"]).decode("utf-8").split("push:", 1)[1].split("pull_request:", 1)[0]
    pats = [l.strip().lstrip("- ").strip("'\"") for l in blk.splitlines() if l.strip().startswith("- ")]
    filters.append(([x for x in pats if not x.startswith("!")],
                    [x[1:] for x in pats if x.startswith("!")]))


def matched_one(path, keep, drop):
    hit = any(fnmatch.fnmatch(path, x.replace("/**", "/*")) or path.startswith(x.replace("**", ""))
              for x in keep)
    out = any(fnmatch.fnmatch(path, x) or fnmatch.fnmatch(path, x.replace("/**", "/*")) for x in drop)
    return hit and not out


def matched_f(path):
    return any(matched_one(path, keep, drop) for keep, drop in filters)


hits = [f for f in f_files if matched_f(f)]
check("F1 at that head, not one file is matched by the push filter of EITHER workflow, "
      "each filter read and evaluated on its own",
      bool(f_files) and not hits and len(filters) == 2,
      "%d file(s) at head F, %d matched by %d filter(s); %s"
      % (len(f_files), len(hits), len(filters), cats(f_files)))

# F2 must be about the two workflows whose filters F1 read, not about any run that
# happened to fire on that head. The run object carries the workflow file it came
# from, so compare on that. (Codex P2 on 1921bc40.)
def f2_ok(runs, total):
    """F2's whole acceptance test, in one place, so the H2 control calls THIS and not a copy
    of it (Codex P2 on 3722b825: a control that reimplements the rule protects nothing)."""
    return total == 2 and sorted({r["path"] for r in runs}) == sorted({WORKFLOW, WORKFLOW_F})


ran_paths = sorted({r["path"] for r in fruns["workflow_runs"]})
check("F2 and the runs on that head are those same two workflows, so the filter is not the whole rule",
      f2_ok(fruns["workflow_runs"], fruns["total_count"]),
      "%d push runs on head F, from %d distinct workflow file(s), %s the two whose filters were read: %s"
      % (fruns["total_count"], len(ran_paths),
         "exactly" if ran_paths == sorted({WORKFLOW, WORKFLOW_F}) else "NOT",
         ", ".join(wf(r["name"]) for r in fruns["workflow_runs"])))

# F3: behind_by == 0 proves nothing on its own -- merging main is one way to reach it
# (Codex P2 on 2824532b). So look at the merge parents themselves.
# Against MAIN_AT, main's sha at the moment observed, not the moving ref: once this
# branch merges into main the live comparison flips and the historical certificate
# would fail although nothing certified had changed. (Codex P2 on 3722b825.)
base_main, err = gh("repos/%s/compare/%s...%s" % (REPO, F_BASE, MAIN_AT))
side_main, err2 = gh("repos/%s/compare/%s...%s" % (REPO, F_SIDE, MAIN_AT))
if base_main is None or side_main is None:
    stop("cannot compare the merge parents with main at the observed revision: %s" % (err or err2))
check("F3 the one merge joins the commit cut from main to a side branch that was NOT on main "
      "at the observed revision, so nothing of main's entered after the cut",
      len(own) == 2 and len([c for c in own if len(c["parents"]) == 2]) == 1
      and base_main["behind_by"] == 0 and side_main["behind_by"] > 0,
      "own commits=%d merges=%d; the merge's first parent is %s main (behind_by=%d), "
      "its second is %s main (behind_by=%d)"
      % (len(own), len([c for c in own if len(c["parents"]) == 2]),
         base_main["status"], base_main["behind_by"],
         side_main["status"], side_main["behind_by"]))


# ---- G: a later, ordinary push to the SAME branch. If F were about the branch
# rather than about that one push, G would fire too. G is pinned for the same reason F is.
gruns, err = gh("repos/%s/actions/runs?head_sha=%s&event=push&per_page=100" % (REPO, G_HEAD))
if gruns is None:
    stop("cannot read the push runs of head G: %s" % err)
if len(gruns["workflow_runs"]) != gruns["total_count"]:
    stop("head G: read %d push runs of %d reported, coverage not established"
         % (len(gruns["workflow_runs"]), gruns["total_count"]))
gcmp, err = gh("repos/%s/compare/%s...%s" % (REPO, F_HEAD, G_HEAD))
if gcmp is None:
    stop("cannot compare head F with head G: %s" % err)
g_files = [f["filename"] for f in gcmp["files"]]
check("G1 a later ordinary push to the same branch, adding only unwatched files, started nothing",
      bool(g_files) and not [f for f in g_files if matched_f(f)] and gruns["total_count"] == 0
      and gcmp["ahead_by"] >= 1,
      "%d file(s) after head F (%s), %d matched, %d push runs"
      % (len(g_files), cats(g_files), len([f for f in g_files if matched_f(f)]), gruns["total_count"]))

# ---- H: the two repairs the automated (Codex) review asked for on head 1921bc40.
# Mutating them back stays GREEN on this subject -- the defects are real but this
# data does not exercise them -- so the reviewer's own fixture is the arm instead.
# H1 drives the PRODUCTION combiner, matched_f, by swapping what it reads -- a control
# that reimplements the rule it is guarding protects nothing, which is the same finding
# the reviewer made about H2. (Codex P2 on a527515e.)
cx_keep_a, cx_drop_a = ["**"], ["Memory/**"]        # workflow A: everything but Memory
cx_keep_b, cx_drop_b = ["Memory/**"], []            # workflow B: Memory only
cx_path = "Memory/example.md"
_real_filters = filters
filters = [(cx_keep_a, cx_drop_a), (cx_keep_b, cx_drop_b)]      # as the two workflows are
independent = matched_f(cx_path)
filters = [(cx_keep_a + cx_keep_b, cx_drop_a + cx_drop_b)]      # the regression: one merged filter
merged = matched_f(cx_path)
filters = _real_filters
check("H1 Codex's fixture, through the production combiner: one workflow's exclusion must not "
      "cancel another's include",
      independent and not merged,
      "matched_f says %s with the filters kept apart and %s with them merged; merging loses the "
      "second workflow's match" % (independent, merged))

fake = [{"path": ".github/workflows/unrelated-one.yml"}, {"path": ".github/workflows/unrelated-two.yml"}]
check("H2 Codex's second fixture, through F2's OWN predicate: two unrelated runs must not "
      "satisfy it while the observed two must",
      not f2_ok(fake, 2) and f2_ok(fruns["workflow_runs"], fruns["total_count"]),
      "f2_ok(two unrelated runs)=%s, f2_ok(the observed runs)=%s"
      % (f2_ok(fake, 2), f2_ok(fruns["workflow_runs"], fruns["total_count"])))

# ---- I: the refusal path itself, on the stderr ARGO actually observed.
# A refusal is published exactly like a pass, so it has to be masked too.
argo_transport = ('Get "https://api.github.com/repos/%s/actions/runs?branch=%s&per_page=100": '
                  'dial tcp 140.82.121.5:443: connect: connection refused' % (REPO, BRANCH))
argo_404 = "gh: Not Found (HTTP 404)"
t_out, n_out = safe_err(argo_transport, 1), safe_err(argo_404, 1)
leaked = [w for w in (REPO, BRANCH, REPO.split("/")[-1], BRANCH.split("/")[-1]) if w and w in t_out]
check("I1 ARGO's fixture: a transport failure must not print the repository or the branch",
      not leaked and t_out == "gh failed, rc=1",
      "it prints %r; %d private name(s) survived" % (t_out, len(leaked)))
check("I2 and the HTTP status still comes through, so a refusal stays diagnosable",
      n_out == "gh failed, HTTP 404", "it prints %r" % n_out)

# I3: the ref is carried by the REASON TEXT, not only by a URL, and a shape allow-list lets
# it through. ARGO's fixtures, which are GitHub's own answers to made-up refs of a public
# repository (Research #971 8135531044; probe and log in ARGO-Library #436, run here on this
# file before the repair). The first line is one this script's own calls can produce: the
# workflow file is read with ?ref= head B and head F.
argo_refs = ["0123456789abcdef0123456789abcdef01234567", "SYNTH-PRIVATE-NAME",
             "synth/private/name"]
r_out = [(safe_err("gh: No commit found for the ref %s (HTTP 404)" % r, 1), r) for r in argo_refs]
check("I3 ARGO's fixtures: the reason text names the ref, so no part of it may survive "
      "either, and the status must still come through",
      all(o == "gh failed, HTTP 404" and r not in o for o, r in r_out),
      "it prints %s" % ", ".join(repr(o) for o, _ in r_out))

for mark, name, said in rows:
    print("  %s  %s  (%s)" % (mark, name, said))
print("subjects: three heads A, B, C on branch-1 and head F on branch-2 of a private "
      "repository; the symbol-to-identifier mapping is in ARGO-KOP, not here")
print("VERDICT=%s (%d arms, %d red)" % ("PASS" if not bad else "FAIL", len(rows), bad))
sys.exit(1 if bad else 0)
