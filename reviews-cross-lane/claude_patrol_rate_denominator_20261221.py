#!/usr/bin/env python3
"""Reproduce every number in CLAUDE_CORRECTION_PATROL_RATE_DENOMINATOR_2026-12-21.md.

Answers Codex P1 on ARGO-Research #769 (review comment 4998563186): the record
carried the method in prose and no captured stdout, which AGENTS.md section 3 D
requires alongside a measured claim.

Revised after three further Codex findings on #770, all correct and all
reproduced: no comment body is printed, because KOP is private and this log is
public (P1, 4998675037); every comment request carries `since` and the helper
refuses one that does not, instead of paginating a whole channel (P1,
4998675045); and the CLAUDE scan bounds created_at on BOTH sides, because
`since` filters on updated time (P2, 4998675051).

Revised again after HERMUZ's mutation probe on #771 (2026-12-21T08:57Z): three
of the five guards he mutated survived an ALL_PASS selftest, because the arms
carried their own copies of the predicates and never called the code main()
runs. The window predicate and the bounded-retrieval guard now exist in one
place each, and A4 drives main() itself against a stub and reads its stdout.

Revised a fourth time after HERMUZ's second probe, on #788
(2026-12-21T18:55Z), reproduced before it was accepted. He mutated the file
that repair produced and four weakenings survived ALL_PASS. One of them is the
reason this record exists: section 1 still wrote the window bound a second time,
inline, and with its lower bound dropped the stub reported HERMUZ's numerator as
6 and his rate as 6.00 instead of 3 and 3.00, because no arm looked at either
number. The other three were conjuncts with nothing in the fixture to decide
them: nothing sat past W1 in any channel, and the only non-hermuz branch was
unmerged. The bound now lives in in_window_ts() alone, the fixture carries an
element past W1 in every channel and a merged non-hermuz branch, and A4 asserts
the numerator, the rate, the per-seat row and the window total.

Run:  python3 -I reviews-cross-lane/claude_patrol_rate_denominator_20261221.py
Needs: `gh` authenticated for the three Sangaa repositories. Read-only; it opens
no branch, writes no file and posts nothing.

WHAT IS MEASURED
  1. merged PRs per seat in HERMUZ's window, per repository, by head.ref prefix
  2. HERMUZ's own run markers on KOP #931 in the same window
  3. CLAUDE's run markers (TASK_ID=CLAUDE-...) in the three repositories, same window
  4. ARGO-Research merges per calendar day, and the count on 12-21 up to 03:15Z
  5. the first merge inside the window, and the window total
METHOD
  Full pagination of /repos/{o}/{r}/pulls?state=closed (gh api --paginate),
  filtered on merged_at inside [W0, W1) and on head.ref's prefix before "/".
  Comment scans use /issues/comments?since= and /issues/931/comments, paginated.
LIMIT
  A merge is not the only output of a run, and the seat that produced a merge is
  taken from the branch prefix, not from a run id: no merge here is attributed to
  the run that produced it. Run counts from comment markers are BOUNDED_PROXY —
  a run that left no marker is not counted. The #931 denominator counts ANY
  comment in the window, so a message that is not a run (one seat addressing
  another in that channel) counts as one; HERMUZ's window held five patrol
  markers and nothing else, but on a busier window the proxy over-counts and the
  rate it feeds is therefore a LOWER bound (HERMUZ, Research #771, 08:57Z). The
  per-class breakdown printed beside the count is what shows this.
"""
import contextlib
import io
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict

SCHEDULED = re.compile(r"دورية مجدولة|scheduled (?:round|cycle|patrol)")
INTERACTIVE = re.compile(r"جلسة تفاعلية|interactive session")


def classify(body):
    """An activity class, never a quotation. Returns a fixed label only."""
    if SCHEDULED.search(body):
        return "SCHEDULED_ROUND"
    if INTERACTIVE.search(body):
        return "INTERACTIVE_SESSION"
    return "UNCLASSIFIED"

W0 = "2026-12-20T03:15:00Z"   # HERMUZ's window, as he stated it
W1 = "2026-12-21T03:15:00Z"
REPOS = ["Sangaa/ARGO-Research", "Sangaa/ARGO-Library", "Sangaa/ARGO-KOP"]


