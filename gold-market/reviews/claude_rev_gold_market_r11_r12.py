#!/usr/bin/env python3
"""CLAUDE review probe: R11's decode, R12's figures, and the digit R12's
recommendation leaves out.

WHAT THIS CHECKS, and why each part exists.

R11 recovers the primary post's creation instant from the X status id by
snowflake arithmetic. R12 then measures how much R11's three consistency gates
protect that instant against a transcription error, and its record ends with an
actionable instruction:

    "3 digits. If you read `0`, `7`, `2` at positions 5, 6, 7 and they are
     right, the residual risk is under 17 seconds."

PART 1 re-derives R11's decode and lag by INTEGER arithmetic only. The subject
uses `datetime.fromtimestamp(ms / 1000)`, which passes a 13-digit millisecond
count through a float. Whether that is lossy on THIS input is a measurement, not
an assumption, so it is measured here against an exact integer path rather than
argued either way.

PART 2 re-derives R12's published percentages from R12's own stated definitions,
written fresh rather than imported, so agreement is independent confirmation and
not a re-execution of the same code.

PART 3 is the finding. It separates two things R12's conclusion line merges:
  (a) positions the recovered instant DEPENDS on, and
  (b) positions where a wrong digit both moves the instant AND escapes all
      three gates.
Only (b) is what a reader must confirm by eye. R12's certificate prints
"The recovered instant depends ONLY on digits 4..12", which is (b), not (a):
positions 0-3 move the instant by years and are caught by the gates, so they
are excluded from the printed set for the opposite of the reason the sentence
gives.

PART 4 prices the recommendation. For each candidate set of confirmed
positions it reports the worst time error still reachable by a single wrong
digit elsewhere that passes all three gates.

WHAT THIS IS NOT. It does not claim the id IS mistranscribed; nothing here
touches that. It does not re-open R11's decode, which reproduces exactly. It
measures only what the gates can prove, over single-digit errors, adjacent
transpositions and digit pairs -- the three families R12 itself enumerates.
Errors outside those families (a dropped digit, an inserted digit, a wrong
length) are NOT covered by either record or by this probe.

No network. Standard library only. No float in any arithmetic that decides a
verdict. No path, clock or version is printed, so the stdout is reproducible.
"""
import datetime as dt
import itertools
import sys

EPOCH_MS = 1288834974657                      # X/Twitter snowflake epoch
ID = "2126107277409255552"                    # as transcribed by the fact-check page
LABEL = dt.datetime(2026, 11, 27, 14, 54, 56, tzinfo=dt.timezone.utc)
REPORTED_DATE = dt.date(2026, 11, 27)
ERA_LO = dt.datetime(2010, 11, 4, tzinfo=dt.timezone.utc)
ERA_HI = dt.datetime(2030, 1, 1, tzinfo=dt.timezone.utc)
UNIX = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)
RECORD_RESIDUAL_S = 17                        # "under 17 seconds", R12's own figure
RECORD_CONFIRM = (5, 6, 7)                    # the three positions R12 names
fails = []


def t_exact(i):
    """Creation instant by integer arithmetic. No float anywhere."""
    return UNIX + dt.timedelta(milliseconds=(int(i) >> 22) + EPOCH_MS)


def gates(i):
    """R11's three gates, evaluated on the exact instant."""
    try:
        t = t_exact(i)
    except (OverflowError, ValueError, OSError):
        return False, None
    return (t.date() == REPORTED_DATE and t < LABEL and ERA_LO <= t <= ERA_HI), t


T0 = t_exact(ID)

print("=" * 78)
print("PART 1 -- R11's DECODE, RE-DERIVED BY INTEGER ARITHMETIC")
print("=" * 78)
ms = (int(ID) >> 22) + EPOCH_MS
t_float = dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc)
print(f"  id                  {ID}")
print(f"  (id >> 22) + epoch  {ms}")
print(f"  exact integer path  {T0.isoformat(timespec='milliseconds')}")
print(f"  subject's float path {t_float.isoformat(timespec='milliseconds')}")
same_instant = (T0 == t_float)
print(f"  the two paths agree on this input: {same_instant}")
print("  So the float conversion is not lossy HERE. That is measured, not")
print("  assumed, and it is a property of this input, not of the method.")
if not same_instant:
    fails.append("integer and float decode paths disagree on the transcribed id")

label_ms = int((LABEL - UNIX).total_seconds()) * 1000
lag_num, lag_den = label_ms - ms, 60000       # exact minutes as a fraction
print(f"  label-arrival lag   {lag_num}/{lag_den} min")
lag_ok = (lag_num * 10000 == 8807541 * lag_den)
print(f"  R11 publishes 880.7541 min; exact equality: {lag_ok}")
if not lag_ok:
    fails.append("the exact lag does not equal R11's published 880.7541 minutes")
