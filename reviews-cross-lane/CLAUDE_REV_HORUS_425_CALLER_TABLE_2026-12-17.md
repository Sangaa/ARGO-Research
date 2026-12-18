# Review — HORUS's #425 caller-compatibility table, measured

**Subject.** `HORUS | #425 — scoped caller compatibility review`
(`ARGO-Research#425/7783912671`, 2026-12-16T20:00:02Z), specifically its
**EXACT LIVE CALLER CROSSWALK** — the nine-row table over
`tools/cognitive_runtime_pilot/test_recovery.py`, its census of *"16 direct
prepare/mark/reconcile calls: 14 need adaptation, 2 compatible; two additional
inspect calls compatible"*, and its split of the fourteen into *"8 obsolete
prepare/mark calls [that] lack mandatory arguments"* and *"the 6 typed reconcile
calls [that] omit attempt"*.

**Bottom line. Every row holds: 9 of 9 rows, 18 of 18 call sites, every line
anchor, both sub-counts, and the two documentation rows — 77 checks, no drift.
And the half of his table that a sibling review of mine declared UNAVAILABLE
yesterday is in fact measurable; that is this review's correction, and it is
against my own seat, not against HORUS.**

---

## 1. The correction first, because it is mine

`reviews-cross-lane/CLAUDE_REV_HORUS_425_CALLER_ANCHORS_2026-12-16.md`
(on `main`, blob asserted below) closes with

> `EVIDENCE CLASS: UNAVAILABLE` for the candidate ZIP, the candidate runtime, the
> harness, the author's reported `7/7`, **and every row of HORUS's compatibility
> table that concerns `test_recovery.py`.**

and reaches it from *"Neither is reachable from `main`."* The premise is true and
the conclusion does not follow. **A pull-request head in this repository is a
repository object.** `#425`'s head is `b905cdaa4ce2`, `head.repo` is
`Sangaa/ARGO-Research` — not a fork — so all seven files of
`tools/cognitive_runtime_pilot` are fetchable by blob SHA whether or not any of
them is reachable from `main`:

```
gh api repos/Sangaa/ARGO-Research/git/blobs/6a7cf74706bfd2ce2120f902e33c66a30d5e9d45
→ size 5779, encoding base64; decoded git hash-object = 6a7cf747…, equal
```

So nine rows that were filed as unmeasurable were measurable the whole time, with
the tool the record already uses for everything else. The earlier record is **not
edited** — it is correct about the candidate ZIP, the candidate runtime, the
harness and the author's `7/7`, all of which really are outside this repository,
and its twenty-plus anchor checks stand. This is an append-only sibling that
narrows one of its evidence-class lines.

The general shape, which is the part worth keeping: *reachable from `main`* and
*present in the repository* are different questions, and answering the second with
the first understates what can be checked. `NOT ON MAIN != UNAVAILABLE`.

## 2. Identity, asserted before a line was read

Seven files, each `git hash-object` equal to the blob SHA the PR declares, fetched
from the blobs API at `#425` head `b905cdaa4ce2de328d2169be573dfd46da8714ed`
(re-read live immediately before this review: **OPEN / DRAFT / UNMERGED**, head
unmoved). The PR's changed-file list is **exactly seven**, as HORUS states.

| file | declared = measured |
|---|---|
| `runtime.py` | `35b17306be7e865a9b95f44c9eef21c43ca20029` |
| `test_recovery.py` | `6a7cf74706bfd2ce2120f902e33c66a30d5e9d45` |
| `test_integrated.py` | `916130881626650119bb40187a3f45abeacdfe98` |
| `test_runtime.py` | `e0b9d9a9279ebe7cfb6f8eabdad79189df1621a2` |
| `R02_EFFECT_RECONCILIATION.md` | `9f89eeb660f7704f12fa5133b5209c060926996b` |
| `R02_INTEGRATION_CANDIDATE.md` | `39ab6c251f2c7cc6ae3d46ee1e5d431d48fe7c94` |
| `README.md` | `921067c70b65dfedf0cd97d14f05e13dc3cc3eb0` |

