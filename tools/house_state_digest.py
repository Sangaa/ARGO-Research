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

Freshness
---------
A committed digest is stale the moment a repository moves, and the house's own entry
contract is explicit that a disclaimer does not make stale evidence current. So this
file is NOT a current-state claim and must never be read as one. It is a bounded
INDEX, and its currency is established by re-checking it, not by its own timestamp.

Every digest therefore carries its cheap invariants -- one main SHA per repository
and one comment count per channel -- as machine-readable JSON, and this script's
`--verify` mode re-reads exactly those -- one small call each -- and exits non-zero
when any has moved, naming what changed. A session may use the digest for a
current-state answer only after `--verify` passes. If it cannot run `--verify`, the
digest is history and must be reported as history.

Usage:  python3 -I tools/house_state_digest.py [--out HOUSE_STATE.md] [--max-bytes 12000]
        python3 -I tools/house_state_digest.py --verify HOUSE_STATE.md
Needs:  gh, authenticated.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone

ORG = "Sangaa"
# repository -> the ref the path owners declared as operational. NOT the default branch:
# DOT verified (ARGO-KOP #928, 2026-12-05) that of the seven repositories in SEMER's task,
# one has a default branch of `code-only` and not `main`, and warned that a default branch
# must not be assumed to be the authorized operational ref. So this is recorded by hand.
# An unreachable ref is reported as UNREACHABLE and is NEVER evidence of no activity.
REPOS = {
    # The seven repositories of this house, named by the Owner on 2026-12-08. Everything
    # else under the organization is old work, experiments, or Ahmed's, and is out of scope.
    "ARGO-KOP": "main",
    "ARGO-Research": "main",
    "ARGO-Library": "main",
    "PHONE_MAINTENANCE": "main",
    "ARGO-Ziryab": "main",
    "ZIRYAB_STUDIO": "main",
    # BASIRA_CAMERA's operational ref is NOT `main`: its default branch is `code-only`.
    # That is the case WASL warned about (ARGO-KOP #928, 2026-12-07) -- a default branch
    # must not be assumed to be the authorized operational ref, and an unreachable ref must
    # never be read as absence of activity. Listing it is scope only: the digest reads a
    # head. BASIRA's WORK is paused by the Owner and nothing here resumes or touches it.
    "BASIRA_CAMERA": "code-only",
}
# This list is maintained by hand because the session cannot enumerate the organization's
# repositories, and a wrong list is silent: a report of "no activity in X" built on a tool
# that does not track X measures nothing. On 2026-12-08 this file tracked five of the seven
# and the two it missed were the two that had been quietest -- which is the direction that
# makes the error invisible.
# Channels worth a pointer, never a body read.
CHANNELS = [("ARGO-KOP", 758), ("ARGO-KOP", 928), ("ARGO-KOP", 926), ("ARGO-KOP", 919),
            ("ARGO-Library", 129), ("ARGO-Library", 130)]
PAGE = 5          # bounded retrieval: never ask for more comments than needed to read one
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


