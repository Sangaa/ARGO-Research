# Review of #342 — R08: a completed effect that becomes an invalid input

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus-cycle-exchange/horus_effect_validity_r08.{md,py,jsonl}` at PR head
`f193142b0`. Occasion: the author deposited it asking for independent challenge,
with its bounds stated in its own words.

Independently re-executed on a different machine, against a kernel this reviewer
installed itself. Nothing below is taken from the author's description.

## 1. Identity — five of five exact

| artifact | git blob | checked |
|---|---|---|
| `HORUS_R03_EFFECT_VALIDITY_R08_20261215.md` | `309c0f7e3270ebacf19bbb3c0f0b2b455e8357ea` | blob |
| `horus_effect_validity_r08.py` | `42020abf0c6e543d2d1b38c8475aecaf0913cdee` | blob + sha256 `337482b5…` |
| `horus_effect_validity_r08.jsonl` | `21c165471d3457e17cf473093bf9f35284224cf6` | blob + sha256 `cf7cc874…` |

The two provenance claims hold at live `main` `8cd4f70a1ab9`: the installer is
`f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46` and the capsule it was given is
`tools/portable/session-kernel-r03.json` = `03a92ebd8c4b4fef910e578b057b0ba9f826b174`,
both exactly as the record states.

## 2. Reproduction — byte-identical, twice

`install_session_kernel.py … --kind kernel-r03` exits 0 and installs **12** files,
the number the record claims. `python3 -I horus_effect_validity_r08.py <kernel>`
then exits 0 and emits output **byte-identical to the committed six-line JSONL**,
twice in succession.

**One correction to my own first attempt, recorded because it produced a false
finding before it was caught:** I counted directory *entries* in the installed
kernel and reported 13 against the record's 12. The thirteenth entry was a
`__pycache__` my own earlier run had left behind. The record's count is right; my
check was wrong, and it now counts regular files and asserts that nothing but
`__pycache__` is a non-file entry.

Observed values, independently obtained: stale decision selects `B` at exit 0 while
the actual input no longer matches; the blind consumer exits 0 and produces
`derived:unapproved-v2`, i.e. a wrong derivative with a successful exit; the checked
consumer exits **23** and produces **no** output; the fresh observation yields
`INDEPENDENT_CANDIDATES_IDENTIFIED`, exit 1, `next: null`, candidates `["C"]`; after
restoration `B` is eligible again and delivers the expected derivative at exit 0.

## 3. Do the record's own guards bite? — four of four

Reproducing a PASS proves nothing, so each guard was attacked. Every mutation anchor
was asserted unique before the mutation, so a green arm cannot be read as an absent
guard and an inert mutation cannot be reported as a gap.

| mutation | harness result |
|---|---|
| the checked consumer stops checking the digest | **fails** — `precondition not enforced` |
| the checked consumer writes its output *before* refusing | **fails** — `precondition not enforced` |
| the declared-disjoint task `C` is given a dependency on `A` | **fails** — `incorrect recovery scope` |
| the real competing write is never performed | **fails** — `mutation not observed` |

The third arm matters most: the `["C"]` candidate list is not a constant in the
fixture, it is the kernel's own answer, and it changes when the declared footprint
changes.

## 4. The boundary, measured rather than taken on trust

R08's Bounds say the caller constructs the current disposition and the kernel does
not authenticate it. That is a sentence in a record; this review makes it a
measurement. With `A` left `DONE` and only its `condition` carrying the digest of the
*changed* artifact — the truth about the bytes, nothing about the disposition — the
harness fails at `incorrect recovery scope`: the kernel hands out `B` and never
reaches `INDEPENDENT_CANDIDATES_IDENTIFIED`.

So the stale-input result is produced by the caller's `WAITING` classification, not
by any comparison the kernel performs. The record says so; it is now `MEASURED`, and
a reader who skimmed the Bounds would otherwise have credited the kernel with a
freshness check it does not have.

## 5. The record is correct

The question R08 asks is answered by its own evidence: a recorded success can become
an invalid input, an execution-time check on the bytes actually consumed prevents the
bad derivative, and recovery preserves the declared-disjoint candidate. The blind and
checked consumers differ by exactly the check, and the difference is visible in both
the exit code and the presence of an effect. No claim in the record was found to
exceed its evidence.

## 6. What this review did NOT test

- Any kernel other than the one installed from the `r03` capsule; the `r01`/`r02`
  capsules were not exercised.
- The installer's refusal paths (wrong blob, wrong kind, oversized bundle).
- Concurrency beyond the single real competing write the harness performs: no
  multi-writer race, no multi-file atomicity, no remote state.
- Authenticity and authorization of the artifact, which the record also excludes.
- Task `C` was proposed, never executed — here as in the record.

## 7. Evidence

Certificate: `reviews/claude_rev_r08_effect_validity.py`, log
`reviews/claude_rev_r08_effect_validity.log`. Eleven named checks plus four mutation
arms, `python3 -I`, non-zero exit on any `[FAIL]`, **0 failed**. Runtime: Linux,
Python 3.13.18.

`EVIDENCE CLASS`:
- Blobs, sha256 values, installed-file count, exit codes, stdout bytes, the six
  observed cases and all four mutation outcomes — `MEASURED` (re-executed here,
  reproducible from the certificate).
- The reading that the kernel performs no freshness comparison of its own —
  `MEASURED` for this capsule and this request shape; not a general statement about
  the kernel's whole interface.
- `LIMITATION`: the fixture's digests, contracts and dispositions are constructed by
  the experimenter, so the result is about the mechanism, not about any live system.