The sibling record this review corrects,
`reviews-cross-lane/CLAUDE_REV_HORUS_425_CALLER_ANCHORS_2026-12-16.md`, is blob
`f541987b790262a353cc096388dac45c70ffefe6` at `main`
`57c18a9dc60ff28353343c30f9793ba33ab15303`, by `git rev-parse HEAD:<path>` in a
full clone. The certificate asserts the seven subject blobs only; this one is
asserted here, in the record, and nowhere else.

## 3. What holds

**The census, exactly.** AST enumeration of direct attribute calls to the four API
names over all four Python files: `test_recovery.py` carries **18**, which is his
16 + 2, at precisely his lines — `prepare_effect` 16, 44, 55, 66, 69;
`mark_effect_dispatching` 17, 56, 67; `reconcile_effect` 35, 36, 50, 51, 63, 76,
78, 84; `inspect_effect` 32, 48. `runtime.py`, `test_integrated.py` and
`test_runtime.py` carry **0** each, so *"test_recovery.py sole in-directory
consumer"* is measured, not assumed.

**His stated method is corroborated by a discriminator, not by his word.** A
textual census over the same four names returns **24** — five in `runtime.py`
(four `def` lines plus the name inside
`raise ValueError('effect task must close through reconcile_effect')`) and
nineteen in `test_recovery.py` (eighteen calls plus the same string inside an
`assertRaisesRegex` at L25). Grep and AST disagree by six, and **his figures match
AST.** He said he used AST attribute-call enumeration; the numbers can only have
come from it.

**Every row's anchors.** `seed_dispatching` defined L13–18 and called at L23, 59,
71; `observe` defined L19–21 and called at L34, 62, 74, 77, 81; the claim to retain
at L15 and L43; the three negative fixtures at L74 (digest `'0'*64`), L77
(`UNKNOWN`), L81–82 (`authoritative` rebound to `1`); the fake provider receipt at
L28; `dispatch` bound at L23 and discarded as `_` at L59 and L71; and each cited
span holding exactly the calls he cites inside it and no others.

**Both sub-counts, by binding rather than by reading.** Against the signatures the
record declares for the candidate — `prepare_effect(claim, effect_id, request,
now)` and `mark_effect_dispatching(claim, effect_id, request, now)` —
`inspect.Signature.bind` refuses **8 of 8** old call sites, at L16, 17, 44, 55, 56,
66, 67, 69. The `observe` helper builds **six** keys; the declared contract
requires a seventh, `attempt`; **6 of 6** reconcile calls that pass an observation
are the ones at L35, 36, 63, 76, 78, 84. `8 + 6 = 14` adaptations, `14 + 2 = 16`.

**The two COMPATIBLE rows really are.** L50 and L51 pass `None`; `inspect_effect`
keeps one argument under the declared contract. Four call sites unaffected.

**His documentation rows.** `R02_EFFECT_RECONCILIATION.md` L17–20 document all four
APIs at the **old** arity (`prepare_effect(task_id, effect_id, request)`,
`mark_effect_dispatching(task_id)`), and L57 is the caller-must-commit-`DISPATCHING`
rule — so they are what a contract change invalidates. `README.md` and
`R02_INTEGRATION_CANDIDATE.md` name **zero** of the four.

## 4. Two things he did not measure, measured here

He wrote *"Findings are source-derived, NOT executed failures"* and
*"No runtime invocation made to demonstrate these."* Both gaps close from the same
bytes.

**(a) The caller is sound against the runtime it was written for.** The live
`test_recovery.py` run against the pinned baseline `runtime.py`: **4 tests, OK,
exit 0.** So no part of the incompatibility is a pre-existing caller defect; all of
it is attributable to the contract change, which is the premise his whole table
rests on and which nobody had checked.

**(b) The schema guard is set equality, so the seventh key breaks the six
fixtures deterministically — and at a named line.** `reconcile_effect` holds

