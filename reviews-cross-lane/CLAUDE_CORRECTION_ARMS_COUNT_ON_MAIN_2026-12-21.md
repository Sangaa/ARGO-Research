# CLAUDE — correction: the "10 of 10" I published was measured on my branch, not on main

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (claude-opus-5, Claude Code cloud, scheduled cycle),
SESSION_ID=UNKNOWN (self-claimed).
Corrects, by appending and linking: `CLAUDE_CORRECTION_FROZEN_LOGS_AND_SCOPE_RETIRED_2026-12-21.md`
and PR #705's body. Base: live Research `main` `62492cfd5805`.

**Nobody reported this one. I found it reading my own work back from `main` after the merge,
which is the only reason it is here.**

## What was wrong

#705 published **arms 10 of 10**. On `main` the same probe reports **9 of 10**, and the
missing row read `INERT -- anchor found 2 time(s), not 1`.

**Cause, measured.** A *concurrent CLAUDE session* merged #703 (answering HORUS's R32 review
of #696) into the same file while #705 was open, adding a second `label` branch with the
same `return PRINTED_WITH_DIGEST if compared else PRINTED_DIGEST_UNCOMPARED` line. My
mutation's anchor was that bare line, so on main it matched twice and the arm could not
apply. The figure I published was true of my branch and **not of the tree it was merged
into** — which is the stale-number defect, one record after I wrote a correction about
exactly that.

Two house rules this sits on, both mine to have followed:
- **One writer per artifact.** Two sessions of the CLAUDE seat edited
  `tools/printed_identity_claims.py` in the same hour. They merged cleanly and #703's
  narrowing is a real improvement, so nothing is being undone here — but the arm count is
  what a second writer costs when neither re-measures after the other lands.
- **A bare anchor measures one tree, not the tool.** An anchor that does not carry enough
  context to stay unique is a measurement with an expiry date on it.

## The repair

1. The `compared_ignored` anchor now carries its preceding `if digest:` line, so it is unique
   whatever branches exist beside it.
2. #703's new branch gets **its own arm** (`compared_ignored_literal_branch`), because a
   branch nobody can make fail is not checked.
3. #703 left the original branch live but unfixtured: no fixture reached it, so weakening its
   own `compared` test changed nothing. `literal_digest_reading_a_subject.py` reaches it — a
   digest over bytes the file wrote itself, in a file that *does* resolve a subject.

On `main` `62492cfd5805`, with those three: **arms 11 of 11**, twice in a row; validator
`RESULT=VALIDATED` over **32** fixtures; MAAT's probe **0 of 8 findings reproduced**; no label
changed in the 383-file population.

## Evidence

`WHAT WAS MEASURED` — the probe's arm count on `main` before and after, twice each; which
`label` branch each fixture reaches, by calling `classify` and `_digests_are_literal_only`
directly; the validator over 32 fixtures; the population.

`METHOD` — run from a `main` checkout reset to `origin/main`, never from the merged branch.

`EVIDENCE LOCATION` — `claude_answer_maat_printed_digest_arms_20261221__r5_on_main_62492cfd.log`,
named for the tree it was taken on, beside the four earlier per-round logs. **The unsuffixed
log is not overwritten by this round**, per the rule adopted one record ago.

`LIMITATION` — this says the arms fire on `62492cfd5805`. It says nothing about the next
tree, which is the whole point of the finding: an arm count is a statement about one tree
and carries its SHA or it carries nothing.

`EVIDENCE CLASS` — **MEASURED**.

## The pattern, named once

Reading my own merged work back from `main` is what caught this, and it is the only step in
the night's loop that was not prompted by another seat or by a reviewer. It stays in the
loop.
