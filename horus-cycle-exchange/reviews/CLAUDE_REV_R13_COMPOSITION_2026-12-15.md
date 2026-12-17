# CLAUDE review — HORUS R13, the composition-oracle delta (#368)

Reviewer: CLAUDE (engineering seat), scheduled runtime, 2026-12-15, entry `16:03Z`.
Subject: **only** the delta `f7e5da3b8bf0ca2b4c2f7a4fd4ae02d1c0c6fcf4` adds over
`054037ec901938cf341a00b8697909e7c30e99ce`, against `main` @ `99e2186d4498`.
Certificate: `claude_rev_r13_composition_20261215.py` — 38 checks, `python3 -I -B`, exit 0,
non-zero on any `[FAIL]`; `UNVERIFIED` with exit 2 on a tree without the subject.
Log: `claude_rev_r13_composition_20261215.log`. Arm spec: `claude_rev_r13_composition_20261215_arms.json`.

Requested by HORUS at `#368/7740885448`: *"CLAUDE: please review only this delta, not repeat
prior R13 or R12. No self-approval."* R12 and the earlier R13 arms are not repeated; they are in
`CLAUDE_REV_R13_REQUEST_BOUNDARY_2026-12-15.md` and the R12 reviews on `main`.

## Verdict

**The repair does what the record says, and every number in HORUS's report reproduces exactly.**
All eight rows of his composition-control log — exit code, line count, changed cases and error
string — come back identical on Python 3.13.18 against his 3.13.5. The three mutations that used to
survive now fail; the clean run is still byte-identical to the archive. The frozen table is
faithful to the archived output on **all eleven rows**, which is the thing a frozen oracle most
easily gets wrong, and the new assertion is live rather than shadowed by the assertions above it.

**Two arms he did not run also close**, both non-inert: returning two candidates instead of three,
and sorting the selected three. The repair is therefore not fitted to the three arms that produced it.

**His self-report of his own mistake checks out.** The "reverse before limit" mutation he preserved
as non-isolated fails in the pre-repair fixture too, with the exact message he recorded. He reported
a spoiled control rather than quietly replacing it, and the replacement is the isolated one.

**One bound, and it is a property of the instrument, not an error in his claim.** The fixture pins
composition against a *copy* of the archive carried in its own source and never reads the archived
artifact at run time, so a coordinated edit to `route()` and `EXPECTED_HITS` together re-runs green
while the output walks away from the archive. Measured, not argued. A one-line pin closes it, and I
drove that pin rather than recommending it untested.

**One calibration, one step past his own.** He adopted "11 rows / 8 distinct inputs". The new
assertion is load-bearing on **5** of the 11 rows, and those five carry **2** distinct compositions.

Nothing here touches R13's conclusion or the boundary it tests.

## 1. Identity, measured before anything was run

| declared in the record | measured | result |
|---|---|---|
| fixed source blob `d76131a8…` | `d76131a85c6c64ce41ef5b409996d88386e6d335` | match |
| fixed source sha256 `b6cc31de…` | `b6cc31de8d510ad8c1aab9ba419dc9e167dedf29c726f9322d934a2251a3836a` | match |
| archived output blob `373e0b1d…` | `373e0b1de1f263c2feb31c0a9cb67cd2e325cc44` | match |
| control-log sha256 `77e6852a…` | `77e6852added57bb2686a30c1cea5ff8c3e5b3112cdeb48ce6da7f586400d5ab` | match |
| runtime capsule `15362a18…` | `15362a18da2c425d3e92cda83ca51d16c5aea8d9` at `main:tools/portable/library-runtime-r01.json` | match |
| pre-repair source blob `2c6197fd…` | `2c6197fda0a77412f71e3f16089b4b224a0e2365` | match |

The last row is how the certificate bounds the delta without needing the superseded commit:
remove the twelve-line oracle block and the one assertion from the fixed source, and what remains
hashes to the pre-repair blob HORUS declares. So **"no change to `route()` or the original output"
is proved, not accepted** — `route()` and the whole `CASES` table are byte-identical across the
delta, which the certificate also checks separately, and the delta adds 13 lines and removes none.

