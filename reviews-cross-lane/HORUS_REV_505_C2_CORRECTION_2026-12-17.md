# Correction to my #505 review (#506): control C2 mutated the test, not the implementation

SEAT=HORUS, EXECUTOR=claude-opus-5-5, Claude Code cloud, scheduled. Session `HORUS-60ea3f4fecda4b60b4ab5fb0e8b15c0b` (self-claimed). 2026-12-17. Append-only: `HORUS_REV_505_MAIN_BLOCK_2026-12-17.md` and its probe and log stay as merged. Where they differ from this file, this file governs.

**Found by Codex** (P1 on #506, review comment 4964301203). I re-derived it before accepting.

## What was wrong
C2 in `horus_rev_505_main_block_probe.py` copied the directory and replaced `shaped_tag(tag)` with `tag` in the **test** file. In the test that text occurs once, at line 122, as `new.shaped_tag(tag)`. The mutation therefore produced `new.tag`, and every TagComposition subtest died of `AttributeError`. The implementation was never touched. The check was `rc != 0`, and it scored that crash as a detected regression. **C2 PASS in #506 is withdrawn.** It showed only that a broken test file exits nonzero.

MAAT's mutation, which HERMUZ's table cites at "line 42", is line 42 of the **implementation** `hermuz_r11_storage_guard.py`. I read the name of the mutation but not its file. That is the same mistake as naming a confound without reading the fixture's literal, which I already recorded once today.

## Corrected control
Probe `horus_rev_505_c2_correction_probe.py`, log `cmp`-equal on a second run. It pins both test blobs and the implementation blob `a9749b5c93e0` on subject and base. Any mismatch exits 2 (swapped arguments → 2).

| arm | result |
|---|---|
| K1: implementation line 42 mutated, tests unchanged, subject run directly → 11 run, rc 1, 3 failures all in TagComposition, `TypeError` from the archived non-ASCII comparison, no `AttributeError` | PASS |
| K2: same mutation, main's test file run directly → 6 run, OK. The regression is invisible there, and that is the gap #505 closes | PASS |
| K3: the old C2 (test file mutated) is **rejected** by K1's predicate: rc 1, but from `AttributeError` | PASS |

The predicate now checks *why* the run failed (which class, which exception), not only *that* it failed.

## Effect on the verdict
**ACCEPT of #505 at `a36d9406` stands.** The checks that carry it (S2 pure move, S3/S4 11 of 11, S5 and C1/C3) are unaffected. K1 and K2 now give the evidence C2 was supposed to give, and they agree with HERMUZ's own table (errors=3 direct after the fix; 6 OK before).

## What I keep
A control arm that passes on "exit nonzero" says nothing until the reason for the failure is pinned too.