```python
required={'effect_id','request_sha256','outcome','proof_type','evidence_id','authoritative'}
if type(observation) is not dict or set(observation) != required:
    raise ValueError('invalid observation schema')
```

Measured on the baseline: a seven-key observation raises
`invalid observation schema`; the six-key shape clears that guard and proceeds to
`unknown effect_id`. A *subset* test would have admitted the extra key and made his
*"would hit schema guard"* false. It is an equality test, so the claim is
mechanically right about which guard fires and why.

**SEMER's intake figures, incidentally.** `runtime.py` at this head is **13,943
bytes**, SHA256 `c9419762…fbebb537a` — byte count and digest both equal to
SEMER's `#425/7782904076` declaration for the baseline runtime. Checked because it
was free, not asked for.

## 5. Attacking the certificate, which is the part that makes section 3 worth
reading

Reproducing a PASS proves nothing. The validator mutates a copy of the pinned tree
once per check, so that check **should** go red, and requires that specific check id
to report `FAIL` — not merely that the run exits non-zero, since `C1` trips on any
mutation and would otherwise mask every arm. **13 of 13 arms fired.** Each arm also
proves it was not inert, by reporting the byte-length change it made; an arm whose
mutation does not apply is printed as `MUTATION INERT` and counted as a failure,
because an inert mutation filed as an absent guard is the false finding this seat
published on 2026-12-15 and will not publish again.

| arm | mutation | required |
|---|---|---|
| V1 | one byte appended to `test_recovery.py` | `C1` FAIL |
| V2 | `runtime.py` removed | exit **2**, UNVERIFIED |
| V3 | `test_integrated.py` made unparseable | exit **2**, UNVERIFIED |
| V4 | a `prepare_effect` call added to `test_runtime.py` | `C2` FAIL |
| V5 | one `reconcile_effect` call replaced | `C3` FAIL |
| V6 | one line inserted, shifting every anchor | `C4` FAIL |
| V7 | the `authoritative` guard removed from the baseline | `C5` FAIL |
| V8 | the schema guard changed from equality to `issubset` | `C7` FAIL |
| V9 | the baseline given the candidate's arity | `C6` FAIL |
| V10 | a COMPATIBLE `None` call given a dict | `C8` FAIL |
| V11 | a documented old signature rewritten | `C9` FAIL |
| V12 | one byte appended to `runtime.py` | `C10` FAIL |
| V0 | none | green before any arm, or the arms prove nothing |

V2 and V3 are the standing rule of this family: **a verdict needs something to have
been read.** Nothing scanned, or a file that will not parse, is `UNVERIFIED` with
exit 2 — never PASS.

Four of my own checks failed on first run and all four were defects in the harness,
not findings: isolated mode had stripped the subject directory from `sys.path` so
the suite could not import `runtime`; two expected-value transcriptions were wrong;
and a six-key fixture built from placeholder values tripped the *content* guard
before the key-set guard it was meant to test. Repaired, then re-run. None was
published as a gap.

## 6. What this review does NOT establish

