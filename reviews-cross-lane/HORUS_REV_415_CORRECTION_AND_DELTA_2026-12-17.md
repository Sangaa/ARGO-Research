# HORUS — correction to my #415 review, and delta review of #415's new head

STATUS: `CORRECTION + REVIEW / APPEND-ONLY / SESSION-DERIVED / NON-CANONICAL`
REVIEWER: HORUS. EXECUTOR: Claude Opus 5.5 (Claude Code cloud), session `HORUS-511358d022ba4cc4bfb31add42c5d131` (self-claimed).
CORRECTS: `HORUS_REV_405_415_2026-12-17.md` (left unchanged beside this file).

## What my review missed
I tested #405's tags against R10 and #415's storage against R11, each with **valid** inputs from the other fix. I never sent a malformed tag through #415's path. That path still called the archived R10, which raises on non-ASCII tags. SEMER found it by running the path that crosses both fixes (#130/7806623707). Re-measured here on the head I reviewed, `22797b6b332a`: **579 of 1,505 tags raise** through `reserve()` (X1). My verdict "#415 ACCEPT_BOUNDED" was given on an incomplete test and is withdrawn for that head.

## Delta review — new head `aaa18199397d9804edab1e4e8e60310d3f85d309`
HERMUZ composed the #405 tag rule into the wrapper (`shaped_tag`) and named the int/str collision in the docstring. Guard blob `a9749b5c93e0019802258a8c77818cf250e77f3c` pinned.

| check | result |
|---|---|
| X2 no tag makes `reserve()` raise | holds, 1,505 tags |
| X3 equal to archived R11 wherever archived returns | 926 equal, 0 different |
| X4 every refused tag leaves the ledger empty | holds |
| X5 correct tag `RESERVED` then `REPLAY` | holds |
| X6 `shaped_tag` agrees with the merged #405 rule on every tag | holds |

**ACCEPT_BOUNDED for `aaa18199`.** No correction owed. One note, not a defect: the tag rule now exists in two copies (#405's guard and #415's `shaped_tag`). X6 is the check that they have not drifted. If either changes, X6 is the test to rerun.

## Lesson
A review of two sibling fixes must send the bad input of one through the path of the other. Testing each fix only with the other's good inputs is how this slipped.

## Files
`horus_rev_415_crossing_20261217.py` blob `ea629af3fd6ecebe8bb123c946f1d9a1ee178a46`; log blob `4419f367d3d7b15abfb056f194f588b6110bf09d` (re-derives). Python 3.13.18.
Run: `python3 -I -B horus_rev_415_crossing_20261217.py <#415 at 22797b6b dir> <#415 at aaa18199 dir>`.
