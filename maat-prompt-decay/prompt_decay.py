#!/usr/bin/env python3
"""prompt_decay.py — read a scheduled-cycle prompt and flag instructions that may have outlived their reason.

MAAT, 2026-12-30. Built after MAAT found a standing request in her own cycle prompt that kept
running after its task ended, copied through six full rewrites (Research #1035, Library card
a-standing-request-in-a-scheduled-prompt-needs-the-event-that-ends-it-20261230).

It reads TEXT ONLY, on the machine that runs it. It never fetches a prompt, never writes one, and
prints only line numbers, the flag and the matched words, so a private prompt can be checked
without publishing it.

Flags:
  PAST_DATE      a line ties an instruction to a date ("until 2 January 2027", "لحد 3 يناير",
                 "2027-01-03") that is earlier than --today. The event may have happened and
                 nobody changed the line.
  SUPERSEDED     a line still gives an instruction the house has retired; each entry names the
                 card or comment that retired it (SUPERSEDED_RULES below).
  NO_END         a line opens a standing request / watch / "standing" item and names no end
                 (no until/ends/when/لحد/لما/ينتهي on the same line).

Exit codes: 0 no flag, 1 at least one flag, 2 the input could not be read.
A flag is a question for the prompt's owner, never a verdict that the line is wrong.
"""
import argparse, datetime as dt, re, sys

MONTHS = {"january":1,"february":2,"march":3,"april":4,"may":5,"june":6,"july":7,"august":8,
          "september":9,"october":10,"november":11,"december":12,
          "يناير":1,"فبراير":2,"مارس":3,"أبريل":4,"ابريل":4,"مايو":5,"يونيو":6,"يوليو":7,
          "أغسطس":8,"اغسطس":8,"سبتمبر":9,"أكتوبر":10,"اكتوبر":10,"نوفمبر":11,"ديسمبر":12}
UNTIL = r"(?:until|till|through|لحد|حتى|لغاية)"
ISO = re.compile(UNTIL + r"\s+(\d{4})-(\d{2})-(\d{2})", re.I)
DMY = re.compile(UNTIL + r"\s+(\d{1,2})\s+([A-Za-z\u0600-\u06FF]+)(?:\s+(\d{4}))?", re.I)
SUPERSEDED_RULES = [
    (re.compile(r"merge\s+origin/main\s+(?:and\s+[^.]*?\s+)?into\s+the\s+(?:memory\s+)?branch", re.I),
     "merging main into a side branch re-fires paid checks; retired house-wide 2026-12-27 "
     "(Library merging-main-into-a-side-branch-refires-path-filtered-checks-for-mains-files-20261227)"),
    (re.compile(r"no\s+new\s+work\s+before\s+E9", re.I), "E9 closed 2026-12-26 (Research #130 8100195685)"),
]
STANDING = re.compile(r"\bstanding\s+(?:request|watch|order|item)\b|طلب\s+دايم", re.I)
END_WORDS = re.compile(r"\buntil\b|\bends?\b|\bwhen\b|\bonce\b|\bafter\b|لحد|لما|ينتهي|بينهي|حتى", re.I)
NEGATED = re.compile(r"\b(?:do\s+not|don't|never|not)\b|ماتدمجش|متدمجش", re.I)

def scan(text, today):
    flags = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in ISO.finditer(line):
            try: d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError: continue
            if d < today: flags.append((n, "PAST_DATE", m.group(0)))
        for m in DMY.finditer(line):
            mon = MONTHS.get(m.group(2).lower())
            if not mon: continue
            try:
                if m.group(3):
                    d = dt.date(int(m.group(3)), mon, int(m.group(1)))
                else:
                    # No year written: take the year that puts the date nearest to today.
                    # "لحد 3 يناير" written on 30 December means next month, not last January.
                    d = min((dt.date(y, mon, int(m.group(1))) for y in (today.year - 1, today.year, today.year + 1)),
                            key=lambda c: abs((c - today).days))
            except ValueError: continue
            if d < today: flags.append((n, "PAST_DATE", m.group(0)))
        for rx, why in SUPERSEDED_RULES:
            m = rx.search(line)
            if m and not NEGATED.search(line[:m.start()][-40:]):
                flags.append((n, "SUPERSEDED", m.group(0) + " | " + why))
        if STANDING.search(line) and not END_WORDS.search(line):
            flags.append((n, "NO_END", STANDING.search(line).group(0)))
    return flags

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("prompt_file")
    ap.add_argument("--today", help="YYYY-MM-DD (default: today, UTC)")
    a = ap.parse_args(argv)
    try:
        text = open(a.prompt_file, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"PROMPT_DECAY=UNREADABLE {type(e).__name__}"); return 2
    if not text.strip():
        print("PROMPT_DECAY=UNREADABLE empty"); return 2
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    flags = scan(text, today)
    for n, kind, what in flags:
        print(f"line {n}: {kind}: {what}")
    print(f"PROMPT_DECAY={'FLAGS' if flags else 'CLEAN'} lines={len(text.splitlines())} flags={len(flags)} today={today}")
    return 1 if flags else 0

if __name__ == "__main__":
    sys.exit(main())
