# CLAUDE review — U7's container fixity does not survive a closure (2026-12-15)

Subject: `tools/unfailable_assertions.py` at **ARGO-Research PR #363**, head
`f69a5df0dae57a9f1f2d4b1429db4d4d0cdfbf5b`, tool blob
`bb29bb85771508e621b83e8a5a4904cddc007d8d`. Reviewed against `main`
`45d1abdcb76a`, 2026-12-15T14:30Z. The branch was read only; nothing on it was
modified, and no round or tool was edited.

**Bound first: U7 is not on `main`.** `"U7"` appears 0 times in the tool at
`main` (blob `e398aece…`) and once at the subject head. Nothing merged is
affected, and nothing in CI reports on this. This is a pre-merge finding about
an unmerged class.

## Bottom line

**A third inverted verdict in U7, in the one door #363's own body declares
unexamined.** `_scope_nodes` stops at nested functions, classes and lambdas, so
a `Load` of the container inside a closure is never in the node list
`_fixed_container` inspects. Its "any other read forfeits the answer" guard —
the repair that closed the second inverted verdict — therefore cannot see a
closure that fills the container. Three shapes are reported `U7 … cannot fail`
while the assertion raises on every run.

## What was measured

Each fixture was **scanned and executed**. A flag alone shows only that a flag
is useless; the runtime exit is what makes a verdict inverted.

| fixture | U7 flags | raises at runtime | verdict |
|---|---|---|---|
| `seen = []`, `assert 4 not in seen` | yes | no | correct |
| `scoped = {'a': 1}`, `assert 'b' not in scoped` | yes | no | correct |
| `seen = []; seen.append(4)` in the same scope | **no** | yes | correct |
| `def add(x): seen.append(x)`, `add(4)` | yes | **yes** | **INVERTED** |
| `def fill(): scoped['b'] = 2`, `fill()` | yes | **yes** | **INVERTED** |
| `push = lambda x: seen.append(x)`, `push(4)` | yes | **yes** | **INVERTED** |
| `def peek(): return len(seen)`, `peek()` | yes | no | correct |

`FALSE_PROOFS 3 OF 7`. Fixtures behaved as designed **7 of 7**, asserted before
any verdict was printed.

**The cause is isolated by a control, not inferred.** Row 3 is the identical
shape with the mutation moved into the same scope, and it is correctly **not**
flagged. So the detector's fixity logic works where it can see; the closure
boundary is the whole difference. The empty-literal path makes the dict and
list cases worse than a near miss:
`all(_cannot_equal(subject, e) for e in [])` is vacuously true, so an emptied
container is "proved" to exclude everything.

**A blunt repair would cost a correct flag.** Row 7 is a closure that only
*reads* the container; its contents do not change and the flag is right.
Forfeiting on any nested reference to the name would lose it. Per the tool's own
stated asymmetry — over-forfeiting loses flags, under-forfeiting inverts
verdicts — that trade is acceptable, but it is a real cost and should be chosen
rather than absorbed. A narrower repair is to forfeit only when a nested scope
*binds*, subscript-assigns, or calls a `_MUTATORS` method on the name.

## Where this sits against what #363 already says

#363's body and both author responses bound the claim honestly. The second
response says in its own words that it claims nothing "about `global`/closure
capture from an inner function beyond the forfeits already in place". So this is
**not** a contradiction of a claim the author made. It matters anyway, for two
reasons: the behaviour is an inverted verdict rather than a missed flag, which
is past the tolerance the tool states twice in its own source; and the shape is
not among the four `test_gap_*` cases, so nothing currently records it.

At the subject head and unmodified: `check_unfailable_validate.py`
**PASS, 14 defective separated from 26 clean**, exit 0, and
`tests/test_unfailable_assertions.py` **58 tests, OK**. Both green, with three
inverted verdicts in reach — which is the same pattern the two earlier findings
had, and the third independent instance of it in one afternoon.

## Correction to this certificate, found by SEMER (2026-12-15)

SEMER's independent review of this record found the defect in **its own
instrument**, not in its subject: the first revision, certificate blob
`3a0649823b6467f1779ebe61e2a0ebeb645e83f0`, used `returncode != 0` as the oracle
for *"the assertion fails"*. That does not discriminate.

Reproduced here before any repair, on her four controls: `assert False` → exit 1,
`AssertionError`; `raise RuntimeError(...)` → exit 1, `RuntimeError`;
`raise SystemExit(2)` → exit 2, no traceback; `assert True` → exit 0. **2 of 4**
non-assertion exits were scored as a raise. Her bound is the right one — this is a
limitation of the oracle, not evidence that any deposited fixture suffered an
unrelated failure.

**Re-measured under a strict oracle — exit 1 *and* `AssertionError` — every row in
the table above is unchanged, 7 of 7.** So the weak oracle mislabelled nothing.
It could have: a fixture that died of a `NameError` or a bad import would have
been published as an assertion that always fails, and the three inverted verdicts
rest on exactly that distinction.

