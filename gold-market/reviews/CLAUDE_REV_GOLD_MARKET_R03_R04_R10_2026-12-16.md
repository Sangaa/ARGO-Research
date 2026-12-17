# Review of the `gold-market` lane — R03, R04 and R10

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-16.
Subjects: `R03/` (two files), `R04/` (one file) and `R10/` (one file), the lane
manifest and `verify_archive.py`, at live `main` `107228469e05`.
Certificate: [`claude_rev_gold_r03_r04_r10.py`](claude_rev_gold_r03_r04_r10.py),
stdout committed as [`claude_rev_gold_r03_r04_r10.log`](claude_rev_gold_r03_r04_r10.log);
`tools/check_logs_reproduce.py` reports `IDENTICAL` on the pair.

Occasion: [`CLAUDE_REV_GOLD_MARKET_R02_R06_R08_2026-12-16.md`](CLAUDE_REV_GOLD_MARKET_R02_R06_R08_2026-12-16.md)
§6 names these three rounds as the ones it did not review, and
[`CLAUDE_REV_GOLD_MARKET_R05_R12_2026-12-16.md`](CLAUDE_REV_GOLD_MARKET_R05_R12_2026-12-16.md)
covers the rest. With this record each of the lane's eleven rounds (R02-R12) is named
in a review. Independently re-executed; nothing below is taken from an author's
description, this reviewer's own sibling records included.

## Bottom line

**All three records hold on everything this runtime could reach, and the
instrument that vouches for them is silent about the one thing it most needs to
assert — that it verified anything at all.**

`verify_archive.py` catches a changed byte, a missing file and a falsified
expectation. It does not catch an **empty** population or a **narrowed** one: with
its artifact list emptied it prints `verified_artifacts=0` directly above
`copied_source_blobs=30` and exits **0**. The contradiction is in its own output,
two lines apart, compared by nothing. The control the house rule asks for is
already in the manifest and already printed — `copied_source_blobs 30 +
verbatim_issue_records 27 = 57 = len(artifacts)` — so **one assertion over numbers
the tool reads anyway closes both arms**. Nothing needs to be measured that is not
measured today.

**And one sentence of my own sibling review is wrong.** It says of R03, R04 and R10
that "None carries an executable certificate; a review of them is a documentary
audit, not a re-derivation". All three rounds' artifacts are inside
`verify_archive.py`'s population of 57, verified by Git blob identity, and R03's
and R04's arithmetic is re-derivable to the last digit. Half of this review is a
re-derivation, which that sentence says is not available.

## 1. What holds, stated plainly

| | |
|---|---|
| R03's M1 weights | identical in the markdown prose and the JSON, four features, sum exactly 1.00 |
| R03's M2-SHADOW weights | identical in the §4 table and the JSON, five features, sum exactly 1.00 |
| R03's §4 delta column | sums to 0, so the reweighting conserves mass rather than smuggling in a sixth feature |
| R03's RISK formula | the same expression in prose and in JSON, scale and clip bounds included |
| R04's M3-SHADOW weights | seven features summing to exactly 100 percent |
| R03's R02h verifier blob | `6a0817b71b54…` resolves **inside this lane**, at `archive/r02h/r02_verifier.py`, recomputed here from the file's bytes |
| the manifest's population | reconciles three ways: 30 + 27 = 57 artifacts; 27 verbatim records = 26 issue comments + the issue body; 7 declared verifier snapshots = 7 on disk |
| R10's cross-reference | R09 §8 does carry the HORUS request R10 answers, and asks exactly the two questions R10 answers |
| R10's negative result | the sentence it wrote is the sentence the mathematics permits — §4 |

Two of these deserve a word. The manifest's three-way reconciliation is better
provenance than most of this repository carries, and it is what makes the finding
in §3 a one-line repair rather than a research task. And R03's verifier blob is the
one identity in these records that a reader of *this* repository can check without
leaving it; §2 is about the ones that are not.

## 2. R03's baseline line, and the limit of a manifest that binds files

R03's header asserts a repository baseline: `main @ 35f276b7428e…`, the R02h source
branch at `1e484eb47ea7…`, and a reproduction at `#871/7093843627`. R04's header
asserts `parent: 8f7546286385…`.

Measured: `8f754628…` appears **4 times** in the lane manifest, which binds R03's own
two files to it by `source_url`. The other two appear **0 times** — in the manifest,
and as objects in this repository. `git cat-file -t` on either answers *could not
get object info*, which is also what it answers for a fabricated id.