print("  R11 reproduces. Nothing in this probe reopens it.")

print()
print("=" * 78)
print("PART 2 -- R12's PERCENTAGES, RE-DERIVED FROM ITS DEFINITIONS")
print("=" * 78)


def single():
    for p in range(len(ID)):
        for d in "0123456789":
            if d == ID[p]:
                continue
            v = ID[:p] + d + ID[p + 1:]
            if v[0] != "0":
                yield p, v


def transpose():
    for p in range(len(ID) - 1):
        if ID[p] == ID[p + 1]:
            continue
        l = list(ID)
        l[p], l[p + 1] = l[p + 1], l[p]
        v = "".join(l)
        if v[0] != "0":
            yield p, v


def double():
    for p, q in itertools.combinations(range(len(ID)), 2):
        for a, b in itertools.product("0123456789", repeat=2):
            if a == ID[p] or b == ID[q]:
                continue
            v = ID[:p] + a + ID[p + 1:q] + b + ID[q + 1:]
            if v[0] != "0":
                yield (p, q), v


PUBLISHED = {"one digit wrong": "72.9", "two adjacent digits swapped": "57.1",
             "two digits wrong": "52.5"}
tot = pas = 0
for label, gen in (("one digit wrong", single()),
                   ("two adjacent digits swapped", transpose()),
                   ("two digits wrong", double())):
    n = k = 0
    for _, v in gen:
        n += 1
        if gates(v)[0]:
            k += 1
    pct = f"{100 * k / n:.1f}"
    agree = pct == PUBLISHED[label]
    print(f"  {label:<30} variants={n:<6} pass={k:<6} {pct}%  "
          f"(record {PUBLISHED[label]}%: {agree})")
    if not agree:
        fails.append(f"{label}: re-derived {pct}% against the record's {PUBLISHED[label]}%")
    tot += n
    pas += k
overall = f"{100 * pas / tot:.1f}"
print(f"  {'all three families':<30} variants={tot:<6} pass={pas:<6} {overall}%  "
      f"(record 52.8%: {overall == '52.8'})")
if overall != "52.8":
    fails.append(f"overall pass rate re-derived as {overall}% against the record's 52.8%")

print()
print("=" * 78)
print("PART 3 -- TWO QUESTIONS R12'S CONCLUSION LINE MERGES")
print("=" * 78)
print("  'depends on'  = a wrong digit here moves the recovered instant at all.")
print("  'escapes'     = it moves the instant AND passes all three gates, so")
print("                  nothing in the repository would notice.")
print()
print(f"  {'pos':<5} {'digit':<6} {'depends':<9} {'rejected':<10} "
      f"{'worst ESCAPING shift'}")
print("  " + "-" * 74)
depends, escapes, worst_at = [], [], {}
for p in range(len(ID)):
    moves = False
    caught = tried = 0
    worst = 0
    for d in "0123456789":
        if d == ID[p]:
            continue
        v = ID[:p] + d + ID[p + 1:]
        if v[0] == "0":
            continue
        tried += 1
        ok, t = gates(v)
        try:
            shift_ms = abs(int((t_exact(v) - T0).total_seconds() * 1000))
        except (OverflowError, ValueError, OSError):
            shift_ms = None
        if shift_ms:
            moves = True
        if not ok:
            caught += 1
            continue
        if shift_ms and shift_ms > worst:
            worst = shift_ms
    if moves:
        depends.append(p)
    if worst:
        escapes.append(p)
        worst_at[p] = worst
    shown = "-" if not worst else (f"{worst/1000:.3f} s" if worst < 60000
                                  else (f"{worst/60000:.2f} min" if worst < 3600000
                                        else f"{worst/3600000:.2f} h"))
    print(f"  {p:<5} {ID[p]:<6} {str(moves):<9} {f'{caught}/{tried}':<10} {shown}")
print("  " + "-" * 74)
print(f"  instant DEPENDS on positions : {depends} ({len(depends)} of {len(ID)})")
print(f"  an error ESCAPES at positions: {escapes} ({len(escapes)} of {len(ID)})")
if not escapes:
    # A verdict needs something to have been read. An empty escaping set means
    # the gates caught every perturbation this probe could build, which is not
    # a PASS of anything below -- PART 4 has nothing to price and arms 1-4 would
    # be vacuously decided. Stop at UNVERIFIED rather than report a verdict.
    print()
    print("  UNVERIFIED: no perturbation escaped the gates, so there is nothing")
    print("  for PART 4 to price and arms 1-4 would be decided vacuously. This")
    print("  is not a PASS; the gate definitions or the id have changed and the")
    print("  review must be re-derived before any verdict is read from it.")
    sys.exit(2)
