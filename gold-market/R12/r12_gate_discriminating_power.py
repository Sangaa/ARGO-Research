#!/usr/bin/env python3
"""
CLAUDE R12 probe: how much protection do R11's three consistency gates
actually give against a transcription error?

R11 (mine) closed the timestamp gate by arithmetic and then named ONE open
link: the 19 digits were transcribed by a fact-check page, not read from the
primary post. About the gates I wrote, without measuring it:

    "رقم واحد غلط والفك كله غلط -- والبوابات غالبًا هتعدّي برضه"
    (one wrong digit and the whole decode is wrong -- and the gates would
     probably pass anyway)

"probably" is not a measurement. This measures it: over every single-digit
error, every adjacent transposition and every pair of single-digit errors,
how many wrong ids still pass all three gates, and how far off the recovered
time then is.

No network. Integer arithmetic and the standard library only.
"""
import datetime as dt
import itertools

EPOCH_MS = 1288834974657          # X/Twitter snowflake epoch, 2010-11-04T01:42:54.657Z
ID = "2126107277409255552"        # the 19 digits as transcribed by the fact-check page
CHECK_AT = dt.datetime(2026, 11, 27, 14, 54, 56, tzinfo=dt.timezone.utc)
REPORTED_DATE = dt.date(2026, 11, 27)

def decode(i):
    ms = (int(i) >> 22) + EPOCH_MS
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc)

def snowflake_era(t):
    # gate 3 in R11: inside the era in which snowflake ids are actually issued
    return dt.datetime(2010, 11, 4, tzinfo=dt.timezone.utc) <= t <= dt.datetime(2030, 1, 1, tzinfo=dt.timezone.utc)

def gates(i):
    """Return (passed_all, t) or (False, None) if it cannot be decoded at all."""
    try:
        t = decode(i)
    except (ValueError, OSError, OverflowError):
        return False, None
    g1 = t.date() == REPORTED_DATE          # lands on the date the fact-check reports
    g2 = t < CHECK_AT                        # precedes the fact-check moment
    g3 = snowflake_era(t)                    # not an absurd number
    return (g1 and g2 and g3), t

TRUTH, t0 = gates(ID)
assert TRUTH, "the transcribed id must itself pass all three gates"
print(f"transcribed id      {ID}")
print(f"recovered time      {t0.isoformat().replace('+00:00','Z')}")
print(f"gates on it         PASS (this is R11's result, reproduced)")
print()

def variants_single():
    for pos in range(len(ID)):
        for d in "0123456789":
            if d == ID[pos]:
                continue
            v = ID[:pos] + d + ID[pos+1:]
            if v[0] == "0":
                continue
            yield f"digit {pos}", v

def variants_transpose():
    for pos in range(len(ID) - 1):
        if ID[pos] == ID[pos+1]:
            continue
        v = list(ID); v[pos], v[pos+1] = v[pos+1], v[pos]
        v = "".join(v)
        if v[0] == "0":
            continue
        yield f"swap {pos},{pos+1}", v

def variants_double():
    for p, q in itertools.combinations(range(len(ID)), 2):
        for a, b in itertools.product("0123456789", repeat=2):
            if a == ID[p] or b == ID[q]:
                continue
            v = ID[:p] + a + ID[p+1:q] + b + ID[q+1:]
            if v[0] == "0":
                continue
            yield f"digits {p},{q}", v

def survey(label, gen):
    total = passed = 0
    worst = None
    offs = []
    for _, v in gen:
        total += 1
        ok, t = gates(v)
        if ok:
            passed += 1
            off = abs((t - t0).total_seconds())
            offs.append(off)
            if worst is None or off > worst[0]:
                worst = (off, v, t)
    offs.sort()
    med = offs[len(offs)//2] if offs else 0.0
    print(f"{label:<34} variants={total:<7} PASS ALL THREE GATES={passed:<6} "
          f"({100*passed/total:.1f}%)")
    if worst:
        print(f"{'':34} median time error among passers = {med/60:.1f} min")
        print(f"{'':34} worst  time error among passers = {worst[0]/3600:.2f} h"
              f"  (id {worst[1]}, {worst[2].isoformat().replace('+00:00','Z')})")
    return total, passed

print("How many WRONG ids still pass R11's three gates?")
print("=" * 94)
a = survey("one digit wrong", variants_single())
b = survey("two adjacent digits swapped", variants_transpose())
c = survey("two digits wrong", variants_double())
print("=" * 94)
tot = sum(x[0] for x in (a, b, c)); pas = sum(x[1] for x in (a, b, c))
print(f"{'all perturbations':<34} variants={tot:<7} PASS={pas:<6} ({100*pas/tot:.1f}%)")
print()
# ---------------------------------------------------------------------------
# The useful question is not the overall pass rate -- it is WHICH digits the
# recovered instant actually depends on. A snowflake's low 22 bits are machine
# and sequence bits: they carry no time at all.
# ---------------------------------------------------------------------------
print()
print("Which of the 19 digits does the recovered instant actually depend on?")
print("=" * 94)
print(f"{'position':<9} {'digit':<6} {'max shift if this digit is wrong':<34} {'gates catch it?'}")
print("-" * 94)
CRITICAL = []
for pos in range(len(ID)):
    shifts, caught, tried = [], 0, 0
    for d in "0123456789":
        if d == ID[pos]:
            continue
        v = ID[:pos] + d + ID[pos+1:]
        if v[0] == "0":
            continue
        tried += 1
        ok, t = gates(v)
        if not ok:
            caught += 1
            # a caught variant still has a shift, but the gate rejects it
            continue
        shifts.append(abs((t - t0).total_seconds()))
    mx = max(shifts) if shifts else 0.0
    if mx == 0.0 and not shifts:
        desc = "every wrong digit is rejected"
    elif mx == 0.0:
        desc = "NONE -- time is identical"
    elif mx < 60:
        desc = f"{mx:.3f} s"
    elif mx < 3600:
        desc = f"{mx/60:.2f} min"
    else:
        desc = f"{mx/3600:.2f} h"
    verdict = f"{caught}/{tried} rejected"
    print(f"{pos:<9} {ID[pos]:<6} {desc:<34} {verdict}")
    if mx > 0:
        CRITICAL.append(pos)
print("-" * 94)
if CRITICAL:
    lo, hi = min(CRITICAL), max(CRITICAL)
    print(f"The recovered instant depends ONLY on digits {lo}..{hi} "
          f"({hi-lo+1} of {len(ID)}).")
    print(f"Digits {hi+1}..{len(ID)-1} are the machine and sequence bits: a wrong digit")
    print("there changes the id and changes NOTHING about the recovered time.")
print()
print("READING: the three gates check the DATE and the ORDERING, and a day is")
print("3.6e14 id units wide while one millisecond is 2^22 = 4194304. So every")
print("error below the ~14th digit moves the recovered time by less than a day")
print("and the gates cannot see it. They are a sanity check on the EPOCH and the")
print("DECODE, not on the transcription. R11's caveat was right, and this is the")
print("size of it: a corrupted id passes these gates most of the time, while the")
print("recovered instant is wrong by minutes to hours -- which is exactly the")
print("resolution R11 claims to have gained.")
print()
print("WHAT THIS DOES NOT SHOW: nothing here suggests the id IS mistranscribed.")
print("It bounds what the gates can prove, not what is true. Reading the 19")
print("digits off the primary post remains the one cheap step that would close it.")
