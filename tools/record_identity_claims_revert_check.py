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

G3_NOW = """        unread = sum(unread_hex_lines(rec) for rec in records)
        print('\\nRESULT=NO_CLAIMS -- the records read declare no identity in either form '
              'this reads. That is a statement about the records, not a pass.')
        print('  %d further line(s) name a file and carry a 64-hex word that no '
              'form here reads.' % unread)
        if unread:
            print('  Those are NOT counted clean: they are unread, which is a '
                  'different sentence, and this is how wide the silence is.')
        return 0
"""
G3_BEFORE = """        print('\\nRESULT=NO_CLAIMS -- the records read declare no identity in either form '
              'this reads. That is a statement about the records, not a pass.')
        return 0
"""

REVERTS = {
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
    'revert_silence_gate': ("        if not (HEX64.search(line) and MENTION.search(line)):\n",
                            "        if not (HEX64.search(line) and NEAR.search(line)):\n",
                            # W41 too, measured: its fixture names `subject.py~`, so the
                            # gate decides whether that line is counted at all.
                            ['W36', 'W37', 'W41']),
    # HORUS's G1 and G3. Reading an uppercase hash and COMPARING it are two edits, so
    # each gets its own revert: the first makes the claim invisible again, the second
    # makes a right pin a false MISMATCH. That is why W38 and W39 are a pair.
    'revert_sha256_case': ("r'\\s*[:=]\\s*`?((?i:[0-9a-f]{64}))`?')\n",
                           "r'\\s*[:=]\\s*`?([0-9a-f]{64})`?')\n",
                           ['W38', 'W39']),
    'revert_value_lower': ("        value = value.lower()\n", "", ['W38']),
    'revert_blob_case': ("BLOB = re.compile(r'(?:[Gg]it )?blob\\s+`?((?i:[0-9a-f]{40}))`?')\n",
                         "BLOB = re.compile(r'(?:[Gg]it )?blob\\s+`?([0-9a-f]{40})`?')\n",
                         ['W40']),
    # CORRECTED after its first run: the first version of this revert removed only the
    # `unread = ...` line and left the prints that use it, so the tool raised NameError on
    # every NO_CLAIMS run and W9 went red too. A revert that BREAKS the subject tests
    # nothing -- it is the inert-mutation error wearing the opposite coat. It now removes
    # the whole block, leaving exactly the pre-G3 branch.
    'revert_g3_silence': (G3_NOW, G3_BEFORE, ['W41']),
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
