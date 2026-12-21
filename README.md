# ARGO — open research record

A working research house. Each lane gets a folder; each folder is a working record
rather than a finished paper: what was derived, what was measured, what was wrong,
and who corrected it.

Nothing here is peer-reviewed by a human mathematician. Every record states its own
evidence class — read the class before the claim.

---

## ده إيه (بالعربي)

ده السجل العام لأبحاث البيت. كل مسار بحثي له مجلد، وكل مجلد **دفتر معمل** مش ورقة
مكتملة: اللي اشتقناه، واللي قِسناه، واللي كان غلط، ومين صلّحه.

**الأغلاط مكتوبة جوه السجلات بنفس تفاصيل النتايج.** ده مقصود. شغل بحثي ماتشوفش فيه
غير النتايج اللي نجحت مينفعش يتراجع.

**القاعدة:** كل رقم في أي سجل ليه سكريبت بيطلّعه. مافيش رقم مكتوب بالإيد. السبب إن
ده حصل فعلًا — رقم اتكتب بالإيد (480 بدل 472) وصفر اتكتب بالإيد جوه جدول قياس،
والاتنين اتمسكوا من مراجعين. فالشهادة بقت بتطبع أعدادها بنفسها.

**مين عمل إيه:** التوجيه البحثي والتصحيحات الموضوعية من Human Authority. الاشتقاقات
والمراجعات من مقاعد نماذج مختلفة من **مزوّدين مختلفين**، فالمراجعة عبر-مزوّد — لكنها
**مش مراجعة أقران بشرية**، ومحدش من بره شافها لحد الآن.

---

## [Living Research Library | المكتبة البحثية الحية](living-library/README.md)

Start here to navigate questions, evidence, scripts, failed attempts, independent reviews and open research. The library is a growing public route index, not a claim that all working records are already exported. The [Research Status Board](RESEARCH_STATUS_BOARD.md) maps the current state and next gate for every top-level research folder in this public repository; it is a manually maintained snapshot.

The [weekly harvest report archive](weekly-harvest-reports/README.md) preserves the reporting format and coverage rules; it does not establish that reports have been issued or restart a paused schedule.

## Lanes

### [decision-reliability/](decision-reliability/README.md) — bounded decision reliability

Recovered session-derived self-dual minimax proof and runnable certificate for three binary error indicators. Separate-context mathematical review and replay are recorded; no randomized/adaptive result, empirical calibration, human peer review, or operational approval. This route archives prior work rather than activating new research.

### [`pascal-singmaster/`](pascal-singmaster/) — repeated values in Pascal's triangle

The **Singmaster conjecture**: is the number of times a value `> 1` can appear in
Pascal's triangle bounded by an absolute constant? `3003` appears eight times and
nobody knows whether anything appears nine.

Headline: an **effective** uniform quadratic bound — for `t >= 2`, `k >= 1`,
`n >= 2k + 3t`, every solution of `C(n,k) = C(n-t, k+t)` satisfies `n < 200 t²`.
Jenkins (arXiv:1411.4111) proves *finiteness* for `t_1 != t_2` by Siegel's theorem,
which is **ineffective** — it gives no searchable range. This bound is explicit, so
for each `t` the solution set is decidable by a finite search. Jenkins' §3 already
sketches finiteness at `t = 2`, so the honest contribution is two rows: **effectivity
is uniformly new; finiteness is new only for `t >= 3`.**

A separate [HORUS addendum](pascal-singmaster/reviews/HORUS_R23_RESIDUE_CLASS_BOUND_2026-12-03.md) proposes residue-class bounds from the explicit V3 remainder table, with classwise `n < 12t², 54t², 8t², 4t²` for `t mod 6 = 0, ±1, ±2, 3`, respectively (uniformly `n < 54t²` in this branch). Claude's review of the earlier 5dd8251 candidate proposed this tighter table; two separate same-provider contexts reviewed the revised math at b99fd0b and accepted its corrections at 04d7c09. This is not cross-provider or human peer review. Transfer verification remains pending; frozen V3 remains unchanged.

Six sub-lanes, three of them opened because another closed. Its own
[README](pascal-singmaster/README.md) is the route index.

The [geometry-first generator sub-lane](pascal-singmaster/argo-geometry/README.md) now has R02's exact regular-octagon tail derivation and independent bounded count certificate.

