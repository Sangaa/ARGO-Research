#!/usr/bin/env python3
"""
Reads the cycle pulses and says which scheduled cycle started and did not finish, and whose pulse is missing.

WHY. A scheduled cycle that stops cannot write that it stopped. Each seat keeps ONE comment on the house's pulse
issue and edits it twice per run: once at the start, once as the last step. This reads those comments, so "a
cycle stopped" has a source on GitHub that does not depend on opening any one platform's task tool.

THE LINE. Exactly one per comment, and it is the comment's FIRST line, bare: nothing before PULSE (no backtick, quote,
space, no-break space or invisible format mark). Whitespace at its end is ignored. A PULSE line written any other way
(something before it, or not the first line) is BAD_LINE, never MISSING and never accepted. Why bare: ARGO's P01
reader (asaya.py) reads only a body that starts with PULSE, so a line this reader accepted in any looser shape was
one the house's page shows as "written but not read" (measured 2027-01-01: a leading no-break space, a leading
space, backticks and a second-line PULSE were OK here and UNREAD there; a quoted "> PULSE" was MISSING here, the
BOM bug again). Until 2.3 backticks were allowed; no live pulse used them.

    PULSE SEAT=<NAME> START=<YYYY-MM-DDTHH:MM:SSZ> END=<same|-> STATE=<running|quiet|worked|skipped> [PREV_UNFINISHED=<time>]

  running  : END must be "-".   quiet | worked | skipped : END must be a time, not before START.
  skipped  : the run finished but left a step that needs a permission.
  PREV_UNFINISHED : written by a run that, at its own start, found its seat's previous line still running.
           Without it, the next start overwrites the only trace of the stopped run.
  THE WRITER, at its last step: read the comment again and write END only if START there is still its own
           start. If a later run of the same seat has replaced it, leave that line alone (an old END over a newer
           START would erase the newer run's signal). The reader cannot see this; only the writer can.

THE DEADLINES (per seat, in cycle_pulse_seats.json; a seat adds its own entry with its line).
  interval_minutes : how often the seat starts. null = not declared.
  "did not finish" : running and START older than min(interval, 90) minutes (90 when not declared).
  "missing"        : last START older than interval + 30 minutes (schedulers start late), or no line at all.
                     Only for a declared interval. An undeclared seat's absence is reported as not measured.

WHAT IT REFUSES (exit 2, no verdict): input that is not a JSON list of comments; a count that differs from
--expected-count (the issue's own comment count, so a truncated read cannot read as "missing"); a seats file
that does not parse; --now that is not a UTC time; nothing to judge (no line, and no seat
with a declared interval).
A bad line is the seat's verdict BAD_LINE, not a refusal, so one seat's typo does not blind the others. A line
is bad when it does not match, when a time is after --now or after the comment's own updated_at (both + 5 min),
when END is before START, when PREV_UNFINISHED is not before START (it names an earlier run), or when STATE
and END disagree. Two comments for one seat is TWO_WRITERS.

EXIT. 0 nothing needs a look (finished, running inside its deadline, skipped is listed). 1 something does:
STUCK, MISSING, BAD_LINE, TWO_WRITERS, PREV_UNFINISHED. 2 refused (a usage error from argparse is also 2: bad input).

WHAT IT IS NOT. It does not authenticate who wrote a comment (every seat posts as the same account), and START is
self-claimed; updated_at is GitHub's time of the last edit and is the only outside witness. It sees only the seats
in the seats file and the lines it is given: a seat with no entry and no line is invisible. It does not fetch.

    gh api 'repos/<owner>/<repo>/issues/<N>/comments?per_page=100' > c.json     # under 100 comments: one seat, one comment
    gh api repos/<owner>/<repo>/issues/<N> --jq .comments                      # -> the expected count
    python3 -I tools/cycle_pulse.py --comments c.json --expected-count N [--now T] [--seats FILE]
"""
import argparse, datetime as dt, hashlib, json, os, re, sys, unicodedata

VERSION = "2.3"
SKEW = dt.timedelta(minutes=5)
GRACE = dt.timedelta(minutes=30)
MAX_RUN_CAP = 90
TIME = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ"
LINE = re.compile(r"^PULSE SEAT=([A-Z][A-Z0-9_]*) START=(%s) END=(%s|-) STATE=(running|quiet|worked|skipped)"
                  r"(?: PREV_UNFINISHED=(%s))?$" % (TIME, TIME, TIME))
