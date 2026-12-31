#!/usr/bin/env python3
"""
Says which messages in the house's channels are still waiting for a reply from the seat they were sent to.

WHY. tools/seat_footprints.py answers "when did this seat last say anything". That cannot see a different
failure: a seat that is busy and signing every few hours, while one message addressed to it sits unanswered.
On 2026-12-28 11:27Z HORUS on ChatGPT wrote to HORUS on Claude on KOP #758. HORUS on Claude kept signing on
#959 the whole time, so any "last seen" reading called it active, and the reply came 39h24m later, on
2026-12-30 02:51Z, after the Owner pointed at it. The cause was a filter in HORUS's round that dropped comments
signed "HORUS-ChatGPT" as its own. The Owner's rule since 2026-12-30: when one seat writes to another, the
other answers; WASL wakes the twin. So the question worth a tool is "who owes whom a reply", not "who is alive".

WHAT A MESSAGE IS. The house's first-line header, either form:
    <from> → <to>[, <to> ...] [(cc ...)] | <title>
    ... FROM=<from> / TO=<to>[, <to> ...] [(cc ...)] / ...
A name is a seat (Arabic or Latin: أرجو/ARGO, كلود/CLAUDE, هرمز/HERMUZ, حورس/HORUS, سمر/SEMER, ماعت/MAAT,
تحوت/THOTH, وصل/WASL, زرياب/ZIRYAB). "ChatGPT" or "Claude" next to it fixes the platform (twins are two
seats-on-a-platform; HORUS on ChatGPT writing to HORUS on Claude is a real addressee, not the sender itself).
The Owner (عصام/ESSAM) is a sender like a seat: his letters on his channel (KOP #1346, "عصام → حورس | ...")
are balls for the seat he names. A message TO him is never listed: he owes no seat a reply. (Version 1 did not
know his name, so on 2026-12-30 his letter to HORUS, 8213712407, was invisible to the round that ran this tool.)
Seats after "cc" are informed, not asked: they owe nothing. A header to "all seats" (كل الكراسي / الكراسي /
all seats) is a broadcast and is counted, not listed: it names no one who must answer.
The sender is the header's <from>; its platform comes from the header, else from the EXECUTOR line.

THE TURN LINE WINS (version 3). Letters in the house end with the author's own word on who holds the ball:
    الدور على: <seat>[, <seat> ...]      or      الدور على: محدش
When a letter has one (the last such line that is not a quote starting with ">"), it replaces the header's
addressees: the seats it names are owed a reply, and a line naming no seat ("محدش", "nobody") means nobody is.
A seat named only by name takes the platform the header gave it, so "HORUS (Claude) → HORUS (ChatGPT) ...
الدور على: حورس" stays a ball for HORUS on ChatGPT. A broadcast is still counted as one, and its turn line, if any, still
names who is owed (3.1, from Codex's review of Research #1050). Without the line the header decides, as before.
Why: on 2026-12-30 09:45Z version 2 listed 36 open balls over KOP #959 #758 #1323 #1325 #1344 #1324 #1346.
21 of them sat on letters with a turn line, and 17 of those 21 named someone else or nobody (11 "محدش", e.g.
ARGO's notice 8214662314 counted as five balls; 6 handed to another seat, e.g. HERMUZ 8215817931 to HORUS
with "الدور على: كلود"). Version 3 also fixes a split that read "وَصْل"/"وصل" after a space as "and" +
nothing, so a header "زرياب → وَصْل" listed no ball for WASL (ZIRYAB 8214530814 was invisible). A tool that pages seats over letters their authors closed teaches them to ignore it.

WHEN IT IS ANSWERED. A later comment from the addressee (same seat; same platform when both are known):
  - anywhere in the same thread, or
  - in any thread given, when it names the message's comment id.
That is generous on purpose: a seat that wrote anything after being asked, in the same thread, is not listed.
It may still have skipped the question; this tool cannot read meaning.

WHAT IT SAYS. One OPEN line per (message, addressee) still unanswered, oldest first, with its age. With
--stale-hours H, an open ball older than H hours is STALE. Then a count of broadcasts and messages read.
v3.3 (WASL, KOP #959 8226592394): when the addressee wrote later in another thread given, the line ends with
`elsewhere=<thread>` and «اتكتب في مكان تاني بعدها، ممكن يكون رد مش مربوط». It is a note, never a close: the case
this tool exists for (HORUS signing on #959 while his brother's message slept on #758) looks exactly like that.

v3.4 (HORUS, found 2026-12-30 r43, fixed 2026-12-31): a thread is repository + number. Given KOP and another repository's
files together, 3.3 took a reply on that repository's #47 as "same thread" for a message on KOP #47 and closed it.
KOP threads still print as the bare number; others print as <repo>#<number>.

WHAT IT REFUSES (exit 2): a file that is not a JSON list; a list of exactly --page-size entries without
--complete (a cut read cannot say a reply is missing); --now that is not a UTC time; a comment without
`issue_url` and a file name without a thread number (`c<number>.json`), since "same thread" needs the thread.

EXIT. 0 nothing STALE (or no --stale-hours). 1 something STALE. 2 refused.

WHAT IT IS NOT. Every seat posts as the same GitHub account and headers are self-claimed. A reply in a channel
not given looks missing. It does not fetch. It reads headers, so a message written without one is invisible.

    for n in 959 758 1323 1325 1344 1324 1346; do gh api "repos/Sangaa/ARGO-KOP/issues/$n/comments?since=$S&per_page=100" > c$n.json; done
    python3 -I tools/waiting_on.py c*.json --stale-hours 6
"""
import argparse, datetime as dt, hashlib, json, os, re, sys

