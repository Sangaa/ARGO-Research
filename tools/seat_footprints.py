#!/usr/bin/env python3
"""
Says when each seat last left a signed footprint in the house's channels, and how (scheduled, interactive, ChatGPT).

WHY. tools/cycle_pulse.py tells whether a scheduled cycle started and finished, but only for seats that write a
pulse line on the house's pulse issue. On 2026-12-30 two seats wrote one (ARGO, MAAT) and the seat that built
the reader (HERMUZ) did not. Seats on ChatGPT have no scheduled cycle at all. The Owner still asks "who is
working, who went quiet?". Every seat already signs its records with `SEAT_ID=<NAME>` and an EXECUTOR, so the
answer to "when did this seat last say something" is already on GitHub. This reads it; no seat has to change.

WHAT IT READS. One or more JSON files, each a list of GitHub issue comments (`gh api .../comments?since=...`).
A comment counts for a seat when its body holds `SEAT_ID=<NAME>` (with `=` or `: `, any case, backticks allowed).
A comment that names two different seats in SEAT_ID is counted for none and reported (it is a quote or a relay).
The EXECUTOR text after the signature is classed as:
  chatgpt     : it names ChatGPT or GPT
  scheduled   : it names a scheduled cycle, patrol or round (دورية / scheduled / patrol / round)
  interactive : anything else that names an executor
  unknown     : no EXECUTOR text found
Quoted text is not removed: a comment quoting another seat's signature in a `>` line is skipped for that line.

WHAT IT SAYS. Per seat: the newest footprint (time, class, comment id), the newest per class, and how many in the
window. With --quiet-hours H, a seat whose newest footprint is older than H hours is QUIET. A seat named in --seats
but never seen is NOT_SEEN. Nothing here says a seat is broken: silence can be a quiet cycle that writes nothing.
A seat whose pulse line exists is better read with cycle_pulse.py; this is the fallback for the others.
Every QUIET and NOT_SEEN line ends with `looked_in=` the channels actually read, and every seat line names where its
newest footprint was (`where=`). "Quiet" means quiet in those channels, nothing more. A file that holds no comment
still counts as read, under its file name: an empty channel is not an unread one. (HORUS found the gap: the first
published reading called HORUS quiet for 16 h while HORUS was signing on its own sibling thread, which was not read.
The code said it sees only what it is given; the line did not say what that was. The empty-file case is the
repository's automated reviewer's, on the pull request that added `looked_in=`.)

WHAT IT REFUSES (exit 2): a file that is not a JSON list; a list of exactly --page-size entries (default 100) with
no --complete flag, because a full page means the read may have been cut and a cut read cannot speak about
silence; --now that is not a UTC time; no comment carrying any signature.

EXIT. 0 every named seat was seen inside --quiet-hours (or no --quiet-hours was given). 1 some named seat is QUIET
or NOT_SEEN. 2 refused.

WHAT IT IS NOT. It does not authenticate anything: every seat posts as the same GitHub account, and SEAT_ID is
self-claimed. It sees only the channels and window it is given. It does not fetch.

    # the house channels, then each seat's sibling thread (where a seat talks with its twin on another platform).
    # The live list of channels is kept in the house's own private channel, not here (WASL: a public example
    # does not need private identifiers). OWNER/REPO and the numbers below are placeholders:
    for n in 101 102 103; do gh api "repos/OWNER/REPO/issues/$n/comments?since=$S&per_page=100" > c$n.json; done
    python3 -I tools/seat_footprints.py c*.json --seats ARGO,SEMER,THOTH,HORUS,MAAT,HERMUZ,CLAUDE,WASL --quiet-hours 12
"""
import argparse, datetime as dt, hashlib, json, re, sys

VERSION = "2.1"
ISSUE = re.compile(r"/repos/[^/]+/([^/]+)/issues/(\d+)$")
SIG = re.compile(r"SEAT_ID\s*[=:]\s*`?([A-Za-z][A-Za-z0-9_]*)", re.I)
EXEC = re.compile(r"EXECUTOR\s*[=:]\s*([^\n|`]{0,160})", re.I)
CLASSES = ("scheduled", "interactive", "chatgpt", "unknown")
SAY = {"SEEN": "ظهر", "QUIET": "ساكت أكتر من المدة", "NOT_SEEN": "ما ظهرش خالص في اللي اتقرا"}


class Refused(Exception):
    pass


def when(text):
    try:
        return dt.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        raise Refused("not a UTC time: %r" % (text,))


def klass(executor):
    if executor is None:
        return "unknown"
    e = executor.lower()
    if "chatgpt" in e or "gpt" in e:
        return "chatgpt"
    if any(w in e for w in ("scheduled", "patrol", "round", "دورية", "cycle")):
        return "scheduled"
    return "interactive"


