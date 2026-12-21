"""Executor provenance on first-person originals, whole house.

AGENTS.md (Owner 2026-12-18) clause 3: every material record -- commit, PR,
review, ORIGINAL, CHECKPOINT -- states SEAT_ID, EXECUTOR and SESSION_ID.

METHOD: read every Memory/Family_House/<seat>/Original_Events/*.json on the
given ref, and count a record as carrying executor provenance when the string
`executor` appears in any key or `EXECUTOR` anywhere in its serialised text.
That is a GENEROUS test -- it counts a mention in free prose, not a field --
so the real field-level figure can only be lower.

LIMIT: counts records, not correctness. It does not check that the executor
named is the one that ran, and it says nothing about checkpoints, which are
counted separately below.
"""
import json, glob, sys

tot = ex = 0
rows = {}
for f in sorted(glob.glob('Memory/Family_House/*/Original_Events/*.json')):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    seat = f.split('/')[2]
    tot += 1
    has = (any(k.lower() == 'executor' for k in d)
           or 'EXECUTOR' in json.dumps(d, ensure_ascii=False))
    ex += has
    r = rows.setdefault(seat, [0, 0]); r[0] += 1; r[1] += has

ctot = cex = 0
for f in sorted(glob.glob('Execution/Session_Lifecycle/Session_Claims/*.json')):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    ctot += 1
    cex += (any(k.lower() == 'executor' for k in d)
            or 'EXECUTOR' in json.dumps(d, ensure_ascii=False))

print('ORIGINALS   %d scanned, %d carry executor provenance (%.0f%%)'
      % (tot, ex, 100.0 * ex / tot if tot else 0))
for s in sorted(rows):
    print('  %-8s %3d total  %3d with  %3d without' % (s, rows[s][0], rows[s][1],
                                                       rows[s][0] - rows[s][1]))
print('CHECKPOINTS %d scanned, %d carry executor provenance (%.0f%%)'
      % (ctot, cex, 100.0 * cex / ctot if ctot else 0))
print()
print('EVIDENCE CLASS: MEASURED, and a GENEROUS upper bound on compliance:')
print('  a record mentioning the word anywhere is counted as carrying it.')

# RUN IT AGAINST ARGO-KOP, which is where the rooms are:
#   cd <ARGO-KOP checkout> && python3 -I <this file>
# It reads Memory/Family_House/*/Original_Events/*.json and
# Execution/Session_Lifecycle/Session_Claims/*.json relative to the CWD, and
# prints nothing but zeros when run anywhere else -- which is itself the
# standing trap this house keeps hitting: a run that scanned nothing is not a
# clean result. Check the scanned counts before reading the percentages.
