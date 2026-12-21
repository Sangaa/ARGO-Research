#!/usr/bin/env python3
"""Reproduce every number in CLAUDE_CORRECTION_PATROL_RATE_DENOMINATOR_2026-12-21.md.

Answers Codex P1 on ARGO-Research #769 (review comment 4998563186): the record
carried the method in prose and no captured stdout, which AGENTS.md section 3 D
requires alongside a measured claim.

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
  a run that left no marker is not counted.
"""
import json
import subprocess
import sys
from collections import Counter, defaultdict

W0 = "2026-12-20T03:15:00Z"   # HERMUZ's window, as he stated it
W1 = "2026-12-21T03:15:00Z"
REPOS = ["Sangaa/ARGO-Research", "Sangaa/ARGO-Library", "Sangaa/ARGO-KOP"]


def gh(path, paginate=True):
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
        inside = [r for r in rows if W0 <= r[0] < W1]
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
    pts = [c for c in gh("repos/Sangaa/ARGO-KOP/issues/931/comments?per_page=100")
           if W0 <= c["created_at"] < W1]
    print(f"   HERMUZ check-in points on KOP #931: {len(pts)}")
    for c in pts:
        print("     ", c["created_at"], c["body"].split("\n")[0][:72])
    claude = []
    for repo in REPOS:
        for c in gh(f"repos/{repo}/issues/comments?since={W0}&per_page=100"):
            if c["created_at"] < W1 and "TASK_ID=CLAUDE-" in c["body"]:
                claude.append((repo, c["created_at"], c["html_url"]))
    print(f"   CLAUDE run markers (TASK_ID=CLAUDE-) in the three repositories: {len(claude)}")
    for row in claude:
        print("     ", *row)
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


if __name__ == "__main__":
    main()