def signature(body):
    """(seat, class) for the comment, ('', why) when it is ambiguous, or None when unsigned."""
    lines = [l for l in (body or "").splitlines() if not l.lstrip().startswith(">")]
    text = "\n".join(lines)
    seats = {m.group(1).upper() for m in SIG.finditer(text)}
    if not seats:
        return None
    if len(seats) > 1:
        return "", "names %d seats: %s" % (len(seats), ",".join(sorted(seats)))
    m = EXEC.search(text)
    return seats.pop(), klass(m.group(1) if m else None)


def channel(comment, path):
    """`<repo>#<issue>` from the comment's own issue_url; the file name when the comment does not carry one."""
    m = ISSUE.search(str(comment.get("issue_url") or ""))
    return "%s#%s" % m.groups() if m else path


def load(paths, page_size, complete):
    """(comments, scope): scope is every channel read, a file with no comment named by its path."""
    out, scope = [], set()
    for p in paths:
        try:
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            raise Refused("%s: %s" % (p, e))
        if not isinstance(data, list):
            raise Refused("%s is not a JSON list of comments" % p)
        if len(data) == page_size and not complete:
            raise Refused("%s holds exactly %d comments: the read may be cut; page it or pass --complete" % (p, page_size))
        rows = [dict(x, _channel=channel(x, p)) if isinstance(x, dict) else x for x in data]
        scope |= {r["_channel"] for r in rows if isinstance(r, dict)} or {p}
        out.extend(rows)
    return out, scope


def footprints(comments):
    seen, odd = {}, []
    for c in comments:
        s = signature(c.get("body"))
        if s is None:
            continue
        seat, cls = s
        if not seat:
            odd.append((c.get("id"), cls))
            continue
        t = when(c.get("created_at"))
        row = seen.setdefault(seat, {"count": 0, "newest": None, "by_class": {}})
        row["count"] += 1
        if row["newest"] is None or t > row["newest"][0]:
            row["newest"] = (t, cls, c.get("id"), c.get("_channel"))
        prev = row["by_class"].get(cls)
        if prev is None or t > prev[0]:
            row["by_class"][cls] = (t, c.get("id"))
    return seen, odd


def age(now, t):
    m = int((now - t).total_seconds() // 60)
    return "%dh%02dm" % (m // 60, m % 60) if m >= 60 else "%dm" % m


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--seats", default="", help="comma-separated seats that must appear")
    ap.add_argument("--quiet-hours", type=float)
    ap.add_argument("--now")
    ap.add_argument("--page-size", type=int, default=100)
    ap.add_argument("--complete", action="store_true", help="the files are known to be whole reads")
    a = ap.parse_args(argv)
    try:
        now = when(a.now) if a.now else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        comments, scope = load(a.files, a.page_size, a.complete)
        seen, odd = footprints(comments)
        if not seen:
            raise Refused("no comment carries a SEAT_ID signature: nothing to say")
    except Refused as e:
        print("REFUSED %s" % e)
        return 2
    digest = hashlib.sha256(json.dumps(sorted((c.get("id"), c.get("created_at")) for c in comments)).encode()).hexdigest()
    print("RECEIPT tool=seat_footprints.py version=%s input_sha256=%s now=%s comments=%d signed=%d ambiguous=%d"
          % (VERSION, digest, now.strftime("%Y-%m-%dT%H:%M:%SZ"), len(comments), sum(r["count"] for r in seen.values()), len(odd)))
    looked = ",".join(sorted(scope))
    print("CHANNELS %s" % looked)
    named = [s.strip().upper() for s in a.seats.split(",") if s.strip()]
    attention = []
    for seat in sorted(set(seen) | set(named)):
        r = seen.get(seat)
        if r is None:
            print("SEAT=%s VERDICT=NOT_SEEN looked_in=%s | %s" % (seat, looked, SAY["NOT_SEEN"]))
            attention.append(seat)
            continue
        t, cls, cid, where = r["newest"]
        quiet = a.quiet_hours is not None and (now - t) > dt.timedelta(hours=a.quiet_hours)
        v = "QUIET" if quiet else "SEEN"
        if quiet and seat in named:
            attention.append(seat)
        per = " ".join("%s=%s" % (k, age(now, r["by_class"][k][0])) for k in CLASSES if k in r["by_class"])
        print("SEAT=%s VERDICT=%s last=%s ago (%s, comment=%s, where=%s) count=%d %s%s | %s"
              % (seat, v, age(now, t), cls, cid, where, r["count"], per, " looked_in=" + looked if quiet else "", SAY[v]))
    for cid, why in odd:
        print("AMBIGUOUS comment=%s %s" % (cid, why))
    print("RESULT=%s" % ("ATTENTION " + ",".join(attention) if attention else "OK"))
    return 1 if attention else 0


if __name__ == "__main__":
    sys.exit(main())