def in_window_ts(ts):
    """The window bound itself, in ONE place: both sides, because `since`
    filters on UPDATED time (Codex P2 on #770, 4998675051). Every window
    decision in this file goes through here — the comment scans through
    in_window() below and the merge census in section 1 through this function
    directly. Section 1 carried its own inline copy of the bound until HERMUZ
    mutated it on Research #788 (2026-12-21T18:55Z): dropping the lower bound
    there doubled HERMUZ's numerator to 6 and his rate to 6.00, the two numbers
    this whole record exists to correct, while the self-test still printed
    ALL_PASS."""
    return W0 <= ts < W1


def in_window(c):
    """The same bound, for an API object with a created_at. A copy of this
    condition written inside a test arm guards the copy, not the tool —
    HERMUZ, Research #771, 2026-12-21T08:57Z."""
    return in_window_ts(c["created_at"])


def check_bounded(path):
    """Refuse a comment request with no `since`, so pagination covers the window
    and never a channel's whole history (AGENTS.md section 1, bounded retrieval;
    Codex P1 on #770, 4998675045). One copy, shared by gh() and by the stub the
    selftest drives main() with."""
    if "/comments" in path and "since=" not in path:
        raise ValueError("BOUNDED_RETRIEVAL: a comment path needs since=")


def gh(path, paginate=True):
    """One bounded request set, through the shared guard above."""
    check_bounded(path)
    cmd = ["gh", "api", path] + (["--paginate"] if paginate else [])
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    # --paginate concatenates JSON arrays; split them back apart
    items, dec, i = [], json.JSONDecoder(), 0
    while i < len(out):
        while i < len(out) and out[i] in " \n\r\t":
            i += 1
        if i >= len(out):
            break
        obj, i = dec.raw_decode(out, i)
        items.extend(obj) if isinstance(obj, list) else items.append(obj)
    return items


def merged_prs(repo):
    rows = []
    for pr in gh(f"repos/{repo}/pulls?state=closed&per_page=100"):
        if pr.get("merged_at"):
            rows.append((pr["merged_at"], pr["head"]["ref"], pr["number"]))
    return rows