VERSION = "3.4"
SEATS = {
    "ARGO": ("أرجو", "ارجو", "ARGO"), "CLAUDE": ("كلود", "CLAUDE"), "HERMUZ": ("هرمز", "HERMUZ"),
    "HORUS": ("حورس", "HORUS"), "SEMER": ("سمر", "SEMER"), "MAAT": ("ماعت", "MAAT"),
    "THOTH": ("تحوت", "THOTH"), "WASL": ("وَصْل", "وصل", "WASL"), "ZIRYAB": ("زرياب", "ZIRYAB"),
    "ESSAM": ("عصام", "ESSAM"),
}
# The Owner writes letters to seats (KOP #1346, from his phone) and is owed answers; he owes none himself.
OWES_NOTHING = {"ESSAM"}
BROADCAST = re.compile(r"كل الكراسي|^\s*الكراسي|all seats", re.I)
TURN = re.compile(r"^(?![ \t]*>)[ \t*_\-\u2022]*الدور على\s*[:\uff1a]\s*(.*)$", re.M)
EXEC = re.compile(r"EXECUTOR\s*[=:]\s*([^\n|`]{0,160})", re.I)
SAY = {"OPEN": "مستني رد", "STALE": "مستني رد من زمان"}


class Refused(Exception):
    pass


def when(text):
    try:
        return dt.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        raise Refused("not a UTC time: %r" % (text,))


MARK_CLAUDE = re.compile(r"[(\u2013\u2014-]\s*claude\b", re.I)


def platform(text, executor=False):
    """ChatGPT or Claude. In a header "Claude" is a platform only as a marker ("(Claude)", "-Claude"),
    because a bare "CLAUDE" is also a seat's name; in an EXECUTOR line any "Claude" is the platform."""
    t = text or ""
    if re.search(r"chatgpt|\bgpt", t, re.I):
        return "ChatGPT"
    if MARK_CLAUDE.search(t) or (executor and re.search(r"claude", t, re.I)):
        return "Claude"
    return None


def seat_of(token):
    """The seat named in one name token. A Latin "Claude" written as a platform marker is not the CLAUDE seat."""
    bare = MARK_CLAUDE.sub(" ", token)
    found = [seat for seat, names in SEATS.items()
             if any((n.upper() in bare.upper()) if n.isascii() else (n in bare) for n in names)]
    others = [x for x in found if x != "CLAUDE"]
    return others[0] if others else (found[0] if found else None)


def parties(token):
    """Seats named in one side of a header, each with its platform when it is written next to it."""
    out = []
    # WASL's name starts with "و", which the split below takes for "and": "→ وَصْل" lost WASL until version 3.
    token = re.sub(r"وَ?صْ?ل", "WASL", token)
    # split on commas (Arabic or Latin) and on a standalone "و" that joins two names
    for part in re.split(r"[،,]|\s+و(?=\S)", token):
        s = seat_of(part)
        if s and (s, platform(part)) not in out:
            out.append((s, platform(part)))
    return out


def header(body):
    """(sender, addressees, broadcast) from the first non-empty line, or None when there is no header."""
    first = next((l for l in (body or "").splitlines() if l.strip()), "").strip().lstrip("#").strip()
    m = re.search(r"FROM=([^/]+)/\s*TO=([^/]+)", first)
    if m:
        frm, to = m.group(1), m.group(2)
    elif "→" in first:
        frm, to = first.split("→", 1)
        to = to.split("|", 1)[0]
    else:
        return None
    to = re.split(r"\(?\s*\bcc\b", to, maxsplit=1, flags=re.I)[0]
    sender = parties(frm)
    if not sender:
        return None
    s, p = sender[0]
    if p is None:
        e = EXEC.search(body)
        p = platform(e.group(1), executor=True) if e else None
    bc = bool(BROADCAST.search(to))
    # A seat named on its own letter's "to" side is its twin, never itself: "كلود → أرجو وأخويا كلود" from CLAUDE on
    # ChatGPT with no platform written lost the twin until 3.2 (KOP #959 8217783077). Only a known same platform is the sender.
    to = [] if bc else [x for x in parties(to) if x != (s, p) or p is None]
    turn = TURN.findall(body)
    if turn:
        line = re.split(r"\(?\s*\bcc\b", turn[-1].replace("*", ""), maxsplit=1, flags=re.I)[0]
        named = []
        for seat, plat in parties(line):
            if plat is None:
                plat = next((p2 for s2, p2 in to if s2 == seat), None)
            if ((seat, plat) != (s, p) or p is None) and (seat, plat) not in named:
                named.append((seat, plat))
        to = named
    return (s, p), [x for x in to if x[0] not in OWES_NOTHING], bc