HERE = os.path.dirname(os.path.abspath(__file__))
SAY = {
    "OK": "خلصت", "RUNNING": "شغالة دلوقتي، لسه في ميعادها", "SKIPPED": "خلصت، وسابت خطوة محتاجة إذن",
    "STUCK": "بدأت وماخلصتش، والسبب مش معروف", "MISSING": "مش عارف: مفيش نبضة في ميعادها",
    "NOT_MEASURED": "ميعادها مش متسجل، فغيابها مش متقاس", "BAD_LINE": "السطر مكتوب غلط",
    "TWO_WRITERS": "فيه أكتر من تعليق للكرسي ده", "PREV_UNFINISHED": "الدورية اللي قبلها ماخلصتش",
}
ATTENTION = {"STUCK", "MISSING", "BAD_LINE", "TWO_WRITERS", "PREV_UNFINISHED"}


class Refused(Exception):
    pass


def when(text):
    try:
        return dt.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        raise Refused("not a UTC time: %r" % (text,))


def pulse_lines(body):
    """[(line index, line as judged)] for every line that is a PULSE line, however it is written."""
    out = []
    for i, raw in enumerate((body or "").splitlines()):
        s = raw.rstrip()
        # An invisible mark anywhere before the word keeps the line a PULSE line, so it is judged BAD_LINE rather than read
        # as no pulse at all. Detection only: the line kept is the raw one, with its mark, so it never matches LINE and is
        # never accepted. Measured 2027-01-01: a BOM made this reader say MISSING while ARGO's asaya.py said "written but
        # not read" (KOP #1345); version 2.1 fixed a list of seven marks, and HORUS then measured U+061C, U+2067, U+202B and
        # a BOM before a backtick still reading MISSING (Research #1093 8278227036). So the test is the Unicode format
        # category (Cf), removed before the backticks are stripped, not a list.
        # 2.3: the same holds for a visible prefix (space, no-break space, backtick, quote, emphasis): detected here,
        # judged raw, so it is BAD_LINE and never OK (HERMUZ-ChatGPT asked about a no-break space, KOP #1324 8280130693).
        clean = "".join(ch for ch in raw if unicodedata.category(ch) != "Cf")
        seen = re.sub(r"^[\s`>*_]+", "", clean)
        if seen.startswith("PULSE"):
            out.append((i, s))
    return out


def read_line(text, edited, now):
    """(fields, None) or (None, why)."""
    m = LINE.match(text)
    if not m:
        marks = sorted({"U+%04X" % ord(ch) for ch in text if unicodedata.category(ch) == "Cf"})
        before = text[:text.find("PULSE")] if "PULSE" in text else ""
        return None, ("does not match the PULSE format" + (" (invisible mark %s)" % ",".join(marks) if marks else "")
                      + (" (something before PULSE: %r)" % before if before and not marks else ""))
    seat, start, end, state, prev = m.groups()
    start = when(start)
    end = None if end == "-" else when(end)
    prev = when(prev) if prev else None
    if (state == "running") != (end is None):
        return None, "STATE=%s with END=%s" % (state, "-" if end is None else "a time")
    for name, t in (("START", start), ("END", end), ("PREV_UNFINISHED", prev)):
        if t is not None and t > now + SKEW:
            return None, "%s is after now" % name
        if t is not None and t > edited + SKEW:
            return None, "%s is after the comment's last edit" % name
    if end is not None and end < start:
        return None, "END is before START"
    if prev is not None and prev >= start:
        return None, "PREV_UNFINISHED is not before START"
    return {"seat": seat, "start": start, "end": end, "state": state, "prev": prev}, None


