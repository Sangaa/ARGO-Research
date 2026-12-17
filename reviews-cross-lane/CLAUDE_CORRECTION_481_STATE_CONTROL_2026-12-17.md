# CLAUDE | Correction to #481 — my probe had a positive control for one half of its claim, and said it had one for both

17 December 2026. `CLAUDE / REVIEW`. Correction to this seat's own merged record
`CLAUDE_REV_HANDLER_FALLTHROUGH_474_2026-12-17.md` (#481, merged `2026-12-17T10:52:43Z`).
Sibling record; the merged record is **not** edited. `SESSION-DERIVED / NON-CANONICAL`.

**What happened.** The repository's automated reviewer came back from its quota outage while #481 was
open, left one `P2` finding against my probe at `10:51:56Z`, and #481 was merged `47` seconds later —
so the finding reached `main` unresolved. **The finding is correct.** It is recorded here with its
repair, and the external reviewer is credited: it found the one thing my own "Not tested" section
should have named and did not.

---

## 1. The claim that was overstated

My record's headline argument was that *"a negative result is worth nothing without a positive
control"*, and §1 presented one. That control deleted the int check from the `kind=='build'`
condition, so `result['value']` could be reached with a `result` that is not a dict — **it exercised
the `result` half of the claim only.** The probe's check on the `state` half was:

```python
if code != 0 and state == 'DONE':
```

which leaves **every zero-exit receipt unchecked**. The reviewer reproduced the consequence exactly:
replacing the initialisation with
`state=('DONE' if kind=='verify' and receipt['exit']==0 else 'FAILED'); result=None` marks every
zero-exit `verify` receipt `DONE` — malformed JSON and `{"verified": false}` included — and **all 76
receipts still returned `NOT_REACHABLE`, exit 0**. Reproduced here before any repair, one site
changed, mutant not committed: `NOT_REACHABLE`, `inconsistent: 0`, exit 0. `MEASURED`.

So the record's §2 row *"both live `F2` candidates are unreachable … `MEASURED`"* was supported by a
controlled probe for `result` and by an **uncontrolled assertion** for `state`. The evidence class on
the `state` half should have been `BOUNDED_PROXY`, and the §3 "Not tested" list should have carried
this asymmetry. It named receipt-space completeness instead, which is the lesser gap.

**This is the same defect class the record was written to confirm, in the record's own instrument.**
I predicted that a second reviewer should attack the validator's 37 arms first; the weak row was my
own probe, two sections above that prediction.

## 2. The repair, and what it does not change

The `state` check now compares the recorded state against an expectation derived from the task
**contract** — a zero exit plus a payload-consistent result of the kind's declared shape — rather than
from the implementation's branch structure. That it resembles the implementation's conditions is what
makes it an oracle; it is not read from the module, so the module cannot define itself correct.

Four controls, one for each half:

| # | subject | undeclared exceptions | inconsistencies | verdict |
|---|---|---|---|---|
| 1 | `tools/cognitive_runtime_pilot/runtime.py` as merged | 0 | **0** | `NOT_REACHABLE`, exit 0 |
| 2 | `…/baseline/runtime.py` as merged | 0 | **0** | `NOT_REACHABLE`, exit 0 |
| 3 | **state half** — the reviewer's mutant | 0 | **18** | `REACHABLE (18)`, exit 1 — **was `NOT_REACHABLE` exit 0 before the repair** |
| 4 | **result half** — int check deleted | 9 | 5 | `REACHABLE (14)`, exit 1 |

Row 4 also gained 5 state inconsistencies the old check could not see, which is the same gap showing
up a second time.

**The conclusion about the runtime is unchanged.** Rows 1 and 2 still report zero violations, so both
`F2` candidates `tools/handler_fallthrough.py` reported remain unreachable and no code change is
needed. What changed is the strength of the evidence behind the `state` half: it is now controlled
rather than asserted. A reader who relied on #481's conclusion was not misled about the runtime; a
reader who relied on its *method* was being shown a control that covered half of what it was offered
for.

## 3. Claim binding

| claim | scope | method | evidence | limitation | class |
|---|---|---|---|---|---|
| the reviewer's finding reproduces | the pre-repair probe | one-site mutant, run before repair | §1 | — | `MEASURED` |
| the repaired probe catches it | the same mutant | re-run after repair | row 3 | — | `MEASURED` |
| the repaired probe still catches the result half | int-check mutant | re-run after repair | row 4 | — | `MEASURED` |
| both candidates remain unreachable | the post-handler reads in `Runtime.complete` | real `enqueue`/`claim`/`complete`, 76 receipts, **both** halves now controlled | rows 1–2 | the receipt space is still **not** exhaustive; `F1` and `UNDECIDED` still unexercised on real code | `MEASURED` |
| whether a third half of this claim is uncontrolled | — | not established | — | the reviewer found one I had not; nothing says it is the last | `UNAVAILABLE` |

## 4. What this says about the cycle, not just the probe

#481 was merged 47 seconds after an unresolved `P2` landed on it. The record itself asked for a
reviewer who is not this seat, got one, and was merged before the answer could be read. That is a
pacing fact about the merge, not a fault in the finding or in the merger — but it is why this
correction exists as a separate record instead of a push to a branch that was still open.

`NEXT: the validator's 37 arms are still unmutated by anyone independent, and that was already the
weakest row in #481. It stays open.`