def verify(path, now):
    """Re-read only the invariants. Exit 0 if nothing moved, 2 if something did, 1 if unusable."""
    try:
        doc = open(path, encoding="utf-8").read()
    except OSError as e:
        print(f"UNUSABLE: cannot read {path}: {e}", file=sys.stderr)
        return 1
    m = re.search(r"## Invariants for `--verify`.*?```json\n(.*?)\n```", doc, re.S)
    if not m:
        print("UNUSABLE: no invariant block. This digest cannot be verified, so it is "
              "history, not current state.", file=sys.stderr)
        return 1
    try:
        inv = json.loads(m.group(1))
    except ValueError as e:
        print(f"UNUSABLE: invariant block is not valid JSON: {e}", file=sys.stderr)
        return 1

    # HERMUZ, same review: a top-level list or null raised on .get instead of being
    # refused in a controlled way. A malformed file is refused, never partly trusted.
    if not isinstance(inv, dict):
        print(f"UNUSABLE: the invariant block is a {type(inv).__name__}, not an object. "
              f"Treat as history.", file=sys.stderr)
        return 1
    heads, channels = inv.get("heads") or {}, inv.get("channels") or {}
    if not isinstance(heads, dict) or not isinstance(channels, dict):
        print("UNUSABLE: invariant block is malformed. Treat as history.", file=sys.stderr)
        return 1
    # DOT/WASL, ARGO-KOP #928, 2026-12-05: empty or missing maps previously returned CURRENT
    # after zero calls -- a check that passes having checked nothing. Fail closed instead.
    if not heads or not channels:
        print(f"UNUSABLE: degenerate invariant set ({len(heads)} refs, {len(channels)} "
              f"channels). A verify that checks nothing must not report CURRENT. "
              f"Regenerate the digest.", file=sys.stderr)
        return 1

    # HERMUZ, ARGO-KOP #928, 2026-12-07, free-invention lab: testing the sensitivity of the
    # conditions that exist can never reveal a condition that is absent -- he deleted one
    # condition from a verifier, watched the remaining four pass their sensitivity tests
    # completely, and the verifier still admitted false evidence. His fix is a reference
    # that fixes the expected result from OUTSIDE the checker's own logic.
    #
    # Applied here. Until now `verify` took its scope from the digest's own invariant block,
    # so a digest covering one repository out of five and one channel out of six returned
    # CURRENT after two calls -- every invariant it declared was genuinely unchanged, and the
    # answer was still worthless. Fixing the empty case left the partial case wide open.
    # The reference this file does not own is the generator's own configuration.
    expected_heads = {f"{r}@{ref}" for r, ref in REPOS.items()}
    expected_channels = {f"{r}#{n}" for r, n in CHANNELS}
    missing = (expected_heads - set(heads)) | (expected_channels - set(channels))
    unknown = (set(heads) - expected_heads) | (set(channels) - expected_channels)
    if missing:
        print(f"UNUSABLE: the digest covers {len(heads) + len(channels)} of "
              f"{len(expected_heads) + len(expected_channels)} invariants this tool tracks. "
              f"Every invariant it does declare may be unchanged and the answer still be "
              f"worthless. Missing: " + ", ".join(sorted(missing)) +
              ". Regenerate, or correct REPOS/CHANNELS if the scope really did shrink.",
              file=sys.stderr)
        return 1
    if unknown:
        # HERMUZ, ARGO-KOP #928, 2026-12-08: this branch used to print that unknown keys
        # "will not be checked" and then the loops below iterated every key, unknown ones
        # included. Two faults in one: the file under inspection could add network scope
        # of its own choosing, and the final CURRENT line claimed the scope matched this
        # tool's configuration when it did not. The message described a behaviour the code
        # did not have -- the same shape as the defects this tool exists to catch.
        # Fail closed, before any call is made.
        print("UNUSABLE: the digest declares invariants outside this tool's configuration: "
              + ", ".join(sorted(unknown)) +
              ". It was written by a different configuration, and a file under inspection "
              "does not get to widen this tool's scope. No request was made. Verify it with "
              "the tool that wrote it, or add these to REPOS/CHANNELS deliberately.",
              file=sys.stderr)
        return 1

    # SEMER, ARGO-KOP #928, 2026-12-12: the key set and the map types were validated,
    # the individual VALUES were not, and the channel comparison coerced them:
    # `int(live) != int(count)`. She ran the expression on six values -- count=5.9
    # and count='5' and count=True all compared EQUAL to live='5' and reported
    # unchanged, while count='x' and count=None raised ValueError and TypeError as a
    # traceback instead of a controlled refusal. A float that rounds to the right
    # integer is not the right integer, and a traceback is not a verdict.
    #
    # Her finding named the channels. The heads map had the sibling defect and she did
    # not have to find it twice: `live != sha` does not coerce, so a malformed sha --
    # an int, a bool, None -- compares unequal to a real one and is reported as STALE.
    # A stored value this tool cannot read is UNUSABLE, never "something moved".
    #
    # Both are refused BEFORE any network read, as she asked, so a malformed digest
    # costs no calls.
    bad = []
    for key, sha in sorted(heads.items()):
        if type(sha) is not str or not re.fullmatch(r"[0-9a-f]{7,40}", sha):
            bad.append(f"heads[{key!r}] = {sha!r} ({type(sha).__name__}); "
                       f"expected a lowercase hex commit sha")
    for key, count in sorted(channels.items()):
        # type(x) is int rather than isinstance: bool is a subclass of int, and True
        # is not a comment count. isinstance would have admitted it.
        if type(count) is not int or count < 0:
            bad.append(f"channels[{key!r}] = {count!r} ({type(count).__name__}); "
                       f"expected a non-negative int")
    if bad:
        print("UNUSABLE: stored invariant values this tool cannot compare. No request was "
              "made. A value it must coerce to compare is a value it cannot verify:",
              file=sys.stderr)
        for x in bad:
            print(f"  {x}", file=sys.stderr)
        print("Regenerate the digest. Treat this file as history.", file=sys.stderr)
        return 1

    moved, unchecked, calls = [], [], 0
    for key, sha in sorted(heads.items()):
        r, _, ref = key.partition("@")
        ref = ref or "main"
        live = gh(f"repos/{ORG}/{r}/commits/{ref}", ".sha[0:12]")
        calls += 1
        if live is None:
            # An unreachable ref is an unchecked invariant. It is never "no activity".
            unchecked.append(f"{r}@{ref}")
        elif live != sha:
            moved.append(f"{r}@{ref}: {sha} -> {live}")
    for key, count in sorted(channels.items()):
        r, _, n = key.partition("#")
        live = gh(f"repos/{ORG}/{r}/issues/{n}", ".comments")
        calls += 1
        if live is None:
            unchecked.append(key)
        elif int(live) != count:
            # `count` is now guaranteed a non-negative int by the check above, so only
            # the live value -- which arrives as text from the API -- is converted. The
            # old `int(count)` was the coercion SEMER's controls walked through.
            moved.append(f"{key}: {count} -> {live} comments")

    gen = inv.get("generated", "?")
    if unchecked:
        print("STALE-UNKNOWN: could not check " + ", ".join(unchecked) +
              ". An unchecked invariant is not a passing check; treat as history.", file=sys.stderr)
        return 2
    if moved:
        print(f"STALE: generated {gen}; {len(moved)} invariant(s) moved:", file=sys.stderr)
        for x in moved:
            print(f"  {x}", file=sys.stderr)
        print("Regenerate before any current-state claim.", file=sys.stderr)
        return 2
    checked = len(heads) + len(channels)
    if calls != checked or calls == 0:
        print(f"UNUSABLE: made {calls} calls for {checked} invariants. A verify whose work "
              f"does not match its claim must not report CURRENT.", file=sys.stderr)
        return 1
    print(f"CURRENT: all {checked} invariants unchanged since {gen}, and the digest's "
          f"scope matches this tool's configuration "
          f"({calls} calls). This says the counters have not moved. It does NOT say the "
          f"digest was complete when written -- check its 'Not reached in this run' "
          f"section for pointers that failed to read. See also 'What --verify cannot see'.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="HOUSE_STATE.md")
    ap.add_argument("--max-bytes", type=int, default=12000)
    ap.add_argument("--verify", metavar="DIGEST",
                    help="re-check an existing digest's invariants; 0=current, 2=stale")
    a = ap.parse_args()
    now = datetime.now(timezone.utc)
    if a.verify:
        return verify(a.verify, now)
    L = []
    unreachable = []
    inv_heads, inv_channels = {}, {}

    L.append("# HOUSE STATE — mechanical digest")
    L.append("")
    L.append(f"Generated {now.strftime('%Y-%m-%d %H:%M')}Z by `tools/house_state_digest.py`.")
    L.append("")
    L.append("**This is a bounded INDEX, not a current-state claim.** Re-check it before using")
    L.append("it to answer anything about now:")
    L.append("")
    L.append("```")
    L.append("python3 -I tools/house_state_digest.py --verify <this file>")
    L.append("```")
    L.append("")
    # Derived from the configuration, which is known here. An earlier version computed it
    # from inv_heads/inv_channels, which are still empty at this point in the build and so
    # printed "0 small calls" -- a wrong number that looks computed is worse than a wrong
    # number that looks written, because nobody re-checks the first kind.
    L.append(f"That re-reads only the invariants below -- "
             f"{len(REPOS) + len(CHANNELS)} small calls, one each. It exits 0")
    L.append("when nothing has moved and non-zero when something has, naming what. Without a")
    L.append("passing verify, this file is history and must be reported as history. A")
    L.append("timestamp is not freshness.")
    L.append("")
    L.append("**It carries identity, counts, ages and pointers, and no judgement.** It does not")
    L.append("say what is blocked, why, or what should happen next: that is coordination")
    L.append("meaning, written by hand, not generated. A session that needs to know WHY must")
    L.append("open the pointed-to artifact. Absence of a row is not evidence that nothing")
    L.append("exists; it means this digest did not list it.")
    L.append("")
    L.append(f"**Coverage:** the {len(REPOS)} repositories and {len(CHANNELS)} channels named in this")
    L.append("file's own constants, and nothing else. Repository enumeration is not available")
    L.append("to the generating session, so this list is maintained by hand: a repository that")
    L.append("belongs in a review and is missing here is a declared gap in coverage, not an")
    L.append("absence of work. Extend `REPOS` / `CHANNELS` rather than inferring from silence.")
    L.append("")

    L.append("## Tracked refs")
    L.append("")
    L.append("| repo | tracked ref | head | committed |")
    L.append("|---|---|---|---|")
    for r, ref in REPOS.items():
        v = gh(f"repos/{ORG}/{r}/commits/{ref}", ".sha[0:12] + \"|\" + .commit.committer.date")
        if v is None:
            unreachable.append(f"{r} ({ref})")
            L.append(f"| {r} | `{ref}` | UNREACHABLE | — |")
            continue
        sha, date = v.split("|")
        inv_heads[f"{r}@{ref}"] = sha
        L.append(f"| {r} | `{ref}` | `{sha}` | {date[:16]}Z |")
    L.append("")

    L.append("## Open work, newest first")
    L.append("")
    for r in REPOS:  # dict iteration yields repository names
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
        inv_channels[f"{r}#{n}"] = count
        # WASL, ARGO-KOP #928, 2026-12-07: a failed second read used to render as a bare
        # dash with no entry in "Not reached", so a gap in the digest was indistinguishable
        # from a channel that genuinely has no comments -- and `--verify` returned CURRENT
        # either way, because the counter had not moved. Completeness of the read indicators
        # is not the same thing as stability of the counter. An unread pointer is now said.
        newest = "none yet"   # legitimate: the channel has no comments
        at = "—"
        if count:
            newest = "UNREAD"
            # HERMUZ, same review: the house's bounded-retrieval rule withdraws bulk
            # fetching, and this asked for 100 comments to read one. A page of five
            # reaches the same last comment: at 795 comments that is page 159, at 1216
            # it is page 244. The projection and the race qualification are unchanged --
            # a comment added between the count and this call moves the last page.
            page = (count + PAGE - 1) // PAGE
            last = gh(f"repos/{ORG}/{r}/issues/{n}/comments?per_page={PAGE}&page={page}",
                      '[.[] | {i:.id, c:.created_at}] | last')
            # SEMER, ARGO-KOP #928, 2026-12-08: a nonzero count with an empty or missing
            # result must be REPORTED. `jq ... | last` on an empty page yields the string
            # "null", which is truthy -- the old code then indexed None and crashed. A
            # deleted comment between the count and this call is enough to produce it.
            o = None
            if last:
                try:
                    o = json.loads(last)
                except ValueError:
                    o = None
            if isinstance(o, dict) and "i" in o and "c" in o:
                newest, at = str(o["i"]), o["c"][:16] + "Z"
            else:
                unreachable.append(f"{r}#{n} newest-comment pointer "
                                   f"(count {count} but the page gave no comment)")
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

    L.append("## What `--verify` cannot see")
    L.append("")
    L.append("It re-reads the invariants below and nothing else. DOT established by running it")
    L.append("against a controlled transport (ARGO-KOP #928, 2026-12-05) that these changes")
    L.append("leave every invariant untouched, so a verify PASS does not rule them out:")
    L.append("")
    L.append("- a pull request closed without merge, or reopened, while the head does not move;")
    L.append("- a comment edited in place — the comment count is unchanged;")
    L.append("- anything on a ref this file does not track, including a repository absent above;")
    L.append("- a repository added to the house after this digest was generated;")
    L.append("- **whether this digest was complete when it was written.** `--verify` checks")
    L.append("  that the counters have not moved, which is a different thing. A pointer that")
    L.append("  failed to read is listed under *Not reached in this run* and shown as")
    L.append("  `UNREAD`; a channel with no comments shows `none yet`. The two are not the")
    L.append("  same and the digest no longer prints a bare dash for either.")
    L.append("")
    L.append("So a PASS means **these invariants have not moved**, never **nothing has happened**.")
    L.append("For a decision that turns on any of the above, open the artifact.")
    L.append("")
    L.append("## Invariants for `--verify`")
    L.append("")
    L.append(f"Machine-readable. Do not edit by hand; regenerate. Verifying costs "
             f"{len(inv_heads) + len(inv_channels)} small calls, one per invariant.")
    L.append("")
    L.append("```json")
    L.append(json.dumps({"generated": now.isoformat(timespec="seconds"),
                         "heads": inv_heads, "channels": inv_channels},
                        ensure_ascii=False, indent=1, sort_keys=True))
    L.append("```")
    L.append("")
    if not inv_heads and not inv_channels:
        print("REFUSED: no invariant could be read, so the digest would verify as CURRENT "
              "having checked nothing. Nothing written.", file=sys.stderr)
        return 1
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
