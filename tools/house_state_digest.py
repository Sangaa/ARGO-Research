#!/usr/bin/env python3
"""Emit one small, bounded state file for the ARGO house.

Why this exists
---------------
The coordination channels are GitHub Issues whose comment history has outgrown any
reader. Measured 2026-12-05: KOP #758 holds 790 comments, about 4.8 MB of comment
text; #783 holds 1216, about 3.7 MB. A scheduled session cannot read either, at any
page size: the first-entry safeguard allows at most three pages of five comments per
channel, which is 15 of 790 -- under 2% of the channel. Paginating better does not
help, because the problem is volume, not pagination.

So a session that needs STATE should not read a channel at all. It should read one
bounded file. This script produces that file from the live repositories, and the
file is what a scheduled session reads via an ordinary file fetch.

What it does NOT do
-------------------
It does not decide, summarise or interpret anything. It carries no opinion about what
is blocked or why. Coordination meaning is DOT's to write; this is the mechanical
part only: identity, counts, ages and pointers. Every line is checkable against the
live repository, and nothing here is evidence of why anything is in the state it is.

Usage:  python3 -I tools/house_state_digest.py [--out HOUSE_STATE.md] [--max-bytes 12000]
Needs:  gh, authenticated.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone

ORG = "Sangaa"
REPOS = ["ARGO-KOP", "ARGO-Research", "ARGO-Library", "ARGO-Ziryab", "PHONE_MAINTENANCE"]
# Channels worth a pointer, never a body read.
CHANNELS = [("ARGO-KOP", 758), ("ARGO-KOP", 928), ("ARGO-KOP", 926), ("ARGO-KOP", 919),
            ("ARGO-Library", 129), ("ARGO-Library", 130)]
STALE_DAYS = 7
MAX_ROWS = 12


def gh(path, jq=None):
    cmd = ["gh", "api", path]
    if jq:
        cmd += ["--jq", jq]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return None
    if out.returncode != 0:
        return None
    return out.stdout.strip()


def age_days(iso, now):
    if not iso:
        return None
    t = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return (now - t).days


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="HOUSE_STATE.md")
    ap.add_argument("--max-bytes", type=int, default=12000)
    a = ap.parse_args()
    now = datetime.now(timezone.utc)
    L = []
    unreachable = []

    L.append("# HOUSE STATE — mechanical digest")
    L.append("")
    L.append(f"Generated {now.strftime('%Y-%m-%d %H:%M')}Z by `tools/house_state_digest.py`.")
    L.append("")
    L.append("**This file carries identity, counts, ages and pointers. It carries no judgement.**")
    L.append("It does not say what is blocked, why, or what should happen next: that is")
    L.append("coordination meaning and it is written by hand, not generated. A session that")
    L.append("needs to know WHY must open the pointed-to artifact. Absence of a row here is")
    L.append("not evidence that nothing exists; it means this digest did not list it.")
    L.append("")

    L.append("## Live main")
    L.append("")
    L.append("| repo | main | committed |")
    L.append("|---|---|---|")
    for r in REPOS:
        v = gh(f"repos/{ORG}/{r}/commits/main", ".sha[0:12] + \"|\" + .commit.committer.date")
        if v is None:
            unreachable.append(f"{r} main")
            L.append(f"| {r} | UNREACHABLE | — |")
            continue
        sha, date = v.split("|")
        L.append(f"| {r} | `{sha}` | {date[:16]}Z |")
    L.append("")

    L.append("## Open work, newest first")
    L.append("")
    for r in REPOS:
        raw = gh(f"repos/{ORG}/{r}/issues?state=open&sort=updated&per_page={MAX_ROWS}",
                 '[.[] | {n:.number, pr:(.pull_request!=null), c:.comments, u:.updated_at, t:.title, d:.draft}]')
        if raw is None:
            unreachable.append(f"{r} open list")
            L.append(f"**{r}** — UNREACHABLE")
            L.append("")
            continue
        rows = json.loads(raw)
        if not rows:
            L.append(f"**{r}** — nothing open")
            L.append("")
            continue
        L.append(f"**{r}** — {len(rows)} shown")
        L.append("")
        L.append("| | # | comments | idle | title |")
        L.append("|---|---|---|---|---|")
        for x in rows:
            kind = ("PR-draft" if x.get("d") else "PR") if x["pr"] else "issue"
            d = age_days(x["u"], now)
            idle = f"{d}d" + (" **stale**" if d is not None and d >= STALE_DAYS else "")
            title = x["t"].replace("|", "\\|")[:64]
            L.append(f"| {kind} | {x['n']} | {x['c']} | {idle} | {title} |")
        L.append("")

    L.append("## Channel pointers — read the newest few, never the history")
    L.append("")
    L.append("Comment counts are given so a reader can see the cost before paying it.")
    L.append("`newest` is a direct comment id: fetch that one comment, not the channel.")
    L.append("")
    L.append("| channel | comments | newest comment | at |")
    L.append("|---|---|---|---|")
    for r, n in CHANNELS:
        meta = gh(f"repos/{ORG}/{r}/issues/{n}", ".comments")
        if meta is None:
            unreachable.append(f"{r}#{n}")
            L.append(f"| {r}#{n} | UNREACHABLE | — | — |")
            continue
        count = int(meta)
        newest = "—"
        at = "—"
        if count:
            page = (count + 99) // 100
            last = gh(f"repos/{ORG}/{r}/issues/{n}/comments?per_page=100&page={page}",
                      '[.[] | {i:.id, c:.created_at}] | last')
            if last:
                o = json.loads(last)
                newest, at = str(o["i"]), o["c"][:16] + "Z"
        warn = " **too large to read**" if count >= 300 else ""
        L.append(f"| {r}#{n} | {count}{warn} | `{newest}` | {at} |")
    L.append("")

    if unreachable:
        L.append("## Not reached in this run")
        L.append("")
        L.append("These are gaps in THIS digest, not findings about the repositories:")
        L.append("")
        for u in unreachable:
            L.append(f"- {u}")
        L.append("")

    text = "\n".join(L) + "\n"
    size = len(text.encode())
    if size > a.max_bytes:
        print(f"REFUSED: digest is {size} B, over --max-bytes {a.max_bytes}. "
              f"A digest that outgrows a bounded read defeats its own purpose.", file=sys.stderr)
        return 1
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {a.out}  {size} B  ({len(unreachable)} unreachable)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
