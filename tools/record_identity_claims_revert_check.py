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
    # The normalisation #649 wrote into `_claims_in_unused`, here on the live path.
    # Reverting it leaves the patterns wide -- the claim is still READ, so #649's W38 and
    # #653's W41/W42 all stay green -- and the comparison case-blind. That is exactly the
    # state main is in, and the two arms it turns red are the only ones that notice.
    # This literal used to carry the line above it, because `_claims_in_unused` ended with a
    # byte-identical return and a two-match literal is refused -- as it was, on its first run.
    # That copy is now deleted, so the return is unique and the literal is the return itself.
    'revert_value_lower_live': ("    return [(kind, name, value.lower(), ln, n, far)\n"
                                "            for kind, name, value, ln, n, far in out]\n",
                                "    return out\n",
                                # W45/W46 joined this list on 2026-12-18, and this check is
                                # what noticed: both use UPPERCASE pins that are now READ on a
                                # two-name line, so reverting the normalisation leaves the
                                # RIGHT pin in each of them read-but-not-compared and charges it
                                # with disagreeing. The two-name arms therefore guard this half
                                # as well as their own. Recorded rather than narrowed -- an arm
                                # that guards two halves is coverage, and trimming the expected
                                # list to keep the line tidy would have been the lie.
                                ['W43', 'W44', 'W45', 'W46']),
    # SHA256's case class, restored 2026-12-18 after MAAT found that #653 removed it on a
    # one-name measurement where the paired form reads the value through HEX64 and the class
    # therefore decides nothing. On a two-name line SHA256 is the only form that reads, so
    # the revert is silent, not loud: NO_CLAIMS rc 0 with a wrong pin on the line. W45/W46
    # are the only arms that notice, which is why they use two names.
    'revert_sha256_case_class': ("                    r'\\s*[:=]\\s*`?([0-9a-fA-F]{64})`?')\n",
                                 "                    r'\\s*[:=]\\s*`?([0-9a-f]{64})`?')\n",
                                 ['W45', 'W46']),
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
    # 2026-12-18: HORUS's G2 turned this gate from `if not (...): continue` into a
    # positive branch, so the old literal stopped occurring and this entry read
    # UNVERIFIED -- the honest answer, but it left the half unexercised. Same
    # revert, current text.
    'revert_silence_gate': ("        if HEX64.search(line) and MENTION.search(line):\n",
                            "        if HEX64.search(line) and NEAR.search(line):\n",
                            # W40 joins W36/W37 here: its fixture is a `subject.py~`
                            # line, so it is counted through MENTION too and the same
                            # revert takes it down. Measured, not assumed.
                            ['W36', 'W37', 'W40']),
    # The fifth, sixth and seventh edits: HORUS's G1, G2 and G3 (review of #632).
    # Each is reverted on its own so that one instrument other than the arm file
    # says whether that half carries its arm.
    # Repointed before it ever shipped green: W38's own fixture goes through the
    # SHA256 form, so HEX64's half is bound by W41, not W38. Caught by this file
    # disagreeing with its author -- the second time that has happened here.
    'revert_hex_case': ("HEX64 = re.compile(r'\\b([0-9a-fA-F]{64})\\b')\n",
                        "HEX64 = re.compile(r'\\b([0-9a-f]{64})\\b')\n",
                        # Both: with the sha256 class back to lowercase, W38's
                        # `name: HEX` line also reaches the tool only through
                        # HEX64. Measured by this file, twice, against its
                        # author's first two expectations.
                        # W43 too, from the run: a value that is not READ cannot be
                        # MATCHED either, so the right-pin arm added beside W38
                        # falls with it. This list predates that arm.
                        #
                        # NARROWED to W41 alone on 2026-12-18, when SHA256's own class was
                        # restored and this check went NOT_LOAD_BEARING. The sentence above
                        # was true only while SHA256 was lowercase: W38's and W43's
                        # `- subject.py: HEX` lines now have a SECOND reader, so narrowing
                        # HEX64 alone no longer silences them. W41's fixture separates the
                        # two because its value stands behind a table pipe, which SHA256's
                        # `\s*[:=]\s*` shape does not match at all -- HEX64 is the only form
                        # that reaches it.
                        #
                        # Measured three ways before narrowing this list, so that the change
                        # records overlap and not a hole (MEASURED, 2026-12-18):
                        #   SHA256 narrowed alone -> W45, W46 red
                        #   HEX64  narrowed alone -> W41 red
                        #   both narrowed         -> W38, W41, W43, W45, W46 red
                        # Each class is still guarded by an arm on its own; the shapes that
                        # go red only when BOTH fall are the ones either class can read.
                        ['W41']),
    'revert_blob_case': ("BLOB = re.compile(r'(?:[Gg]it )?blob\\s+`?([0-9a-fA-F]{40})`?')\n",
                         "BLOB = re.compile(r'(?:[Gg]it )?blob\\s+`?([0-9a-f]{40})`?')\n",
                         # W44 too, from the run, for the same reason on the blob form.
                         ['W42', 'W44']),
    'revert_next_line_join': ("        elif (ONLY_HEX.match(line) and MENTION.search(prev)\n"
                              "                and not HEX64.search(prev)):\n"
                              "            n += 1\n",
                              "        elif False:\n"
                              "            n += 1\n",
                              ['W39']),
    'revert_no_claims_silence': ("              'this reads. That is a statement about the records, not a pass.')\n"
                                 "        say_silence()\n",
                                 "              'this reads. That is a statement about the records, not a pass.')\n",
                                 ['W40']),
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