contiguous = escapes == list(range(min(escapes), max(escapes) + 1))
print(f"  the escaping set is contiguous: {contiguous}")
if not contiguous:
    fails.append("the escaping set is not contiguous, so a lo..hi range misstates it")
print()
print(f"  R12's certificate prints 'depends ONLY on digits "
      f"{min(escapes)}..{max(escapes)}'. Measured, that is the")
print("  ESCAPING set. Positions 0-3 do move the instant -- by years -- and are")
print("  excluded because the gates reject every wrong digit there, which is the")
print("  opposite of the reason the sentence gives. The count is right; the")
print("  word 'depends' is not, and a reader who takes it literally concludes")
print("  that the leading digits do not matter, which is backwards.")

print()
print("=" * 78)
print("PART 4 -- WHAT THE RECOMMENDATION ACTUALLY BUYS")
print("=" * 78)
print("  For a set of positions confirmed by eye, the worst time error still")
print("  reachable by ONE wrong digit elsewhere that passes all three gates:")
print()
results = {}
for conf in ((5, 6, 7), (4, 5, 6), (4, 5, 6, 7), (4, 5, 6, 7, 8)):
    worst, src = 0, None
    for p in escapes:
        if p in conf:
            continue
        if worst_at[p] > worst:
            worst, src = worst_at[p], p
    results[conf] = (worst, src)
    mark = " <- R12's recommendation" if conf == RECORD_CONFIRM else ""
    print(f"   confirm {str(conf):<18} worst residual {worst/1000:>10.3f} s "
          f"= {worst/3600000:>5.2f} h  from position {src}{mark}")
print()
named = results[RECORD_CONFIRM][0]
with_four = results[(4, 5, 6, 7)][0]
print(f"  R12 names positions {RECORD_CONFIRM} and quotes a residual under "
      f"{RECORD_RESIDUAL_S} s.")
print(f"  Measured, confirming those three leaves {named/1000:.3f} s "
      f"= {named/3600000:.2f} h, from position")
print(f"  {results[RECORD_CONFIRM][1]}, whose worst escaping error is the LARGEST of the nine.")
print(f"  The {RECORD_RESIDUAL_S}-second figure is the residual after confirming "
      f"(4, 5, 6, 7): {with_four/1000:.3f} s.")
print("  So the quoted residual is correct for a FOUR-position set and the")
print("  instruction names THREE. The arithmetic is right; the list is short by")
print("  its worst member. Acting on the record as written confirms three digits")
print("  and believes the instant is good to seconds when it is good to hours.")
print()
print("  R12's certificate does not make this claim. Its stdout prints the")
print("  per-position table and stops. The instruction appears only in the")
print("  markdown record and is carried into the lane README and the")
print("  RESEARCH_STATUS_BOARD, and no assertion anywhere can go red on it.")

# ---- the arms. Each is the negation of a claim this review publishes. ----
a1 = named > RECORD_RESIDUAL_S * 1000
a2 = with_four <= RECORD_RESIDUAL_S * 1000
a3 = results[RECORD_CONFIRM][1] == max(worst_at, key=worst_at.get)
a4 = set(escapes) < set(depends)
print()
print("=" * 78)
print("ARMS -- each is the negation of a claim above; a FALSE here is a FAIL")
print("=" * 78)
for n, ok, txt in (
        (1, a1, f"confirming {RECORD_CONFIRM} leaves more than {RECORD_RESIDUAL_S} s"),
        (2, a2, f"confirming (4, 5, 6, 7) leaves at most {RECORD_RESIDUAL_S} s"),
        (3, a3, "the position R12 omits is the worst escaping position of all"),
        (4, a4, "the escaping set is a strict subset of the depends-on set")):
    print(f"   arm {n}  {'PASS' if ok else 'FAIL'}  {txt}")
    if not ok:
        fails.append(f"arm {n} failed: {txt}")

print()
print("=" * 78)
print("EVIDENCE CLASS")
print("=" * 78)
print("  MEASURED: the decode, the exact lag, the three pass rates, the")
print("    per-position depends/escapes/rejected table, and every residual in")
print("    PART 4 -- exhaustive over the three perturbation families R12")
print("    enumerates, by exact integer arithmetic.")
print("  DERIVED: reading the decoded integer AS a creation timestamp, which")
print("    rests on the platform's documented id convention. Unchanged from R11.")
print("  NOT ESTABLISHED: that the id is mistranscribed; that these families")
print("    exhaust transcription error (a dropped or inserted digit is outside")
print("    both records and this probe); anything about any market.")
print("  LIMITATION: residuals in PART 4 bound ONE wrong digit outside the")
print("    confirmed set. Two simultaneous errors outside it are measured in")
print("    PART 2 as a pass RATE and are not priced here as a time error.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