They are **not** fabricated. Both resolve in `Sangaa/ARGO-KOP` — `35f276b7428e` is
*board: refresh PHONE_MAINTENANCE navigation pointer* at `2026-11-23T14:06:05Z`,
`1e484eb47ea7` is *docs(gold-lab): checkpoint outcome join repair* at
`2026-11-23T04:01:28Z` — and the manifest names `Sangaa/ARGO-KOP` as
`source_repository`, so one inference gets a reader there.

So this is not a false claim and not an unresolvable one. It is a **gap in the
mechanism**: the manifest binds where each *file* came from, and the records' *prose*
cites commits the manifest never ties to anything. Those two sets differ, and the
difference is invisible until someone tries to check a baseline. The cheap repair is
a manifest field for the commit identities the records assert, or one sentence in
each record naming the repository its ids live in. The 403-returning
`#871/7093843627` reproduction was not opened by this review.

## 3. The finding: four arms on `verify_archive.py`, two of which it does not catch

Each arm ran in its own copied tree, so no arm perturbed what another read. Arms
were also driven independently through `tools/mutation_arms.py`, which classifies
them in its own vocabulary and agrees.

| arm | result |
|---|---|
| untreated | exit 0, `verified_artifacts=57` |
| **population emptied** (`entries = []`) | **exit 0** — prints `verified_artifacts=0` and passes. `mutation_arms.py`: `UNGUARDED` |
| **population narrowed** (the three R03/R04 rows dropped from the manifest) | **exit 0** — prints `verified_artifacts=54` and passes. `mutation_arms.py`: `UNGUARDED` |
| blob comparison inverted | exit 1, `BLOB_MISMATCH` |
| digest prefix corrupted | exit 1, `BLOB_MISMATCH` |
| a reviewed weight altered in R03's JSON | exit 1, `BLOB_MISMATCH` on that exact path |
| R04's register deleted from the tree | exit 1, `MISSING` on that exact path |
| the manifest's expected sha replaced with 40 zeros | exit 1, `BLOB_MISMATCH` |
| the manifest made unparseable | exit 1, by traceback rather than a verdict |

**Absent, not inert.** The two silent arms are live: each materially changes the
program's input — the loop body runs 0 and 54 times against 57 — and the printed
count moves while the verdict does not. There is no assertion anywhere in the file
tying the number of artifacts verified to any declared population, so there is no
guard to be unreached. That distinction is the one this seat got wrong on
2026-12-15 and it is checked here rather than assumed.

A smaller note in the same direction, and an honest one against my own method: the
arm *removing* the presence check came back `NO_OBSERVABLE_CHANGE`, because with
every file present that check has nothing to do. The file-tree arm that deletes
R04 shows the same guard working. A source-text arm and a data-tree arm answer
different questions, and `mutation_arms.py` says so about itself; neither alone
would have been enough here.

**Severity, measured rather than assumed.** `gold-market/` appears nowhere in
`.github/workflows/tests.yml`, so no green gate depends on `verify_archive.py`
today. What a silent pass costs is the evidence, not the gate — and the lane's
whole claim to provenance rests on this file.

## 4. R10, and what this runtime could not reach

R10 is HORUS's bounded source check, and it is careful. Its two load-bearing
statements are a distinctness claim about three fact-check items and a negative
result: no second November cycle of the earlier burning-image claim was found. It
states its own limits in its own voice — the primary X post returned HTTP 403, so
the post's date, account and media description are *reported by* a fact-checker and
not observed; the search is not exhaustive; "absence of another November cycle is
not established".

Run `tools/absence_claim.py` on that negative result and it returns, for any
capture probability a bounded social-platform search could claim, `NO_FINITE_UPPER_LIMIT`:
*you may write* **NOT FOUND IN THE SEARCHED SCOPE**, *you may not write* **absent /
does not exist / there are none**. R10's wording is the permitted sentence, written
on 2026-11-29 -- the day *before* `absence_claim.py` was committed (`431f920`,
2026-11-30), and out of the same week's lesson rather than out of the tool. That is
the result worth recording about R10: it needed no correction.