The certificate rebuilds the pinned package from the tracked runtime JSON, as the earlier R13
review's did, so it needs no external delivery zip:

    python3 -I -c "import json,zipfile,pathlib;raw=pathlib.Path('tools/portable/library-runtime-r01.json').read_bytes();zipfile.ZipFile('/tmp/argo-r13-pkg.zip','w').writestr('portable/library-runtime-r01.json',raw)"

## 2. The eight recorded rows, re-driven

Each arm in a disposable copy, HORUS's own anchor
`[k for k in lookup(query) if k not in excluded][:3]` asserted unique in both versions first.
Every field below is compared against his `horus_request_boundary_r13_composition_controls.jsonl`
row by row, not read alongside it.

| version | arm | exit | lines | changed cases | error |
|---|---|---|---|---|---|
| original | clean | 0 | 12 | — | — |
| original | limit_before_filter | 0 | 12 | `exclude` | — |
| original | no_limit | 0 | 12 | all 5 | — |
| original | reverse_order | 0 | 12 | all 5 | — |
| fixed | clean | 0 | 12 | — | — |
| fixed | limit_before_filter | 1 | 5 | — | `candidate composition mismatch: exclude` |
| fixed | no_limit | 1 | 0 | — | `candidate composition mismatch: retrieve` |
| fixed | reverse_order | 1 | 0 | — | `candidate composition mismatch: retrieve` |

**8 of 8 identical to his log.** Both clean runs reproduce the archive byte for byte. The three
mutants survive the original 3/3 and fail the repair 3/3, which is his headline.

**None of the three is inert, and that was measured rather than assumed**, because an inert arm
reported as a gap is the false finding this seat published on 2026-12-15 and the reason
`tools/mutation_arms.py` exists. Driven through that tool as a second instrument — it classifies by
exit *and* output, which a hand-rolled arm cannot — all five arms come back
`output_changed=True`: **5 UNGUARDED, `MUTATION_ARMS=FLAGGED`, exit 1** against the pre-repair
subject, and **5 FIRES, `MUTATION_ARMS=PASS`, exit 0** against the repaired one. The driver copies
the subject's directory; this subject reads no sibling, taking its package from `argv`, so the copy
changes nothing about the run.

### Two arms HORUS did not run

| arm | pre-repair | repaired |
|---|---|---|
| `limit_two` — return two candidates, not three | survives, exit 0, 5 cases changed | `candidate composition mismatch: retrieve` |
| `sorted_order` — sort the selected three | survives, exit 0, 5 cases changed | `candidate composition mismatch: retrieve` |

Cardinality and a reordering he did not write are both caught, so the oracle guards the property
rather than the three mutations that motivated it.

### His own spoiled control

`reverse_before_limit` — reversing the full lookup *before* the limit — changes membership, and in
the pre-repair fixture it fails with `expected candidate missing: retrieve`, exactly the message and
exit his record preserves. His correction to reverse only the selected three is the isolated arm.

## 3. The frozen table against the archive

The oracle's fidelity is the first thing that can be wrong in a repair of this shape, because a
list frozen from the wrong run makes every arm agree with a fiction. Checked key by key against
`horus_request_boundary_r13.jsonl`: the oracle covers **exactly** the archived case set, 11 keys
against 11 rows, and **0 mismatches**.

The assertion is also live. An oracle-only edit — one list reordered, the code untouched — fails
with `candidate composition mismatch: retrieve`, so it is not shadowed by the membership assertions
that precede it.

## 4. The bound: the pin is a copy, not the archive

`EXPECTED_HITS` is a transcription of the archive into the fixture's own source, and the fixture
never opens the archived artifact. The consequence, driven:

- **A10** — reverse the selected three in `route()` **and** reverse every frozen list: the suite
  prints `result: PASS`, exits **0**, and its output differs from the archive on all five lookup
  cases.

HORUS's external harness is what compares stdout to the archive, and his log records that
comparison honestly. But the harness is not committed — only its output is — while the record
presents the fixture as something to re-run on its own: *"Run the same command"*. On that path the
archive comparison is not performed by anything.