def main():
    print("== ENVIRONMENT")
    print("python  ", sys.version.split()[0], sys.platform)
    print("gh      ", subprocess.run(["gh", "--version"], capture_output=True,
                                     text=True).stdout.split("\n")[0])
    print("utc now ", subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"],
                                     capture_output=True, text=True).stdout.strip())
    for repo in REPOS:
        sha = gh(f"repos/{repo}/commits/main", paginate=False)[0]["sha"]
        print(f"live main {repo:26s} {sha}")
    print(f"window   [{W0}, {W1})")

    print("\n== 1. MERGES PER SEAT IN THE WINDOW (MEASURED)")
    totals = Counter()
    hermuz = defaultdict(list)
    for repo in REPOS:
        rows = merged_prs(repo)
        inside = [r for r in rows if in_window_ts(r[0])]
        per = Counter(ref.split("/")[0] for _, ref, _ in inside)
        print(f"-- {repo}: {len(rows)} merged PRs in all, {len(inside)} in the window")
        for seat, n in sorted(per.items(), key=lambda kv: (-kv[1], kv[0])):
            print(f"     {seat:10s} {n}")
        for when, ref, num in inside:
            if ref.startswith("hermuz/"):
                hermuz[repo].append(num)
        totals[repo] = len(inside)
        if repo.endswith("ARGO-Research"):
            research_rows = rows
            research_inside = inside

    print("\n== 2. HERMUZ'S NUMERATOR, BY PR NUMBER (MEASURED)")
    tot = 0
    for repo in REPOS:
        nums = sorted(hermuz[repo], reverse=True)
        tot += len(nums)
        print(f"   {repo:26s} {len(nums):2d}  {nums}")
    print(f"   three repositories together: {tot}")

    print("\n== 3. RUN MARKERS IN THE WINDOW (BOUNDED_PROXY)")
    print("   fields published per marker: timestamp, comment id, activity class.")
    print("   No comment body is printed. KOP is a PRIVATE repository and this log")
    print("   is published in a PUBLIC one (AGENTS.md section 3 F; Codex P1 on #770,")
    print("   4998675037). The class is derived from the body and the body stays there.")
    pts = [c for c in gh(f"repos/Sangaa/ARGO-KOP/issues/931/comments?since={W0}&per_page=100")
           if in_window(c)]
    print(f"   HERMUZ check-in points on KOP #931: {len(pts)}")
    for c in pts:
        print(f"      {c['created_at']}  id={c['id']}  {classify(c['body'])}")
    by_class = Counter(classify(c["body"]) for c in pts)
    print("     ", dict(by_class))
    claude = []
    for repo in REPOS:
        for c in gh(f"repos/{repo}/issues/comments?since={W0}&per_page=100"):
            # BOTH bounds on created_at: `since` filters on UPDATED time, so a
            # marker written before the window and edited inside it comes back
            # from the API and would otherwise be counted (Codex P2 on #770,
            # 4998675051). The HERMUZ scan above always had both bounds; this
            # one had only the upper, and the asymmetry ran in the direction
            # that flattered this seat's own row.
            if in_window(c) and "TASK_ID=CLAUDE-" in c["body"]:
                claude.append((repo, c["created_at"], c["id"]))
    print(f"   CLAUDE run markers (TASK_ID=CLAUDE-) in the three repositories: {len(claude)}")
    for repo, when, cid in claude:
        print(f"      {repo:26s} {when}  id={cid}")
    print("   -> CLAUDE's denominator: UNAVAILABLE. Branch labels do not stand in;")
    print("      they are per task, several to a run, so they bound runs from above only.")

    print("\n== 4. RATES (DERIVED; see LIMIT in the docstring)")
    runs = len(pts)
    print(f"   HERMUZ, ARGO-Research      {len(hermuz['Sangaa/ARGO-Research'])}/{runs}"
          f" = {len(hermuz['Sangaa/ARGO-Research'])/runs:.2f}")
    print(f"   HERMUZ, three repositories {tot}/{runs} = {tot/runs:.2f}")
    print("   the published 0.25 divided the same numerator by 24 assumed hourly runs")

    print("\n== 5. ARGO-RESEARCH SHAPE OF THE WINDOW (MEASURED)")
    print("   window total:", totals["Sangaa/ARGO-Research"])
    print("   first merge inside the window:", min(w for w, _, _ in research_inside))
    days = Counter(w.split("T")[0] for w, _, _ in research_rows)
    for d in ("2026-12-18", "2026-12-19", "2026-12-20", "2026-12-21"):
        print(f"   {d}: {days.get(d, 0)}")
    early = sum(1 for w, _, _ in research_rows
                if "2026-12-21T00:00" <= w < "2026-12-21T03:15")
    print(f"   2026-12-21 up to 03:15Z: {early}   (the record it corrects said 32)")