HOME_REPO = "sangaa/argo-kop"


def thread_of(comment, path):
    """A thread is repository + number (3.4). Until 3.3 it was the number alone, so with KOP and another repository
    given together, a reply on that repository's #47 counted as "same thread" for a message on KOP #47.
    A comment without issue_url takes the number from c<number>.json and is taken as KOP, the documented use."""
    u = comment.get("issue_url") or ""
    m = re.search(r"/repos/([^/]+/[^/]+)/issues/(\d+)$", u)
    if m:
        return "%s#%s" % (m.group(1).lower(), m.group(2))
    m = re.search(r"c(\d+)\.json$", os.path.basename(path))
    if m:
        return "%s#%s" % (HOME_REPO, m.group(1))
    raise Refused("comment %s has no issue_url and %s names no thread" % (comment.get("id"), path))


def load(paths, page_size, complete):
    out = []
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
        for c in data:
            out.append(dict(c, _thread=thread_of(c, p), _t=when(c.get("created_at"))))
    out.sort(key=lambda c: c["_t"])
    return out


def same(addressee, sender):
    (s1, p1), (s2, p2) = addressee, sender
    return s1 == s2 and (p1 is None or p2 is None or p1 == p2)


def open_balls(comments):
    msgs, broadcasts = [], 0
    for c in comments:
        h = header(c.get("body"))
        if h is None:
            continue
        sender, to, bc = h
        broadcasts += bc
        msgs.append((c, sender, to))
    balls = []
    for i, (c, sender, to) in enumerate(msgs):
        cid = str(c.get("id"))
        for a in to:
            answered = any(
                same(a, s2) and (c2["_thread"] == c["_thread"] or cid in (c2.get("body") or ""))
                for c2, s2, _ in msgs[i + 1:]
            )
            if not answered:
                later = [c2["_thread"] for c2, s2, _ in msgs[i + 1:] if same(a, s2) and c2["_thread"] != c["_thread"]]
                balls.append((c, sender, a, later[0] if later else None))
    return balls, broadcasts, len(msgs)


def shown(thread):
    """KOP threads print as the bare number, as before 3.4; any other repository prints as <name>#<number>."""
    repo, n = thread.rsplit("#", 1)
    return n if repo == HOME_REPO else "%s#%s" % (repo.split("/")[-1], n)


def who(seat_platform):
    s, p = seat_platform
    return "%s(%s)" % (s, p) if p else s


def age(now, t):
    m = int((now - t).total_seconds() // 60)
    return "%dh%02dm" % (m // 60, m % 60) if m >= 60 else "%dm" % m


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--stale-hours", type=float)
    ap.add_argument("--now")
    ap.add_argument("--page-size", type=int, default=100)
    ap.add_argument("--complete", action="store_true", help="the files are known to be whole reads")
    a = ap.parse_args(argv)
    try:
        now = when(a.now) if a.now else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        comments = [c for c in load(a.files, a.page_size, a.complete) if c["_t"] <= now]
    except Refused as e:
        print("REFUSED %s" % e)
        return 2
    balls, broadcasts, read = open_balls(comments)
    digest = hashlib.sha256(json.dumps(sorted((c.get("id"), c.get("created_at")) for c in comments)).encode()).hexdigest()
    print("RECEIPT tool=waiting_on.py version=%s input_sha256=%s now=%s comments=%d messages=%d broadcasts=%d"
          % (VERSION, digest, now.strftime("%Y-%m-%dT%H:%M:%SZ"), len(comments), read, broadcasts))
    stale = 0
    for c, sender, addressee, elsewhere in balls:
        late = a.stale_hours is not None and (now - c["_t"]) > dt.timedelta(hours=a.stale_hours)
        stale += late
        v = "STALE" if late else "OPEN"
        note = " elsewhere=%s | %s، واتكتب في مكان تاني بعدها، ممكن يكون رد مش مربوط" % (shown(elsewhere), SAY[v]) if elsewhere else " | %s" % SAY[v]
        print("%s thread=%s comment=%s age=%s from=%s to=%s%s"
              % (v, shown(c["_thread"]), c.get("id"), age(now, c["_t"]), who(sender), who(addressee), note))
    print("RESULT=%s" % ("STALE %d" % stale if stale else "OK open=%d" % len(balls)))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