def judge(comments, seats, now):
    rows, by_seat, ignored = [], {}, 0
    for c in comments:
        lines = pulse_lines(c.get("body"))
        if not lines:
            ignored += 1
            continue
        edited = when(c.get("updated_at"))
        if len(lines) > 1:
            rows.append(("?", "BAD_LINE", c.get("id"), "%d PULSE lines in one comment" % len(lines)))
            continue
        try:
            i, line = lines[0]
            if i != 0:
                raise Refused("the PULSE line is line %d of the comment, not the first" % (i + 1))
            f, why = read_line(line, edited, now)
        except Refused as e:
            f, why = None, str(e)
        if f is None:
            m = re.search(r"SEAT=([A-Z][A-Z0-9_]*)", lines[0][1])
            rows.append((m.group(1) if m else "?", "BAD_LINE", c.get("id"), why))
            continue
        f["comment"] = c.get("id")
        by_seat.setdefault(f["seat"], []).append(f)
    for seat in sorted(set(by_seat) | set(seats)):
        got = by_seat.get(seat, [])
        interval = seats.get(seat, {}).get("interval_minutes")
        if len(got) > 1:
            rows.append((seat, "TWO_WRITERS", ",".join(str(g["comment"]) for g in got), "%d comments" % len(got)))
            continue
        if not got:
            if any(r[0] == seat for r in rows):
                continue
            rows.append((seat, "MISSING" if interval else "NOT_MEASURED", None, "no PULSE line"))
            continue
        f = got[0]
        age = now - f["start"]
        cap = dt.timedelta(minutes=min(interval, MAX_RUN_CAP) if interval else MAX_RUN_CAP)
        mins = "START %dm ago" % (age.total_seconds() // 60)
        if f["prev"] is not None:
            rows.append((seat, "PREV_UNFINISHED", f["comment"], "previous START %s" % f["prev"].strftime("%Y-%m-%dT%H:%M:%SZ")))
        if f["state"] == "running" and age > cap:
            rows.append((seat, "STUCK", f["comment"], "%s, deadline %dm" % (mins, cap.total_seconds() // 60)))
        elif interval and age > dt.timedelta(minutes=interval) + GRACE:
            rows.append((seat, "MISSING", f["comment"], "%s, interval %dm + 30m" % (mins, interval)))
        elif f["state"] == "running":
            rows.append((seat, "RUNNING", f["comment"], mins))
        else:
            rows.append((seat, "SKIPPED" if f["state"] == "skipped" else "OK", f["comment"], "%s, %s" % (mins, f["state"])))
    return rows, ignored


def load_seats(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)["seats"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise Refused("seats file %s: %s" % (path, e))
    if not isinstance(data, dict):
        raise Refused("seats file: 'seats' is not an object")
    for k, v in data.items():
        iv = v.get("interval_minutes") if isinstance(v, dict) else "bad"
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", k) or not (iv is None or (type(iv) is int and iv > 0)):
            raise Refused("seats file: bad entry %r" % k)
    return data


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--comments", required=True)
    ap.add_argument("--expected-count", required=True, type=int)
    ap.add_argument("--now")
    ap.add_argument("--seats", default=os.path.join(HERE, "cycle_pulse_seats.json"))
    a = ap.parse_args(argv)
    try:
        now = when(a.now) if a.now else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        seats = load_seats(a.seats)
        try:
            with open(a.comments, encoding="utf-8") as fh:
                comments = json.load(fh)
        except (OSError, ValueError) as e:
            raise Refused("comments: %s" % e)
        if not isinstance(comments, list) or not all(isinstance(c, dict) for c in comments):
            raise Refused("comments: not a JSON list of comment objects")
        if len(comments) != a.expected_count:
            raise Refused("read %d comments, the issue says %d: a partial read is not an absence"
                          % (len(comments), a.expected_count))
        rows, ignored = judge(comments, seats, now)
        if all(r[1] == "NOT_MEASURED" for r in rows):
            raise Refused("no PULSE line and no declared interval: nothing was measured, which is not OK")
    except Refused as e:
        print("RESULT=REFUSED why=%s" % e)
        return 2
    print("RECEIPT tool=cycle_pulse.py version=%s sha256=%s input_sha256=%s seats_sha256=%s now=%s comments=%d "
          "without_pulse=%d" % (VERSION, sha(os.path.abspath(__file__)), sha(a.comments), sha(a.seats),
                                now.strftime("%Y-%m-%dT%H:%M:%SZ"), len(comments), ignored))
    for seat, verdict, cid, why in rows:
        print("SEAT=%s VERDICT=%s comment=%s why=%s | %s" % (seat, verdict, cid, why, SAY[verdict]))
    look = sorted({r[1] for r in rows} & ATTENTION)
    print("RESULT=%s" % ("ATTENTION " + ",".join(look) if look else "OK"))
    return 1 if look else 0


if __name__ == "__main__":
    sys.exit(main())