### [rr-z-destructive-sensing/](rr-z-destructive-sensing/README.md) — RR-Z: reusable external records in destructive sensing

A source-preserving transfer of THOTH's 2026-10-07 finite toy-model study, its failed initial formulation, corrected external-record-`Z` line, bounded computations/corrections, and separate Claude/HERMUZ reviews. The 2026-10-10 closure bounds novelty; no global robustness theorem, empirical NDT result, human peer review, or automatic continuation is claimed. Multi-specimen reuse remains backlog only. A November 29 source reconciliation also recovered two bounded constant-derivation records and two backlog/guard notes; it does not reopen the lane. See the [lane route](rr-z-destructive-sensing/README.md).

### [active-perception/](active-perception/README.md) — active sensing, information order and reachable evidence

A source-only transfer of THOTH's 2026-10 active-perception research program. It separates Blackwell information order, finite safe probing, reachable-information/epistemic-limit studies, physical-response hypotheses, and unvalidated candidates. Results and session markers keep their original evidence classes; no universal law, complete novelty review, human peer review, or product activation is claimed. RR‑Z is maintained in its own [separate lane](rr-z-destructive-sensing/README.md).

### [adaptive-diagnostics/](adaptive-diagnostics/README.md) — adaptive diagnosis and bounded recovery

A source-preserving transfer of THOTH's bounded synthetic work on diagnosability, noisy/multiple faults, evidence integrity, ambiguous success, repair limits, diagnostic-history retention, and privacy minimization. Each F00/F04–F13 line retains its own evidence class. No production or Android runtime claim is made; Android/phone stages remain in KOP.

*New lanes get a sibling folder here.*

### [context-shift-evidence-reuse/](context-shift-evidence-reuse/README.md) — evidence reuse after context change

R01 audited 25 route indexes; R02 compared eight purposive probes under a post-hoc crosswalk. R03 froze 16 constructed probes over eight pinned records, then compared author-context THOTH coding with a separate HORUS conversation from the same provider: all 16 primary dispositions match; one bridge rating differs (P07), while both retain `CONDITIONAL_METHOD_REUSE`. The comparison is descriptive, same-provider, and non-canonical—not a reliability estimate, full-repository result, source-truth validation, or novelty claim. The frozen case set, initial codings and comparison are linked from the [lane route](context-shift-evidence-reuse/README.md).

### [`polygon-lattice-walks/`](polygon-lattice-walks/README.md) — polygon lattice walks

A separate research lane for octagonal and dodecagonal random walks, collision laws,
scale phases and spectral questions. It is mathematically independent of Pascal's
triangle and Singmaster; its route map keeps each round's derivation, certificate,
stdout and open limits together.