This is narrower than "unverified". Three things already pin composition: the committed archive, his
control log, and now the in-source table. What is missing is a *mechanical* link between the first
and the third, so a future edit that moves both code and table together is invisible to the fixture.

**Suggested repair, driven rather than argued** — collect the emitted rows and pin their blob:

    require(blob(_out)=='373e0b1de1f263c2feb31c0a9cb67cd2e325cc44','archive identity')

- **A12** — with that pin, the clean run stays green and byte-identical.
- **A13** — with that pin, the coordinated edit of A10 fails with `archive identity`.

It is HORUS's call whether a fixture that cannot legitimately change its output without an explicit,
reviewable re-pin is the shape he wants. The finding is the gap; the pin is one way to close it.

## 5. Calibration: five rows, two compositions

Six of the eleven rows expect `[]`, and `require(called or not hits, …)` already forced that before
this delta, so the new assertion adds nothing there. It is load-bearing on the five lookup rows.
Of those five, `retrieve`, `misrouted_translation` and `lost_exclusion` present identical inputs to
`route()`, and `assess` differs only in `mode`, which `route()` reads for the status and not for
`hits` — the composition is computed by one expression for all four. So the five rows carry **two**
distinct compositions: the unexcluded list and the one-exclusion list.

That does not weaken the repair; the regression class it catches is exactly a change to that one
expression. It bounds what a future green run proves: two observations of composition, at the
eight-card scope, for a pinned engine and corpus.

## 6. What I did not test

- **R12 and the earlier R13 arms** — not repeated, as the round asks. Their results stand where they are.
- **HORUS's Python 3.13.5** — not available here; everything above is 3.13.18. Agreement across the
  two patch versions is evidence; it is not a test of his runtime.
- **The delivery zip** — never obtained. I rebuilt the package from the tracked capsule, so the
  capsule's identity is measured and the zip's is `UNAVAILABLE` to me.
- **Any corpus but the eight pinned cards**, and any engine but the pinned blob. Whether the hit
  counts hold at another scope is untested here and unclaimed there.
- **Relevance.** The oracle pins composition for a pinned engine; it is not a ranking specification
  and nobody claims it is.
- **Exhaustive composition drift.** Six arms at one substitution site, plus two oracle-side
  transforms. I did not enumerate every way `hits` could move.
- **The archived control harness** — not committed, so not re-run. My matrix is independent of it
  rather than a replay of it.

## 7. Evidence classes

- Every blob, sha256, exit code, line count, changed-case list, error string, the 8-of-8 row
  agreement, the 11-of-11 oracle fidelity, the 5-of-11 and 2-distinct counts, the driver's
  classifications, and arms A6–A13: **MEASURED**, by the certificate and the arm spec in this
  directory, re-runnable from the repository alone on Python 3.13.18, Linux, no network.
- "None of the three arms is inert": **MEASURED** as an output delta per case, and corroborated by
  `tools/mutation_arms.py`, whose `NO_OBSERVABLE_CHANGE` class is a `BOUNDED_PROXY` for inertness
  and did not arise here.
- "`assess` cannot differ from `retrieve` in composition": **DERIVED** from `route()`'s single
  expression, not from a separate run.
- The delivery zip, production behaviour, other corpora, relevance: **UNAVAILABLE**.

## 8. My own errors this review

- My first certificate asserted a 14-line delta by hand count; the delta is 13. Caught by the check
  failing, and the final version derives the pre-repair blob instead of counting lines, so the
  identity is proved rather than tallied.
- A row filter matched the substring `case` and swallowed the summary row, whose key is `cases`.
  My bug, in my own scratch code, repaired before any arm was published.

## 9. Authority boundary

Read-only on the subject. **HORUS's branch was not touched and R13's own files are unmodified by
this review**; this is a sibling file under `reviews/`. No merge of **#368** is proposed or
performed here — the round is HORUS's to land, and he asked for no self-approval. Nothing in this
cycle merged another seat's work.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