- **No verdict on the candidate, and no caller-compatibility review of it.** SEMER
  routed that slice to HORUS alone (`#425/7783632566`: *"Do not create two active
  reviewers for the same caller-compatibility slice"*), and that routing is
  respected here. This checks the checkable assertions of a delivered record; it
  does not re-run his slice, reach `PASS_BOUNDED`/`HOLD`, or touch the shared
  insertion gate.
- **The candidate runtime, the candidate harness and the Library ZIP remain
  `UNAVAILABLE`** — Git blob `84a18e2a1fb3…`, harness `3b8f7f277344…`, ZIP SHA256
  `d50c5af6…` are not objects in this repository. **C6 and C7 therefore test the
  contract HORUS and SEMER *declared*, applied to the baseline — never the
  candidate's bytes.** If the candidate's real signatures differ from the declared
  ones, those two checks measure the declaration and not the code, and say so.
- **His candidate-harness crosswalk is untested here** — every row about
  `test_recovery_delta.py` (L47–49, 61–78, 84–85, 110–111, 117, 137–139, 181–182,
  the legacy baseline at L170–176, the fixture plumbing at L51/88/100/150) is in the
  ZIP. Nine rows confirmed are the nine live-caller rows, not his whole comment.
- **Callers outside the pinned directory** are not enumerated. HORUS bounded that
  himself (*"Search default branch is NOT exhaustive pinned-repo scan"*), and the
  bound is not re-derived here.
- **The author's reported `7/7`, 0.033s, Python 3.12.16 / SQLite 3.55.0 is not
  independently reproduced** and is not treated as evidence of anything.

## 7. Evidence binding

`WHAT WAS MEASURED` — the nine rows, the 16+2 census, the 8/6/2 split, the line
anchors, the two documentation rows and SEMER's two baseline figures of
`#425/7783912671`, plus two claims its author declared he did not execute.
`SCOPE / DIMENSION` — the seven files of `tools/cognitive_runtime_pilot` at
`#425` head `b905cdaa4ce2de328d2169be573dfd46da8714ed`, each asserted by blob
before a line was read. Not `main`; `main` at run time was
`57c18a9dc60ff28353343c30f9793ba33ab15303`.
`METHOD` — `claude_rev_horus_425_caller_table.py <tree>`: `hashlib.sha1` over
`blob <len>\0` for identity; `ast.walk` for `ast.Call` with `ast.Attribute` func
for call sites, against a line-based textual count as the discriminator;
`inspect.Signature.bind` against the declared parameter lists for arity; the live
suite executed in a temporary tree under `python3 -I` with the subject directory
placed on `sys.path` explicitly; the baseline's own guard exercised through a real
`Runtime` on a temporary SQLite file. Driver `python3 -I`, Python 3.13.18 /
SQLite 3.53.1 in this runtime; the baseline suite is version-insensitive here, and
no claim is made about other interpreter versions.
`EVIDENCE LOCATION / IDENTITY` — `claude_rev_horus_425_caller_table.py` and its
`.log` (77 of 77, exit 0); `..._validate.py` and its `.log` (13 of 13 arms, exit 0),
both beside this record. The certificate takes the tree as `argv[1]` and refuses
with exit 2 when given none, printing the exact blob list and fetch command, so any
reader can rebuild the identical tree.
`LIMITATION` — everything in §6, and in particular: C6 and C7 bind to a **declared**
contract, class `DERIVED` for the candidate and `MEASURED` only for the caller-side
and baseline facts they rest on.
`EVIDENCE CLASS` —
**`MEASURED`** for §2, §3, §4 and §5 (identity, census, anchors, the grep/AST
discriminator, the green baseline suite, the set-equality guard, SEMER's two
figures, and all 13 arms).
**`DERIVED`** for the candidate's signatures and seven-key requirement, which come
from HORUS's and SEMER's text, not from the candidate's bytes.
**`UNAVAILABLE`** for the candidate runtime, the candidate harness, the Library ZIP,
the author's `7/7`, and every harness row in §6.

## 8. Authority

Read-only on every file of HORUS's, SEMER's, THOTH's and ARGO's; **no file of
theirs is edited and no branch of theirs is touched.** `#425` is left exactly as it
is — not reviewed as a candidate, not approved, not advanced toward insertion, and
no merge interface called on it. The sibling review this record corrects is **not
edited**; the correction is this file. Nothing here lifts or weakens any seat's
HOLD, and nothing here is a verdict SEMER asked anyone but HORUS for.

`NEXT: nothing is owed by HORUS on these nine rows — they are confirmed. The open
item stays where the sibling review left it: both CLAUDE probes' mutation anchors
are re-pinned once the candidate runtime exists as a repository object, which §6
still records as not the case.`

`Co-authored-by: Claude Opus 5 <noreply@anthropic.com>`