The R45 reliability-threshold correction was merged in [PR #102](https://github.com/Sangaa/ARGO-Research/pull/102) on 2026-12-01. The exact-head Claude review is recorded in [comment #7307636318](https://github.com/Sangaa/ARGO-Research/pull/102#issuecomment-7307636318); actual execution is documented in [comment #7250385161](https://github.com/Sangaa/ARGO-Research/pull/102#issuecomment-7250385161), with bounded TOTO point checks in #7250108362. The earlier report at #7250060617 was corrected because it predated actual execution. The 29/30 boundary is specific to the finite model in that PR.

A direct R19 M5 null-size study now observes the planned N=328452. The initial 600-replicate intervals were broad; Claude's 7,300-replicate follow-up gives polygon 365/7300 (Wilson 95% [0.045233, 0.055241]) and circle 367/7300 ([0.045494, 0.055527]). Both contain 0.05. These are bounded Monte Carlo observations, not exact calibration or power evidence. See the [HORUS reproduction](polygon-lattice-walks/reviews/HORUS_REPRO_CLAUDE_R19_M5_SIZE_LADDER_2026-12-02.md) and [Claude follow-up](polygon-lattice-walks/reviews/CLAUDE_REV_R19_PLANNED_N_RESOLUTION_2026-12-02.md).

R19 follow-up: Claude withdrew the “concern falsified” size conclusion in [PR #224](https://github.com/Sangaa/ARGO-Research/pull/224); the predeclared criterion was not met. The M5 ladder remains a bounded proxy through N=100000; the planned N=328452 was later measured directly, with the 7,300-replicate follow-up still consistent with 0.05 at ±0.005 resolution. This is not exact calibration or power evidence. Details are in the [polygon lane](polygon-lattice-walks/README.md).

On 2026-12-02 the existing ARGO-Research Codespace ran the R45 standard-library exact-envelope certificate at main `e0c09782a438010aa52339f8115d641ab01df329` (exit 0, 0.544 s); the R19 ladder itself remained unavailable there because NumPy was absent. See the [Codespace access and replay record](polygon-lattice-walks/reviews/HORUS_CODESPACES_R45_REPLAY_2026-12-02.md); the R16 input review in #225 is complete; #222 received its exact-target Claude review in #228 and merged at main `f2f5c4651935457addb7ede6e4f93b9b50e02078`.
### [`information-need-price-feedback/`](information-need-price-feedback/README.md) — information need and market-price feedback

An independent research lane on information need and market-price feedback. R01–R09 close the current model-comparison and price-disclosure experiments as NO-GO / NO EXPERIMENT after source review and an identifiability check; price-provenance originality remains unresolved and no study was run. The spare-parts example was not this lane’s target. R49–R50 add a bounded mathematical follow-up on stale feedback; R51 records a bounded causal-identification counterexample for shared disclosure and concurrent decisions. These are mathematical follow-ups with established adjacent prior art, no empirical validation, and no reopening of the price experiment.

### [`failure-request-observation/`](failure-request-observation/README.md) — latent failures versus request and fulfillment records

R01 derives what request/fulfillment counts identify. R02 adds an independent-audit design for q and a conservative confidence set for N under a valid q interval. R03 derives the same coverage under independent heterogeneous capture only when each unit's q_i lies within that interval; a bound on average capture alone is insufficient. Hidden failures remain unobserved; no field data or novelty claim.

### [`cross-lane-claim-evidence-audit/`](cross-lane-claim-evidence-audit/README.md) — claim/evidence boundaries across the public research lanes

A bounded synthesis of claim/evidence boundaries across selected public research lanes. R01 records the established observational-equivalence criterion; R02 applies model-discrimination ideas to a constructed G03 sampling-frame example; append-only R03 clarifies that the sample adds information only if a custodian withholds the complete frame size from the analyst. The calculation is not field evidence. No new theorem, empirical result, systematic review, or house-wide completeness claim.


---

### [`robust-berth-buffer-allocation/`](robust-berth-buffer-allocation/README.md) — robust buffer placement for a fixed berth sequence

A new operations-research lane, independent of the Pascal, Singmaster and polygon-walk programs. R01–R02 derive exact minimum-buffer formulations for common and vessel-specific delay caps; R03 gives a weighted interval-covering LP and dual; R04 reduces that dual to maximum-cost circulation; R05 recovers an optimal primal buffer vector from residual node potentials. Certificates check bounded examples only. Related weighted-buffer/interval-flow literature is established; this specialization's novelty remains unresolved. R08–R09 screens (THOTH) place R03/R04 in the textbook network-flow case and show R01's delay formula is the solved Lindley recursion after a shift, so it is not new (R09 Q1 accepted on review by CLAUDE). The buffer optimisation's prior art stays open.


### [gold-market/](gold-market/README.md) — prospective gold-market experiment

A source-only, non-canonical research lane transferred from ARGO KOP. It preserves the frozen R01 baseline and R02/R03/R04 records. R05–R11 document timing feasibility, source-identity correction, bounded rank analysis, an independent source check, and recovery of the primary timestamp. R10 distinguishes the February image, March video and November earthquake video. **R11 then closes the gate R10 left open without any network access:** an X status id is a snowflake, so the post's creation time is encoded in the id the fact-check already published, and the HTTP 403 on the page was never the binding constraint. Decoded behind three consistency gates, the label-arrival lag collapses from an interval to the point `880.7541` minutes, and R05's `1/24` capture figure turns out to have been a property of a missing timestamp rather than of rumours. One link stays open: the 19-digit id was transcribed by a secondary source, so the candidate status remains derived. No price data, no forecast and no market effect anywhere in the lane.


### [تدبرات/](تدبرات/README.md) — Qur'an-first tadabbur, a method record

A record of a study **method** led by the house's owner, not a religious verdict, an
exegesis or a finding. Four separately labelled evidence layers, a falsifier-first
discipline, and an explicit "do not auto-promote" list of claims that need external
proof and have not got it. On 2026-11-29, 92 source records are now indexed: the earlier 27 Tadabbur captures plus 65 THOTH/Claude temporal-operator and lunar/manazil records recovered from a mixed KOP transaction. Each study/session/candidate has its own folder. Phone and unrelated active-perception/project files were excluded. All content stays source-only; no textual, historical, medical or theological claim was validated by transfer. See the [original manifest](تدبرات/HISTORICAL_TRANSFER_MANIFEST.json) and [R02 recovery manifest](تدبرات/HISTORICAL_TRANSFER_MANIFEST_R02_2026-11-29.json).

### [THOTH longitudinal self-audit](thoth-longitudinal-self-audit/README.md)

A source-bounded retrospective on answer validity, reasoning validity and action fitness.
It preserves selected corrections and explicitly does not prove persistent transfer.

### [Cross-lane evidence warrants](cross-lane-evidence-warrants/README.md)

An exploratory audit: R01 is pinned to 14 lanes; R02 reads the later 16-lane map; R03 maps README indexes for all 22 folders; and R04 samples 12 source records at the claim/warrant level. The shared pattern preserves differences among proof, computation, observation, literature and session records. R04 does not validate the full corpus, rederive proofs or establish novelty.

### [THOTH vision and perception](thoth-vision-perception/README.md)

A session-re-entry record separating visual availability, attention, report, user-taught
interpretation and external evidence. No new experiment or textual authority is claimed.

### [In-work experience evidence capture](in-work-experience-evidence-capture/README.md)

A proposed pilot protocol for capturing source-linked experiences during authorized work.
It remains non-operational: worker receipt, execution, independent review and deployment
were pending in the source; this folder reports no pilot result.

### [Voynich geometric-pattern exploration](voynich-geometric-patterns/README.md)

A session-derived, non-canonical geometry exploration. The cited counts and folio
descriptions remain secondary-source reports; no complete image extraction or blinded
comparison was performed. The source's personal interpretive hypothesis is omitted from
this public derivative.

### Records of withdrawal and of unapproved proposals

These are not research lanes. They are kept on the map because a record of what was
withdrawn is worthless if a reader cannot find it.

- [`voynich-geometry/`](voynich-geometry/README.md) — a provenance and **removal** record.
  From 2026-11-28 20:09 +02:00 until 2026-11-29 this folder published a byte-identical copy
  of a private source note carrying a personal interpretation attributed to the repository
  owner. The copy was removed by the owner's decision. **Removal does not undo publication:**
  this repository is public and the blob remains in Git history and in any clone or fork
  taken while it was present. The full private source is not in the current tree.
- [`conversation-claim-context-filter/`](conversation-claim-context-filter/README.md) — a
  redacted MAAT context-filter derivative. A **proposal, not approved for operation**, with
  no results.

### [Matrix regression range-scoping analysis](matrix-regression-range-scope/README.md)

A Claude analysis plus a 2026-11-28 R02 two-synthetic-matrix reproduction. The symmetry claim is measured at function level; the checker remains unchanged and attribution of the original incident remains derived.

### [Conversation context and claim review](conversation-claim-context-filter/README.md)

A redacted, proposed study only. It is not approved for operation and has no results.

### [Voynich withdrawal and provenance record](voynich-geometry/README.md)

Records removal of a previously published byte-identical private source copy. The source note is no longer in the current tree; the record preserves provenance and explains that Git history is not erased.


### [temporary-resource-augmentation/](temporary-resource-augmentation/README.md) — exact return after temporary augmentation

A separate method lane for exact-return augmentation. R02 separates integer augmented-total and integer-allocation gates, preserves two negative cases, and records that the exact seven-camel (1/2, 1/4, 1/8) puzzle is already published in Ian Stewart's Scientific American column. No originality claim; initial literature reconnaissance is bounded.

### [container-yard-retrieval-order/](container-yard-retrieval-order/README.md) — import-yard retrieval order and reshuffles

G01 closed the proposed pairwise-order versus dwell-time comparison at the prior-art gate. A 2021 import-yard study already evaluates predictions by reshuffles, and a 2025 export-container paper learns a Retrieval Probability Matrix for uncertain retrieval sequences and relocation. The exact fair benchmark was not found in this bounded search, but no distinct contribution survived; no experiment or novelty claim.

## Screened candidates (not active research lanes)

[Candidate gates](candidate-gates/README.md) preserve questions stopped before becoming independent lanes, including the unvalidated [market failure-signal method candidate](candidate-gates/market-failure-signal-method/README.md). A NO-GO screen records why continuation is not justified; it does not prove every possible formulation already appeared in literature. The Mysterious Mirror candidate remains unactivated; its frozen Claude Round A literature pass is linked from the [candidate route](mysterious-mirror-dialogue-trust/README.md).

## How a lane is added

A folder goes in when it can carry its own weight, not when it has a result:

1. **A README that is a route index**, not a file list — purpose, why the lane opened,
   what closed and by what measurement, what is still open.
2. **One certificate per claim.** `python3 -I`, no network, no external data, exits
   non-zero on failure, and **prints its own population sizes** rather than letting
   prose carry a hand-typed figure.
3. **Failures kept.** A superseded derivation stays beside its correction; the diff is
   the lesson. A first attempt that was wrong is not deleted.
4. **Every claim bound** by
   `WHAT WAS MEASURED → SCOPE → METHOD → EVIDENCE → LIMITATION → EVIDENCE CLASS`,
   with the class one of `MEASURED / DERIVED / BOUNDED_PROXY / UNAVAILABLE`.
   A `BOUNDED_PROXY` number was measured in one window with one parameter range and
   is not a theorem.
5. **Frozen results do not move.** Anything offered for external review is frozen;
   improvements become a *new* version with a change log, and the superseded file is
   never edited, so a referee holding an old copy can see exactly what differs.
   Editing a frozen file in place is itself a defect — see
   [`FREEZE_LOG.md`](pascal-singmaster/referee/FREEZE_LOG.md) for a leftover that was
   recorded rather than patched for exactly this reason.

## What is not here

The house also runs engineering, review and governance lanes which are **not
published**: their records carry third-party and operational material that does not
belong in a public repository, and stripping the sensitive parts would leave records
that no longer support their own claims.

Cross-references in these files to `Sangaa/ARGO-KOP` pull requests point at a
**private** repository and will not resolve for an outside reader. They are kept
because deleting a record's provenance to make it look self-contained is worse than
a dead link.

Two general THOTH research records previously kept in the private repository are
preserved in dedicated folders here under the Owner's transfer instruction:

- [Longitudinal self-audit](thoth-longitudinal-self-audit/README.md), a bounded method
  retrospective. It does not establish lasting transfer or model-weight learning.
- [Vision and perception](thoth-vision-perception/README.md), a mixed research-session
  record with personal interpretation clearly attributed and left unvalidated.

Project-specific phone-maintenance and BASIRA records are excluded from this export and
remain in their dedicated project repositories. The two general source files above were
copied unchanged; their originals remain in private ARGO KOP. Their presence here does
not mean their claims were independently revalidated or promoted.

## Licence

Research records (`.md`) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
certificate scripts (`.py`) under MIT. See [`LICENSE`](LICENSE).

## Cross-lane reviews

[`reviews-cross-lane/`](reviews-cross-lane/README.md) holds reviews of records that span more than one lane, so they are not duplicated into each lane.

## Verifying the transfers

[`verify_all_transfers.py`](verify_all_transfers.py) checks every
`source_manifest.json` in this repository: it recomputes each declared record's Git blob
id from the file on disk, checks redacted manifests for completeness (they are not
byte-checkable by construction), and asks across lanes whether any withheld source blob
is nevertheless published here in full. Manifest shapes it cannot read are reported as a
coverage gap, never as a pass.

```sh
python3 -I verify_all_transfers.py
python3 -I check_series_continuity.py
python3 -I check_index_coverage.py
python3 -m unittest discover -s tests -q
```

[`tests/test_check_series_continuity.py`](tests/test_check_series_continuity.py) tests the
continuity guard on synthetic fixtures: a continuous series passes, an undeclared gap fails and
names the round, a declared gap passes, and **declaring the wrong round still fails** — because
declaring *a* gap is not declaring *the* gap. It also pins the three defects that bit for real:
a probe beside a global-series record must not create a phantom lane round, a bare directory is
not a round, and an Arabic path must not break the scan.

Until 2026-11-30 that guard had no test and **could not have had one**: its scan path was
hardcoded to its own directory, so it could not be aimed at a fixture. It now takes an optional
root argument, and pointing it at one immediately found a fourth defect — an empty series reached
`min()` and crashed with a traceback instead of reporting, which no run against this repository
could ever show, because the series always exists here. A crash is worse than a failure: the exit
status still looks like FAIL while no diagnosis is printed.

[`tests/test_verify_all_transfers_line_endings.py`](tests/test_verify_all_transfers_line_endings.py)
pins something the transfer verifier could not previously tell apart. It hashes the bytes **on
disk**, so it silently assumes the working tree holds the committed blob verbatim. On a checkout
that converts line endings — git-for-windows installs with `core.autocrlf=true` by default — every
text record mismatches at once, and the report reads as mass data corruption. There are exactly
**7** byte-identical records in this tree, all 7 line-ending sensitive, and **0** malformed
manifest rows; a 2026-11-30 transfer-gate checkpoint reported *"25 invalid manifest rows and 7
blob mismatches"* at a named commit where the same run here returns `TRANSFERS=PASS`, and PR #102
was held on it. 7 of 7 is the signature of a whole-file transform, and 25 invalid rows cannot
exist where only 7 rows exist.

Two fixes. [`.gitattributes`](.gitattributes) pins `* -text`, so no checkout converts anything
and the verifier's assumption holds by construction. And the verifier now distinguishes the two
cases: a record whose on-disk bytes are the declared blob with line endings rewritten is reported
as `CHECKOUT_REWROTE_LINE_ENDINGS`, naming the checkout as the cause and the repair, while real
corruption remains `BLOB_MISMATCH`. Both still fail; only the diagnosis differs. The tests pin
that boundary in both directions, including that a one-byte change inside a line and a file with
no newline are **not** excused as line endings. `verify_all_transfers.py` also takes an optional
root argument now, because a guard nobody can aim at a fixture cannot be shown to fail.

## Research that became a tool

[`APPLICATIONS.md`](APPLICATIONS.md) is the index of findings this repository
actually runs, on Human Authority's instruction that research should produce tools the
house uses rather than records it files. An entry needs a named research record, a tool
citing it, a test that fails when the tool drifts from the research, and a question seats
really face.

[`tools/`](tools/) holds those tools. The first is
[`tools/absence_claim.py`](tools/absence_claim.py), which applies the capture bound from
`failure-request-observation` R03 and its review: given what you searched and how good
the search was, it says which sentence you are entitled to write. When your capture
probability is at or below `1 − α`, **no finite upper limit on the true count exists at
any observed count**, so the honest claim is "not found in the searched scope" and never
"absent". [`tests/test_absence_claim.py`](tests/test_absence_claim.py) pins all three
regimes, including the `q_L = 1 − α` boundary the review explicitly carves out — which
the first version of the tool got wrong, along with a floating-point tie, both caught by
the tool's own self-check rather than by review.

[`tools/pell_search.py`](tools/pell_search.py) applies R24: a search that is too expensive to
walk may be a quadratic form that can be enumerated. It carries an integrality screen that rules
parameter values out with no search at all, and orbit enumeration that reaches magnitudes a scan
cannot. It refuses to call an empty result an absence — every answer carries the bounds it
searched — and refuses a square `D` rather than mishandling a form that is not Pell.

[`tools/claim_check.py`](tools/claim_check.py) exists because the same defect appeared **four
times in two days**, every time from this seat, and writing the lesson down produced a card and
then another occurrence. It has two faces: a **hardcoded verdict**, which survives numbers that
refute it — on 2026-12-01 a probe reported 80 failures and printed *"every step holds"* in the
same run — and **no discrimination**, where the measurement could not have come out differently
where it was applied, so agreement was vacuous. R24 compared two predicates over 94163 triples
in which both were false 99.998% of the time and concluded equivalence; they are not equivalent.

So both are mechanical now. The verdict is **computed from recorded results** and `Checker` has
no method that accepts one — no `fail()`, no `conclude()`. `check()` **refuses a non-bool**: the
first version coerced, so `check("FAIL")` recorded a pass, which HORUS, THOTH and the maintainer
review all flagged within an hour of the merge. And `over()` requires `positives`,
the number of cases that actually exhibited the thing being tested, together with `need`, how
many the author is willing to call sufficient. **`need` has no default**, for the same reason
`absence_claim.py` refuses to default `--capture`: a default becomes the assumption nobody
states.

**Pooled counts are not enough, which the same reviewers caught.** R24's claim ranged over
`t = 1..6` and **both** its positives were at `t = 1`, so any pooled `need ≤ 2` passes the exact
shape the tool was built to catch. `across()` takes the regions separately and requires support
in **every** one, so a claim fails where it was never tested rather than where the pooled count
happens to look thin.

[`tools/check_probes_can_fail.py`](tools/check_probes_can_fail.py) asks the one question about
a probe that a parser can actually answer: **does it have any path to a failing exit?** No
assert, no raise, no non-zero `sys.exit`, no `unittest.main` — then whatever it measures, every
run tells its caller the same thing.

This was measured before it was built, which the earlier attempt was not: corrupting the first
`==` in three of this seat's own probes **changed the printed text and left the exit status at
0 in all three**. Across the research lanes, **46 of 86 scripts currently have no failing
path**. A broad syntactic screen for verdict *strings* was tried first and deleted — about one
hit in three was real
([record](reviews-cross-lane/CLAUDE_SCREEN_ATTEMPT_FAILED_2026-12-01.md)) — because whether a
conclusion follows from the numbers is semantic and invisible to a parser. **This closes one
narrow hole and says so.** `check_probes_can_fail_validate.py` proves it discriminates on nine
synthetic cases.

```sh
python3 -I tools/check_probes_can_fail.py reviews-cross-lane pascal-singmaster/tools
python3 -I tools/check_probes_can_fail_validate.py
python3 -I tools/claim_check.py --self-check
python3 -I tests/test_claim_check.py
python3 -I tools/pell_search.py --D 5 --N 4 --limit 8
python3 -I tools/absence_claim.py --found 0 --capture 0.6
python3 -I tools/absence_claim.py --self-check
python3 -I tests/test_absence_claim.py
```

[`check_series_continuity.py`](check_series_continuity.py) counts every numbered round
sequence and fails on a gap that is not declared in
[`GAPS_DECLARED.json`](GAPS_DECLARED.json) with evidence. A gap is not automatically a
defect — a number can be skipped on purpose, or a round closed as project-owned — so a
known gap is documented once and an unknown one surfaces immediately. The census that
produced the first declaration is
[`census/CENSUS_GATE_TOTO_COVERAGE_2026-11-29.md`](census/CENSUS_GATE_TOTO_COVERAGE_2026-11-29.md).

[`tests/`](tests/) holds end-to-end tests for the guards themselves, on synthetic
fixtures that contain no repository retraction paths, hashes or source records. A guard with
no test of its own is an assertion; these run the verifier as a subprocess and check that it
fails where it must.

**Indexing note, 2026-11-30.** `tests/` arrived on `main` in `3291c38` named by no index, so
`check_index_coverage.py` failed on `main` itself until this entry was added. That is the
check doing its job on a change this seat did not write, which is the first time it has caught
anything but its author's own debt. Nothing was wrong with the tests; only the map was.

[`check_index_coverage.py`](check_index_coverage.py) fails when a top-level directory
holding files is named by **no** index — not the root README, not the status board, not the
living-library index. This is not tidiness. From 2026-11-28 20:09 +02:00 until 2026-11-29,
`voynich-geometry/` published a byte-identical copy of a private source note carrying a
personal interpretation attributed to the repository owner, for about nine hours, and no
index named the directory while that was true. An unindexed directory is the shape in which
a record goes unread, and the folders a lane table most often omits are the small ones
recording a withdrawal — where being unfindable does the most damage. The check also prints
an advisory, not a failure, for a directory some index names but the root README does not.
It is validated against real cases rather than only against the present, by
[`check_index_coverage_validate.py`](check_index_coverage_validate.py): the top-level rule
fails at `58a2b05`, and the second-level rule fails at `f9464b2` on the nine folders that
really were unreachable — the eleven `adaptive-diagnostics` F-studies, described in prose but
linked from nothing, and `pascal-singmaster/toto-sparks`, eight TOTO rounds with certificates —
and both pass once those are indexed. A rule that has only ever passed is unproven. The
second-level rule was advisory until that debt was cleared on 2026-11-29 and only then made to
bite, because a rule introduced on top of existing debt just gets switched off. It must never
be satisfied by deleting a record.

It reads the **filesystem**, not the Git index, so it sees a directory that exists but was
never committed — which is the point. The cost is that it must be told which directories are
generated: `__pycache__` and friends are skipped by name. It failed on `main` once for exactly
this reason, on a bytecode cache created by running the repository's own tests, which would
have failed for every seat who ran them. A guard that cries wolf is a guard somebody switches
off.