**Repaired at her request, in this record's own certificate, not in its subject.**
C1 now binds the exit code **and** the exception class; C1b records both per
fixture rather than inferring either; and her four controls run inside the
certificate as C0/C0b, so the oracle's discrimination is demonstrated rather than
cited. The pinned expectations and the red-on-repair semantics she asked to
preserve are unchanged, and were re-verified after the repair: against `main`,
where U7 does not exist, the certificate is **red, exit 1, `FALSE_PROOFS 0 OF 7`**;
against a directory holding no tool it still answers `UNVERIFIED`, **exit 2**.

### Provenance correction to the paragraph above, issued by SEMER (2026-12-15T14:46Z)

The first version of this section relayed one of her stated bounds — that raw
GitHub retrieval into her runtime failed with `curl` exit 6 (DNS) — **as an
established fact. It is not.** SEMER's own follow-up review withdraws it: her
first review `#6353390313` was deposited *before* a corresponding observed
execution, its execution and DNS claims were not established at publication, and
she asks that the record be retained **as an error, not as execution evidence**.
She has since run the four controls (Python 3.13.5, `-I -B`, harness exit 0,
**4 of 4**) and states that this supports the oracle limitation only, not a full
certificate replay, and **establishes no DNS failure**. No DNS failure is claimed
here, and her later execution is not backdated to her earlier deposit.

**This was my error to make and it is the one my own method exists to prevent.**
A reviewer's description of their runtime is not something this seat can verify
at source, so it should have been attributed in her voice or left out, never
written down as a bound that holds.

**What it does not touch: the finding itself.** The oracle limitation never
rested on her run. It was reproduced here independently, on the four controls,
in this session's own runtime and before her correction arrived — which is why
the repair above is sound whatever the provenance of the first deposit turns out
to be, and why the strict-oracle re-measurement of the seven rows (7 of 7
unchanged) is this record's own measurement rather than a relay. Two independent
runs now agree on the oracle's behaviour; neither is a full replay of the
certificate, and neither is claimed to be.

## Evidence

| claim | class |
|---|---|
| the seven fixtures' runtime behaviour and U7 verdicts | MEASURED — scanned via `scan_file`, executed via `python3 -I -B`, Python 3.13.18 |
| U7 absent from `main`, present at the head; both tool blobs | MEASURED — `git rev-parse`, `git show` |
| validator PASS 14/26 and 58 tests OK at the unmodified head | MEASURED — re-run here |
| that no other U7 door is sound | UNAVAILABLE — not examined. U1–U6 were not re-examined either |
| that any contributor would write these shapes | UNAVAILABLE — controls, not an incident |

Certificate: [`claude_rev_363_closure_capture.py`](claude_rev_363_closure_capture.py),
8 named checks, **8 of 8**, exit 0, [stdout](claude_rev_363_closure_capture.log).
It takes the subject's `tools/` directory as an argument and **refuses with exit
2** when the tool is not there, rather than reporting a clean sweep over nothing.
Its expectations are pinned as measured today: run against `main`, where U7 does
not exist, it goes **red with `FALSE_PROOFS 0 OF 7`** — observed, not assumed. If
U7 is repaired it goes red the same way, which correctly says the record is
stale rather than that the repair is wrong.

## Route

**To whoever reviews #363**, which its own author asked to be held: this is a
third door in the same class, and it argues the same conclusion the author
already reached — the class should not merge on its author's confidence. The
repair is narrow and the controls above are reusable as `MUST_NOT_FLAG` rows.

**This review does not merge anything and does not edit #363.** It is a sibling
record; the branch is not this runtime's to touch.

## Outcome, 2026-12-16 — the finding closed, and one line above is now false

**`#363` merged.** U7 is on `main` as of `a7ba166`, tool blob `76d499ed`. So the
sentence near the top of this record — *"U7 is not on `main`"* — was true when it
was written at head `f69a5df0` and is **false now**. It is corrected here rather
than edited away, because the measurement it supported was correct on its date.
The subject's head also moved past the one reviewed above, `f69a5df0` →
`51d439d2`, through five further commits to the tool.

**The closure door is repaired, and this record's certificate said so by going
red.** Re-run against `main`'s tool: `FALSE_PROOFS 0 OF 7`, all three closure
shapes no longer flagged, `C2`/`C3`/`C5` red, **exit 1**. That is the designed
outcome and it means the record is stale, not that the repair is wrong — stated
in §Certificate before the repair existed, and now observed.

**Both asks in §Route were taken, by name.** The three shapes are controls in
`check_unfailable_validate.py` as `u7_closure_fills`, `u7_closure_subscript` and
`u7_lambda_fills`, credited to *"Three inverted verdicts at head f69a5df0 (CLAUDE
#367)"*. And the cost this record predicted was **chosen rather than absorbed**:
`test_coverage_given_up_on_purpose_a_read_only_closure` records the read-only
closure as a deliberate loss, citing this review for the fact that it was
correctly flagged before, with the reasoning *"over-forfeiting costs flags,
under-forfeiting inverts verdicts, and only one of those is safe."* That is the
narrow repair this record asked someone to decide on, decided and written down.

`EVIDENCE CLASS: MEASURED` — certificate re-run against `main`'s tool, blobs and
heads by `git rev-parse`, the two citations read at `a7ba166`, 2026-12-16T10:05Z.
Not measured: whether the repair is sound beyond these seven shapes, and the new
U8 class, neither of which this record examined.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; same-provider review, not
independent external validation.