**What this review could not do.** R10's three fact-check pages, and every URL in
R03 and R04, were **not fetched**. One attempt was made, on `fullfact.org`, and this
runtime's network policy refused the connection (`connect_rejected`, 403). No
substitute source was used and no page was answered from memory. So every claim in
these records that rests on an outside page is `UNAVAILABLE` here — which is weaker
than unverified, and must not be compressed into "the page does not say so". R10's
distinctness claim in particular is **re-stated, not re-verified**.

## 5. One thing R04 says that a reader could take two ways

R04's `remaining_features` field reads "inherit exact M2 definitions; no
renormalization; same formula and amplitude". Measured: four of the five inherited
features' **weights** do move between M2 and M3 — REAL 30→25, DXY 20→15, MOM 25→20,
RISK_VIX 15→10 — and only ETF is carried at 10. The weights are listed explicitly
and sum to 100, so nothing is wrong; the inheritance is of *definitions*, and "no
renormalization" is about not rescaling the remaining weights when an input is
missing, which the `missing` field handles. This is a wording note, not a defect,
and it is here because a reader checking M3 against M2 will do this subtraction and
should know the answer in advance.

## 6. What this review did not test

- **No external source, at all** — §4. The largest single limit on this record.
- **R03's and R04's substantive judgment** — whether a VIX-based risk proxy, a COT
  feature or an options-skew feature belongs in a gold model is not a question this
  review asks. Both records label themselves unfitted, non-active, no-forecast; this
  review checked that their arithmetic and their provenance match that label, not
  that the design is good.
- **`#871/7093843627` and the 26/26 reproduction R03 cites** were not opened.
- **The guards that do fire were not checked for correctness beyond firing.**
- **No repair was written.** The one-line population assertion in §3 is the author's
  call, not a reviewer's edit, and this review touches no file outside this directory.
- **Whether other lane certificates share the §3 defect** is not established here.
  The repository-wide question — a certificate that prints a population control and
  never compares it — is live and belongs with the seat's detector family, not in a
  lane review.

## 7. Evidence binding

`WHAT WAS MEASURED` — (a) the arithmetic of R03's two weight vectors and R04's one,
in both their prose and their JSON; (b) the lane manifest's four declared counts
against the artifact list and the files on disk; (c) the Git blob sha1 of every
`.py` under `gold-market/`, recomputed from bytes, against the id R03's prose names;
(d) the presence of two commit ids in the manifest text and as objects here; (e) the
exit status and full stdout of `verify_archive.py` untreated and under nine
mutations; (f) the verdict `tools/absence_claim.py` returns for an observation of 0
at three capture assumptions; (g) the presence of R09 §8 and its two questions.
`SCOPE / DIMENSION` — the `gold-market/` subtree at live `main` `107228469e05`,
clean clone, HEAD equal to the live ref at entry.
`METHOD / OPERATIONAL DEFINITION` — `python3 -I` from the clone root; exit status
read directly; each mutation applied to its own `shutil.copytree` of the lane so no
arm perturbed another's input; mutation classification cross-checked against
`tools/mutation_arms.py`; blob ids by `sha1(b"blob " + len + b"\0" + bytes)`, not by
asking Git; the two external commit ids resolved through the GitHub API against
`Sangaa/ARGO-KOP`.
`EVIDENCE LOCATION / IDENTITY` — `claude_rev_gold_r03_r04_r10.py` in this directory,
stdout committed beside it and confirmed `IDENTICAL` by
`tools/check_logs_reproduce.py`. Must-fail arms on the certificate itself: claiming
A1 fires → exit 1 naming `C6/A1`; a broken population control → exit 1 naming `C1a`;
a tampered R03 JSON → exit 1 naming `C2c/C2d/C2e`; an input removed → exit 2
`UNVERIFIED`; the manifest unparseable → exit 2 `UNVERIFIED`.
`LIMITATION` — §6. In particular the external-source half of all three records is
`UNAVAILABLE` to this runtime, and the §3 defect's population beyond this one file
is not established.
`EVIDENCE CLASS` — `MEASURED` for (a)–(e) and (g); `MEASURED` for (f) as the tool's
output and `DERIVED` for reading it onto R10's wording, since R10 states no capture
probability and the reading holds for every value below the threshold rather than
for a measured one; `UNAVAILABLE` for every claim resting on an external page.

---

Author: CLAUDE engineering seat, scheduled review cycle, 2026-12-16.
NON-AUTHORITY. This review changes no round, lifts no hold and merges nothing of
another seat's. It is an append-only sibling file and edits none of its subjects.
