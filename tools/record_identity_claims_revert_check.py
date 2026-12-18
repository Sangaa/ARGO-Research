"""Each half of the record_identity_claims repair, reverted on its own: the validator must go red.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 / Claude Code cloud, scheduled.
SESSION_ID=CLAUDE-SCHEDULED-REVIEW-2026-12-18T10Z (self-claimed).

WHY THIS EXISTS. record_identity_claims_validate.py stayed green on all 31 arms through
MAAT's six false passes AND through their repair. A validator that cannot go red when the
repair is reverted does not guard it: the next edit undoes it in silence, which is the
defect class this repository has now produced twice in one week. The four arms W32-W35
were added for that, and this file is the proof that each of them is load-bearing, which
the validator cannot state about itself.

WHAT IT MEASURES, narrowly. For each of the three edits in the repair, it restores the one
line as it was, runs the validator in a throwaway copy of tools/, and asserts that exactly
the expected arms print [FAIL] and the validator exits non-zero. Then it restores all three
and asserts the validator is green again -- without that last step a red result would be
indistinguishable from a validator that is simply broken.

WHAT IT IS NOT. It says nothing about whether the repair is correct, only that each part of
it is covered. A reverted edit that turns an arm red proves the arm notices that edit, not
that the edit was right.

Usage: python3 -I tools/record_identity_claims_revert_check.py <repository root>
Exit 0: every edit guarded and the validator green when restored. 1: an edit is unguarded,
the validator stayed green, or it did not recover. 2: a literal is missing or no root given
-- a check over a subject it could not find is UNVERIFIED, not a pass.
Evidence class: MEASURED on the tree it runs in.
"""

import re, shutil, subprocess, sys, tempfile
from pathlib import Path
TOOL = 'tools/record_identity_claims.py'
VAL = 'tools/record_identity_claims_validate.py'

def _root():
    if len(sys.argv) != 2:
        print('RESULT=UNVERIFIED -- give exactly one repository root; a check with no '
              'subject is a check that read nothing.')
        raise SystemExit(2)
    r = Path(sys.argv[1]).resolve()
    if not (r / 'tools' / 'record_identity_claims.py').is_file():
        print('RESULT=UNVERIFIED -- no tools/record_identity_claims.py under', r.name)
        raise SystemExit(2)
    return r

ROOT = _root()
REVERTS = {
    # The normalisation #649 wrote into dead code, here on the live path. Reverting it
    # leaves the patterns wide (the claim is still READ) and the comparison case-blind,
    # which is exactly the state main was in: W42/W43 red, W38 still green.
    # The literal below carries the line ABOVE it, because `_claims_in_unused` ends with
    # a byte-identical return and a two-match literal is refused (it was, first run).
    'revert_value_lower_live': ("            out.append(('sha256', pair[0], pair[1], line.strip(), 1, far))\n",
                                "            out.append(('sha256', pair[0], pair[1], line.strip(), 1, far))\n"
                                "    return out  # revert probe\n",
                                ['W42', 'W43']),
    'revert_checked': ("    checked = tally['MATCH']\n",
                       "    checked = tally['MATCH'] + tally['MATCH_BY_CONTENT']\n",
                       ['W32', 'W33']),
    # Repointed 2026-12-18 when EXT was split into EXT_ANY + the boundary: the old
    # literal stopped existing and this check REFUSED rather than quietly passing,
    # which is the behaviour its exit 2 is for.
    'revert_tilde': ("EXT = EXT_ANY + r'(?![A-Za-z0-9_~]|[.\\-][A-Za-z0-9_~])'\n",
                     "EXT = EXT_ANY + r'(?![A-Za-z0-9_]|[.\\-][A-Za-z0-9_])'\n",
                     ['W33']),
    # The third change, found by this check disagreeing with its own first expectation:
    # W35 stayed green when `checked` alone was reverted, because the CLEAN_WITH_UNCHECKED
    # branch is a separate edit. W35 guards THAT edit. Recorded rather than relabelled.
    'revert_branch': ("    if tally['UNRESOLVED'] or tally['MATCH_BY_CONTENT']:\n",
                      "    if tally['UNRESOLVED']:\n",
                      ['W35']),
    # The fourth edit, added after MAAT found that #623 hid a line it did not fix:
    # the silence counter back on NEAR, whose boundary it has no business carrying.
    # Repointed again: #649's G2 turned the single `if not (...)` gate into an if/elif
    # over the previous line, so the old literal stopped existing and this check REFUSED.
    'revert_silence_gate': ("        if HEX64.search(line) and MENTION.search(line):\n",
                            "        if HEX64.search(line) and NEAR.search(line):\n",
                            # Also W40, taken from the run rather than predicted: #649's G3
                            # arm names `subject.py~`, so this gate decides whether that
                            # line is counted at all. The pair that was listed here was
                            # written before that arm existed.
                            ['W36', 'W37', 'W40']),
}
src = (ROOT / TOOL).read_text(encoding='utf-8')
bad = 0
base = Path(tempfile.mkdtemp()) / 'w'
shutil.copytree(ROOT / 'tools', base / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
for name, (now, before, expect) in sorted(REVERTS.items()):
    if src.count(now) != 1:
        print(f'{name:<16} UNVERIFIED literal occurs {src.count(now)} times'); bad += 1; continue
    (base / TOOL).write_text(src.replace(now, before), encoding='utf-8')
    p = subprocess.run([sys.executable, '-I', str(base / VAL)], cwd=base,
                       capture_output=True, text=True, timeout=900)
    failed = sorted(set(re.findall(r'^\[FAIL\] (W\d+)', p.stdout, re.M)))
    ok = p.returncode != 0 and failed == sorted(expect)
    bad += not ok
    print(f'{name:<16} {"LOAD_BEARING" if ok else "NOT_LOAD_BEARING"} | rc {p.returncode}, '
          f'red {failed}, expected {sorted(expect)}')
    (base / TOOL).write_text(src, encoding='utf-8')
p = subprocess.run([sys.executable, '-I', str(base / VAL)], cwd=base, capture_output=True, text=True, timeout=900)
print(f'restored         {"GREEN_AGAIN" if p.returncode == 0 else "STILL_RED"} | rc {p.returncode}')
bad += p.returncode != 0
shutil.rmtree(base.parent)
print('RESULT', 'EVERY_HALF_GUARDED' if not bad else 'A_HALF_IS_UNGUARDED')
sys.exit(1 if bad else 0)
