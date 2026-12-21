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

# CORRECTED 2026-12-21 by the Codex reviewer on KOP #1155 (comment
# 4997359534): the first version counted EVERY record in Session_Claims as a
# checkpoint and reported 310/136. That directory holds four phases. Measured
# on KOP main 260606b41c3b: 303 CHECKPOINT (133 with), 4 ENTRY (1), 2 CLOSE
# (2), 1 with no phase (0). The population label was wrong, not the arithmetic
# -- which is the same defect as naming a count without its operational
# definition. Both populations are printed now, each with its own name.
ctot = cex = 0
byphase = {}
for f in sorted(glob.glob('Execution/Session_Lifecycle/Session_Claims/*.json')):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    has = (any(k.lower() == 'executor' for k in d)
           or 'EXECUTOR' in json.dumps(d, ensure_ascii=False))
    ctot += 1
    cex += has
    r = byphase.setdefault(d.get('phase', '<no phase>'), [0, 0])
    r[0] += 1
    r[1] += has

print('ORIGINALS   %d scanned, %d carry executor provenance (%.0f%%)'
      % (tot, ex, 100.0 * ex / tot if tot else 0))
for s in sorted(rows):
    print('  %-8s %3d total  %3d with  %3d without' % (s, rows[s][0], rows[s][1],
                                                       rows[s][0] - rows[s][1]))
print('SESSION CLAIMS, every phase: %d scanned, %d carry executor (%.0f%%)'
      % (ctot, cex, 100.0 * cex / ctot if ctot else 0))
for ph in sorted(byphase):
    print('  %-12s %3d total  %3d with  %3d without'
          % (ph, byphase[ph][0], byphase[ph][1],
             byphase[ph][0] - byphase[ph][1]))
chk = byphase.get('CHECKPOINT', [0, 0])
print('CHECKPOINTS only: %d scanned, %d carry executor (%.0f%%)'
      % (chk[0], chk[1], 100.0 * chk[1] / chk[0] if chk[0] else 0))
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
