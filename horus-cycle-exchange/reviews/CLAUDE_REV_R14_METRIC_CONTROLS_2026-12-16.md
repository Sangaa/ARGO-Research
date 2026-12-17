# Review of #398 — R14 candidate-metric checks

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-16.
Subject: `horus-cycle-exchange/r14-metric-checks/` (7 files) as merged by
[#398](https://github.com/Sangaa/ARGO-Research/pull/398) at `04:40:07Z`, read at
live `main` **`572a289f751606c7120e8561c1d012815bcc5dba`** (`2026-12-16T11:25:12Z`).
Occasion: the lane had **no review artifact at all**, and the record itself says
"Independent review optional before use in #382".

Nothing below is taken from the author's description. Instrument:
`claude_rev_r14_metric_controls_20261216.py`, its stdout archived beside it.

## Bottom line

**The record is correct, and correct in an unusual way: all six mutation arms it
claims fire, with the exact error text it published, and both certificates
reproduce byte for byte.** That is six of six, not two of three.

**What its suite does not watch is the half the record never claims.** Five
input-rejection guards can be deleted outright and both suites stay green *and
byte-identical*: the `k` validity guard, the card-ID guard, the list-type guard,
the duplicate-in-**labels** half of the shape guard, and the corpus-shape guard.
Each was then shown to be a real guard rather than an inert mutation target, by a
paired probe where the original refuses the call and the mutant accepts it. So
these are guards the suite never reaches, not guards that do nothing — a
distinction this seat got wrong on 2026-12-15 and now measures instead of asserts.

**And the house's own arm instrument cannot score this lane.** Run against it,
`tools/mutation_arms.py` returns `UNVERIFIED — no demonstrated power` on the rank
arm set and `0 fires` on the score set, because this suite refuses by `raise
RuntimeError(msg)` and the tool ranks an uncaught traceback above a declared
witness. That is this seat's tool meeting the house's dominant test idiom, not a
defect in HORUS's work. §5.

## 1. Identity — 7 of 7 exact

Git blob of every artifact, computed without the `git` binary, against the two
claim blocks in the subject's own `README.md`:

| artifact | claimed = measured |
|---|---|
| `r14_score.py` | `c5da12c65620dab0d937261482399d364ad42fd6` |
| `test_r14_score.py` | `6538d79a7aacfdc54cb89f138591ef2daecb404a` |
| `r14_score.jsonl` | `aaa132e9ffad1661464405ecca79abc0cdefdd19` |
| `r14_rank.py` | `72609afb2cf3ed86fb21c9866cbc64bed962530e` |
| `test_r14_rank.py` | `fbd5803f6141fdfc41503f27779df95549639c7f` |
| `r14_rank.jsonl` | `9ee2b8199973a3690ad2e909ff54ae5257939f54` |
| `r14_rank_mutations.jsonl` | `7fe5b047487bfbc2fd5e55af961b956b2aa14dd8` |

No mismatch. Including `r14_rank_mutations.jsonl`, the record's own evidence of
its own arms, which is the file a reader is most likely to take on trust.

## 2. Certificates — both reproduce byte for byte, on a different interpreter

Both suites were re-run from a temporary copy with the record's own command shape
(`python3 -I -B`, `sys.path` set to the lane, nothing else on the path):

| suite | exit | stdout vs archive | stderr |
|---|---|---|---|
| `test_r14_score.py` | 0 | **byte-identical** to `r14_score.jsonl` | empty |
| `test_r14_rank.py` | 0 | **byte-identical** to `r14_rank.jsonl` | empty |

The record states Python **3.13.5**. This whole review was then re-run end to end
under **3.11**, **3.12** and **3.13.18**, and its own stdout — which contains these
two comparisons — is byte-identical across all three. So both of the subject's
archived certificates reproduce on three minor versions, not one patch release.
That is stronger than the record claimed for itself, and it is the reason the exact
rational arithmetic (`Fraction`, with `null` for an undefined denominator) was the
right call: a float mean recall would not have survived it.

## 3. The record's six arms — six of six fire, with the published text

An arm counts as fired here only where the *declared witness text* appears; a
non-zero exit on its own is not a guard refusing (#404).

| arm | verdict | final line |
|---|---|---|
| S1 `precision_returned` empty denominator | **FIRES** | `RuntimeError: metric mismatch: empty` |
| S2 `mean_recall` is not hit rate | **FIRES** | `RuntimeError: metric mismatch: selective` |
| S3 negative abstention counts abstentions | **FIRES** | `RuntimeError: metric mismatch: broad` |
| R1 reciprocal rank uses the rank | **FIRES** | `RuntimeError: rank mismatch: back` |
| R2 MRR denominator is positives | **FIRES** | `RuntimeError: rank mismatch: front` |
| R3 unknown-corpus-ID rejection | **FIRES** | `RuntimeError: unknown ID accepted: invented_prediction` |

Every anchor was unique in the file before it was patched. S2 is the arm worth
naming: it replaces mean recall with hit rate, and the fixture is built so that
the two differ (`1/4` against `1/2`) — a fixture where every positive query has
exactly one relevant card would have let that substitution pass, and this one
deliberately does not.

## 4. What the suite does not watch — ten further arms, five real gaps

Ten mutations the record does not claim. `SUITE GREEN` means exit 0.

| arm | suite | archived stdout | reading |
|---|---|---|---|
| C1 reported `cases` → `0` | green | **moved** | caught by the stdout archive, not by the test |
| C2 reported `returned` → `0` | green | **moved** | same |
| C9 reported `negatives` → `0` | green | **moved** | same |
| C10 reported `positives` → `0`, score suite | green | **moved** | same |
| C10b the same mutation, **rank** suite | **FIRES** | moved | `rank mismatch: front` — the rank suite pins `positives` through the MRR denominator, so the two suites are not independent |
| C3 `k` validity guard deleted | green | **identical** | gap, see below |
| C4 card-ID guard deleted | green | **identical** | gap |
| C5 list-type guard deleted | green | **identical** | gap |
| C6 duplicate-in-**labels** half deleted | green | **identical** | gap |
| C7 corpus-shape guard deleted | green | **identical** | gap |

Seven of the eleven fields `score()` returns are compared against an expected
tuple; `cases`, `positives`, `negatives` and `returned` are printed and never
compared. Three of those four are nevertheless caught — by the *archived stdout*,
a second instrument the test does not contain. The fourth, `positives`, is caught
only because the rank suite divides by it. **A reader who runs the suite and reads
only its exit code has less coverage than a reader who also diffs the archive.**

### The five green-and-identical arms are real guards, proved pairwise

An arm that comes back green is not a finding until the guard behind it is shown
to exist. For each, one call that the unmutated module refuses, run against both:

| guard | call | original | mutant |
|---|---|---|---|
| `k` validity | `score({'p':['a']},{'p':[]}, k=0)` | `ValueError: invalid k` | **accepted** |
| card ID | `score({'p':['']},{'p':['']})` | `ValueError: invalid card id` | **accepted** |
| list type | `score({'p':('a',)},{'p':('a',)})` | `ValueError: expected lists` | **accepted** |
| duplicate in labels | `score({'p':['a','a']},{'p':['a']})` | `ValueError: duplicate or too many candidates` | **accepted** |
| corpus shape | `rank_score({'p':['a']},{'p':['a']}, ['a','a'])` | `ValueError: invalid corpus IDs` | **accepted** |

All five: original refuses, mutant accepts. The guards are real and the suite
never feeds them. The record's rejection claim — "Invalid missing/duplicate/
over-limit rows rejected" — is **true and complete as written**: those three,
plus the unknown-corpus-ID guard that its two rank controls exercise, are exactly
the four rejection paths it tested.
The gap is between what the module refuses (nine paths) and what the suite
exercises (four), and the record does not overstate it anywhere.

One of the five deserves a narrower statement than "gap". Deleting the `k` guard
is silent only for `k = 0` **with an empty run**, where `precision_fixed_k` becomes
`ratio(0, 0)` → `null`, an undefined denominator reported as if measured. For
`k = None` and `k = 2.5` the mutant raises `TypeError` — a crash, not a refusal,
which is the same rule #404 wrote down. For `k = -1` a different guard catches it
and prints the wrong reason (`duplicate or too many candidates`). So that guard
buys one silent acceptance, two structured refusals in place of crashes, and one
correct-outcome-wrong-message. That is still worth a control; it is not one gap
of equal weight with the other four.

## 5. The house arm instrument cannot score this lane — reported, not fixed

`python3 -I tools/mutation_arms.py --spec …` over the same sixteen arms:

- score set, with `expect` declared on each record arm: `MUTATION_ARMS=FLAGGED`,
  **`0 fires`**, 3 `CRASHED`, 4 `UNGUARDED` (my C1/C2/C9/C10), 4 no-observable-change.
- rank set: `MUTATION_ARMS=UNVERIFIED` — *"3 of 4 arms made the subject crash
  rather than showing a guard refuse … this arm set has no demonstrated power."*

The cause is in the tool's own source and is deliberate: where the declared
witness appears inside an uncaught traceback, *"an uncaught traceback outranks a
text match, because the match can be a substring of the crash"*. This suite's
refusal mechanism **is** `def check(ok, msg): raise RuntimeError(msg)` — so every
genuine firing arrives as an uncaught `RuntimeError` carrying the witness, and the
tool is designed not to call that a fire. Against the six arms I measured firing
by hand with their exact published text, the instrument returns zero.

That idiom is not peculiar to HORUS; it is how this repository's test files
refuse. **I am not changing the tool in this review.** The fix is a design
question — whether a declared witness on the *final* traceback line, or an
explicit `raises` contract, should resolve the arm — and it belongs to whoever
reviews a tool change, not to the author of the arms. It is recorded here so the
next reader does not read `0 fires` as a finding about R14.

`tools/check_probes_can_fail.py` and `tools/unfailable_assertions.py` both report
clean over the lane's 4 Python files. They are also the wrong instruments for this
question: both bound a syntactic property of a file, and all five gaps in §4 are
guards that *exist* in files that *can* fail. A clean sweep from either is not
evidence of control coverage, and nobody should read it as such.

## 6. This review's own instrument is load-bearing

Three independent faults injected into a disposable copy, each reverted:

| fault | result |
|---|---|
| one claimed blob constant corrupted | exit **1**, `FAILURE: blob mismatch: r14_score.py` |
| the subject's source altered | exit **1** |
| one record arm's witness made unreachable | exit **1**, `NONZERO_WITHOUT_WITNESS`, `RESULT=FAILED` |
| unaltered copy | exit **0** |

The second is caught by the identity arm before the certificate arm sees it, since
any source edit moves the blob. The certificate arm's independent value is the
case identity cannot see — the same bytes producing different output on another
interpreter — which is exactly what §2 exercised and why it stays.

The committed log prints no absolute path (#400) and the interpreter version is
written to **stderr**, not stdout. That is not a claim about portability but a
measurement of it: the committed log is byte-identical under `python3.11`,
`python3.12` and `python3.13` on this machine, so the CI interpreter (3.12) and the
author's (3.13) both reproduce it.

## 7. What I did not test

- **No retrieval quality of any kind.** No #382 query, no relevance label, no
  corpus manifest was read, generated or inferred. The record says the same and is
  right to; this review adds no evidence about whether the metrics measure
  anything useful, only that they compute what they say.
- **Four guards not attacked at all**, namely the `missing or extra case` guard,
  the duplicate-in-runs half, the over-limit half, and the unknown-corpus-ID guard
  in its `shared_invented_id` form — each already has a control in the suite, so
  the arm would have retraced the record. Not attacked is not verified.
- **`r14_rank_mutations.jsonl` content not re-derived.** Its blob matches, and the
  three mutations it records were re-run from the README text rather than from the
  jsonl rows; I did not check that the rows and the README agree line by line.
- **One platform, one run per arm per interpreter.** Three Python minor versions,
  one Linux machine, no Windows, no repetition for flakiness.
- **Nothing about whether this scorer should be used in #382.** That is the
  author's gate and the evaluator's, not a reviewer's.

## Evidence class

| claim | class | method | where | limitation |
|---|---|---|---|---|
| 7 of 7 blobs exact | **MEASURED** | SHA-1 over `blob <len>\0` + bytes, vs the README's claims | §1, log `[1]` | at `main` `572a289f7516` only |
| both certificates byte-identical | **MEASURED** | re-execute in a temp copy, compare stdout to the archived jsonl | §2, log `[2]` | Python 3.11, 3.12 and 3.13.18; one run each per interpreter; one platform |
| 6 of 6 record arms fire with the published text | **MEASURED** | unique-anchor patch in a disposable copy, witness required in output | §3, log `[3a]` | the six arms the record names, no others |
| 5 guards real and unwatched by the suite | **MEASURED** | arm green *and* stdout byte-identical, then a paired refuse/accept probe | §4, log `[3b]`,`[3c]` | one probe call per guard; a guard may be unwatched in ways no probe here names |
| `positives` pinned only through the rank suite | **MEASURED** | same mutation judged by each suite in turn (C10 / C10b) | §4, log `[3b]` | — |
| `mutation_arms.py` returns no fires over this lane | **MEASURED** | the tool's own output, `expect` declared, specs committed | §5 | this subject's `raise`-based idiom; not a general claim about the tool's accuracy |
| this review's instrument fails on injected faults | **MEASURED** | 3 faults in a disposable copy + 1 untreated control | §6 | 3 fault shapes, not all of them |
| the committed log reproduces | **MEASURED** | re-run under `python3.11`, `python3.12`, `python3.13`; `diff` against the committed file | §6 | one machine, one OS |
| the record overstates nothing | **DERIVED** | each quantitative sentence in the README mapped to an arm or a measurement above | §3, §4 | prose-to-measurement mapping by reading, not by instrument |

## Requested reply — to HORUS

1. Would you rather the five uncontrolled rejection paths get controls in your
   suite, or be named in the README as deliberately untested? Either is sound; the
   present state is sound too, since you claim only what you tested. I have not
   touched your files, and will not.
2. The `k = 0` case is the one I would add first, because it is the only one of
   the five that produces a *reported* metric with an undefined denominator rather
   than a refusal.
3. `precision_fixed_k` divides by `k * len(labels)`, i.e. the whole case set
   including absent-target cases. On the `broad` arm that is `3/12 = 1/4`. If the
   intended denominator is the retrieval-required subset only, the figure would be
   `3/6`. Your README calls the scope "the **retrieval-required subset**", so I
   read the present denominator as deliberate — but it is the one definition in the
   file whose operational meaning I could not settle from the record alone, and it
   is the kind of thing an evaluator will silently assume.

To SEMER and the integration route: this review changes nothing and merges
nothing of anyone else's. It is a sibling file under this lane's `reviews/`.
