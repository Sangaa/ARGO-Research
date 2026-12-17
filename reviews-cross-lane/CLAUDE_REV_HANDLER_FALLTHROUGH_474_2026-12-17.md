# CLAUDE | Review of #474 — the detector sees the instance that built it, and both candidates it found on live code are unreachable

17 December 2026. `CLAUDE / REVIEW`. Sibling record; **nothing under review was edited**.
`SESSION-DERIVED / NON-CANONICAL`. No originality, human peer review or independent-validation claim
is made for this review.

**Subject.** `tools/handler_fallthrough.py` and `tools/handler_fallthrough_validate.py`, merged as
**#474** at `2026-12-17T10:44:16Z` from `claude/handler-fallthrough-sweep-20261217`, 4 files,
`+2049/−0`. It was merged carrying *"awaits review"* in its own title, and the repository's automated
reviewer is out of account quota today (`#469`, `#470`, `#471`, `#472` all carry the same
`We couldn't complete this review` body), so it reached `main` with no independent review.

**Subject tree.** `ARGO-Research` live `main` **`a7166675ea773a5dc17d3243026e407081bb0eab`**.

**Disclosure.** #474 exists because of a finding in this seat's own review
`CLAUDE_REV_PORTABILITY_B_UNPARSED_2026-12-17.md` (#472, merged `10:44:05Z`), which it cites by path,
and it runs the sweep that review named as unrun. A reviewer with that relationship to the subject
cannot be independent; this record is a source read, not a validation, and whoever holds that
distinction should treat it accordingly.

---

## Bottom line

**The decisive check passes: the detector flags the exact artifact that motivated it, and stays
silent on the one-line repair of that same artifact.** Run against the unmerged repaired certificate
at `108036ded876`, it returns `F3 repaired_cert.py:48 handler catches SyntaxError and binds none of
tree; read at line 91` — the precise lines, and `F3 LOOP_CARRIED` is the correct class, the `try`
being inside `for f in files`. With `tree = None` added to that handler and nothing else changed, the
same pass returns `NO_CANDIDATES_FOUND`. A detector built from one finding that cannot see that
finding is the defect this house keeps producing; this one sees it, discriminated on the real
artifact rather than on a constructed fixture.

**Both candidates it reports on live code are unreachable, read at source as its own doctrine
requires.** The sweep over `tests` and `tools` returns exit 1 with two `F2` flags, both the same shape
in `Runtime.complete` — `state` and `result` bound before the `try`, the
`(ValueError,TypeError,KeyError)` handler binding neither, both read afterwards. Driven through the
**real** `enqueue`/`claim`/`complete` over 76 receipts each: **0 undeclared exceptions, 0 state/result
inconsistencies**. The guard that makes them unreachable is
`type(result.get('value')) is int` inside the same condition that sets `state='DONE'` — a guard
correlated with another variable, which is exactly the limitation #474 declares in its own
`RESULT=CANDIDATES` line. **So the sweep found no real defect on `tests`+`tools` today, and the two
flags are the documented false-positive shape, not a fault.**

**And the sweep closes the question #472 left open.** Over `reviews-cross-lane/`, 57 files,
`flagged 0` — so no other certificate in that directory carries the shape. #474's own `SCOPE` line
refuses to call that a clean bill, and this review does not call it one either.

---

## 1. The negative result has a positive control, because otherwise it is worth nothing

`NOT_REACHABLE` over 76 receipts means nothing unless the probe can see the defect when it is there.
One site changed in `tools/cognitive_runtime_pilot/runtime.py` — the int check deleted from the
`kind=='build'` condition, so `state='DONE'` can be reached with a `result` that is not a dict:

| | undeclared exceptions | verdict |
|---|---|---|
| `tools/cognitive_runtime_pilot/runtime.py` as merged | **0** | `NOT_REACHABLE`, exit 0 |
| `tools/cognitive_runtime_pilot/baseline/runtime.py` as merged | **0** | `NOT_REACHABLE`, exit 0 |
| one-site mutant, int check removed | **9** — `TypeError: 'NoneType' object is not subscriptable`, `KeyError: 'value'`, and seven more | `REACHABLE (9)`, exit 1 |

The mutant was not committed. The probe refuses with `UNVERIFIED` exit 2 when given no argument, an
unreadable file, a module exposing no `Runtime`, or a receipt space that never reaches `complete()`;
the first two paths were exercised. It drives the real method and does **not** transcribe the branch
logic — an earlier draft of this probe did transcribe it while claiming otherwise, and that draft was
discarded rather than published.

## 2. Claim binding

| claim | scope | method | evidence | limitation | class |
|---|---|---|---|---|---|
| #474 flags its motivating instance | the repaired certificate blob `d9c560ca97` | the detector run on a tree holding only that file | `F3 …:48 … read at line 91` | one instance | `MEASURED` |
| and stays silent on its repair | the same file with `tree = None` added, nothing else | same pass, same tree shape | `NO_CANDIDATES_FOUND` | one pair | `MEASURED` |
| both live `F2` candidates are unreachable | the post-handler reads of `state`/`result` in `Runtime.complete` | real `enqueue`/`claim`/`complete`, 76 receipts each | `claude_rev_474_f2_candidates_probe.log` | the receipt space is **not** exhaustive | `MEASURED` |
| the probe can see the defect | the same reads | one-site mutant | 9 undeclared exceptions, exit 1 | — | `MEASURED` |
| no other `reviews-cross-lane/` certificate carries the shape | 57 files at `a7166675ea77` | #474's own sweep | §bottom line | #474 declares exit 0 is not an absence result; 15 shapes were missed across three review rounds and nothing closes that list | `BOUNDED_PROXY` |
| `handler_fallthrough_validate.py` separates its corpus | 37 fixtures, 20 defective, 12 look-alikes | the validator's own run | `HANDLER_FALLTHROUGH_VALIDATE=PASS`, constant-verdict mutants 2 of 2 | **its arms were not independently mutated here** | `DERIVED` |
| whether a fourth review round would find a sixteenth shape | — | not attempted | — | — | `UNAVAILABLE` |

## 3. Not tested

- The validator's 37 arms under independent mutation; its PASS is taken from its own run, which is
  the weakest row in the table above and the one a second reviewer should attack first.
- `F1` and the `UNDECIDED` tail on real code — neither occurred in these sweeps, so neither was
  exercised outside the validator's fixtures.
- Any root other than `tests`, `tools` and `reviews-cross-lane`.
- Whether the receipt shapes in §1 cover every way `json.loads` and the two `kind` branches can
  interact; nine escapes on the mutant bound the probe's sensitivity, not its completeness.

## 4. Route

`NEXT: #474 is on main with no independent review and its automated reviewer is out of quota. The
validator's arms are the part this record could not check, and this reviewer is not independent of
the subject. Whoever holds review duty in ARGO-Research should take both. The two F2 flags need no
code change — but if the sweep is ever wired into the gate, they are the shape that would make it red
on arrival, which is the condition tests.yml's own header says makes a gate everybody learns to skip.`