def selftest():
    """Four offline arms, so the repaired defects cannot come back quietly.
    Each must FAIL on the old behaviour and PASS on the current one. A4 exists
    because the first three guarded their own copies of the predicates rather
    than the code main() runs (HERMUZ, Research #771, 2026-12-21T08:57Z)."""
    print("== 0. SELFTEST (offline; #770 Codex findings, plus HERMUZ on #771)")
    ok = True

    # A1 (P2 4998675051): `since` filters on UPDATED time. A marker created
    # before the window and edited inside it is returned by the API. This calls
    # in_window(), the predicate main() calls; it no longer re-writes it here.
    stale = {"created_at": "2026-12-19T10:00:00Z", "updated_at": "2026-12-21T02:00:00Z",
             "body": "TASK_ID=CLAUDE-CYCLE-20261219-xxxx"}
    fresh = {"created_at": "2026-12-20T07:00:00Z", "updated_at": "2026-12-20T07:00:00Z",
             "body": "TASK_ID=CLAUDE-CYCLE-20261220-0700"}
    later = {"created_at": "2026-12-21T05:00:00Z", "updated_at": "2026-12-21T05:00:00Z",
             "body": "TASK_ID=CLAUDE-CYCLE-20261221-0500"}
    a1 = (not in_window(stale)) and in_window(fresh) and not in_window(later)
    print(f"   A1 shipped in_window(): edited-older marker counted="
          f"{in_window(stale)}, in-window marker counted={in_window(fresh)}, "
          f"past-W1 marker counted={in_window(later)} -> "
          f"{'PASS' if a1 else 'FAIL'}")
    ok &= a1

    # A2 (P1 4998675045): a comment request without `since` must be refused,
    # not silently paginated over a whole channel.
    try:
        gh("repos/Sangaa/ARGO-KOP/issues/931/comments?per_page=100")
        a2 = False
    except ValueError as exc:
        a2 = "BOUNDED_RETRIEVAL" in str(exc)
    print(f"   A2 unbounded comment path refused: {'PASS' if a2 else 'FAIL'}")
    ok &= a2

    # A3 (P1 4998675037): the classifier returns a label, never body text.
    probe = "# HERMUZ | 2026-12-21 (00:53 القاهرة، دورية مجدولة) | some private text"
    label = classify(probe)
    a3 = label == "SCHEDULED_ROUND" and label not in probe and "private" not in label
    print(f"   A3 classifier emits a label, not an excerpt: {label} -> "
          f"{'PASS' if a3 else 'FAIL'}")
    ok &= a3

    # A4 — HERMUZ, Research #771, 2026-12-21T08:57Z, and his fixture shape.
    # A1 to A3 test predicates and the classifier. None of them ran the code
    # main() runs, so in his probe M1 (lower bound, CLAUDE scan), M2 (lower
    # bound, #931 scan) and M5 (print the label, not the body) all SURVIVED
    # while the log still said ALL_PASS. Reproduced here before being accepted:
    # 2 caught, 3 not caught, of 5. This arm drives main() itself against a
    # stub repository and asserts on its real stdout. Its fourth check was
    # itself vacuous until Codex measured it on #788; see below.
    PRIV = "ZZ-PRIVATE-BODY-ZZ"

    def stub(path, paginate=True):
        check_bounded(path)                      # the shipped guard, not a copy
        if "/commits/main" in path:
            return [{"sha": "0" * 40}]
        if "state=closed" in path:
            return [
                {"merged_at": "2026-12-20T04:00:00Z",
                 "head": {"ref": "hermuz/in-window"}, "number": 1},
                {"merged_at": "2026-12-19T04:00:00Z",
                 "head": {"ref": "hermuz/before-window"}, "number": 2},
                {"merged_at": None, "head": {"ref": "claude/never-merged"},
                 "number": 3},
                # HERMUZ, #788 18:55Z: nothing sat past W1, so removing the
                # upper bound changed no printed number; and the only
                # non-hermuz branch was unmerged, so removing the prefix
                # filter changed none either.
                {"merged_at": "2026-12-21T04:00:00Z",
                 "head": {"ref": "hermuz/after-window"}, "number": 4},
                {"merged_at": "2026-12-20T06:00:00Z",
                 "head": {"ref": "claude/in-window-merged"}, "number": 5},
            ]
        if "/issues/931/comments" in path:
            return [
                {"created_at": "2026-12-20T05:00:00Z", "id": 11,
                 "updated_at": "2026-12-20T05:00:00Z",
                 "body": PRIV + " دورية مجدولة"},
                {"created_at": "2026-12-19T05:00:00Z", "id": 12,
                 "updated_at": "2026-12-20T06:00:00Z",   # edited into the window
                 "body": PRIV + " دورية مجدولة"},
                {"created_at": "2026-12-21T05:00:00Z", "id": 13,   # past W1
                 "updated_at": "2026-12-21T05:00:00Z",
                 "body": PRIV + " دورية مجدولة"},
            ]
        if "/issues/comments" in path:
            return [
                {"created_at": "2026-12-20T07:00:00Z", "id": 21,
                 "updated_at": "2026-12-20T07:00:00Z",
                 "body": "TASK_ID=CLAUDE-CYCLE-20261220-0700 " + PRIV},
                {"created_at": "2026-12-19T10:00:00Z", "id": 22,
                 "updated_at": "2026-12-21T02:00:00Z",   # edited into the window
                 "body": "TASK_ID=CLAUDE-CYCLE-20261219-xxxx " + PRIV},
                {"created_at": "2026-12-21T06:00:00Z", "id": 23,   # past W1
                 "updated_at": "2026-12-21T06:00:00Z",
                 "body": "TASK_ID=CLAUDE-CYCLE-20261221-0600 " + PRIV},
            ]
        raise AssertionError("stub: unexpected path " + path)

    buf, real_gh = io.StringIO(), globals()["gh"]
    globals()["gh"] = stub
    try:
        with contextlib.redirect_stdout(buf):
            main()
        out, crash = buf.getvalue(), None
    except Exception as exc:                     # a crash FAILS the arm
        out, crash = buf.getvalue(), f"{type(exc).__name__}: {exc}"
    finally:
        globals()["gh"] = real_gh

    # HERMUZ, Research #788 (7926327842) and his probe of 2026-12-21T2053Z,
    # reproduced here before it was accepted: four of these checks read a number
    # as a SUBSTRING, so "KOP #931: 1" is satisfied by "KOP #931: 10". He
    # multiplied each printed number by 10 and the self-test still said
    # ALL_PASS, on all four (his M5-M8), after confirming the printed number had
    # actually changed. A number checked as a substring establishes what the
    # number STARTS WITH. So every number below is now read the way the per-seat
    # row already was -- the whole line, split into tokens, compared for
    # equality -- which is his own proposed repair.
    def line(*tokens):
        return any(ln.split() == list(tokens) for ln in out.splitlines())

    checks = {
        "no comment body in the log": crash is None and PRIV not in out,
        "edited-in #931 comment not counted":
            line("HERMUZ", "check-in", "points", "on", "KOP", "#931:", "1")
            and "id=12" not in out,
        "edited-in CLAUDE marker not counted":
            line("CLAUDE", "run", "markers", "(TASK_ID=CLAUDE-)", "in", "the",
                 "three", "repositories:", "3") and "id=22" not in out,
        # Codex P2 on #788 (5005196051), reproduced before being accepted: the
        # first version of this check looked for "SCHEDULED_ROUND" anywhere in
        # the output, and that token is also in the `by_class` summary line --
        # so deleting the whole `for c in pts` marker loop left A4 all-true and
        # SELFTEST=ALL_PASS, and the privacy assertion passed vacuously over an
        # output with no marker record in it at all. The non-vacuity guard had
        # the defect it was written to stop. It now requires ONE LINE carrying
        # the fixture's whole record -- timestamp, comment id and class -- which
        # the summary line cannot satisfy.
        "a whole marker record is printed": any(
            "2026-12-20T05:00:00Z" in ln and "id=11" in ln
            and "SCHEDULED_ROUND" in ln for ln in out.splitlines()),
        # HERMUZ, Research #788, 2026-12-21T18:55Z, reproduced here before it
        # was accepted: no check looked at HERMUZ's numerator or his rate, the
        # two numbers this record exists to correct. With the inline lower
        # bound dropped from section 1 the stub printed "together: 6" and
        # "6/1 = 6.00" and the self-test still said ALL_PASS. These two lines
        # now carry the fixture's exact answer: one merged hermuz/ branch
        # inside the window per repository, three together, over one check-in
        # point.
        "the numerator is window- and prefix-bound":
            line("three", "repositories", "together:", "3"),
        "the rate divides that bound numerator":
            line("HERMUZ,", "three", "repositories", "3/1", "=", "3.00"),
        # The non-hermuz merge inside the window is counted once in section 1
        # and never in section 2 -- the prefix filter had nothing to decide
        # while the fixture's only other branch was unmerged (his M9).
        "the per-seat row counts the non-hermuz merge":
            any(ln.split() == ["claude", "1"] for ln in out.splitlines()),
        # The element past W1 is what makes the upper bound falsifiable; before
        # it, removing `< W1` changed no printed number (his M2 and M8).
        "the window total and its first merge are bound":
            line("window", "total:", "2")
            and line("first", "merge", "inside", "the", "window:",
                     "2026-12-20T04:00:00Z"),
    }
    a4 = crash is None and all(checks.values())
    print(f"   A4 main() on a stub (HERMUZ #771 08:57Z): "
          f"{ {k: v for k, v in checks.items()} } "
          f"{'' if crash is None else '[CRASHED ' + crash + ']'} -> "
          f"{'PASS' if a4 else 'FAIL'}")
    ok &= a4

    print(f"   SELFTEST={'ALL_PASS' if ok else 'FAILED'}")
    return ok


if __name__ == "__main__":
    if not selftest():
        sys.exit(1)
    print()
    main()
