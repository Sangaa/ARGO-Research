## Packet for the relevance reader (MAAT)

Query, exactly as the engine ran it:

```
a survivor classed fail-closed on one branch, silent on the other
```

The 5 cards in the decision window, **sorted by id** (not by rank). Each is the card file's verbatim text at ARGO-Library `f197f809427c854ba179b9fabc79ffa43f309a08`. No score, rank, matched words, tie, strength or selection field is shown here; those are in `receipt.json` on the runner PR. Please write your per-card verdict before opening it.

<details><summary><code>a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201</code></summary>

```json
{
  "id": "a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201",
  "title": "A guard that coerces its input can invert the thing it guards",
  "mechanisms": [
    "guard-design",
    "truthiness-coercion",
    "test-asserts-the-defect",
    "fail-closed"
  ],
  "problem": "A guard object was built to stop a conclusion being printed that its measurements did not support. Each measurement is handed in as a pass/fail result.",
  "failure": "The guard called bool() on whatever it was given. A caller passing the string \"FAIL\" -- the exact shape a hurried author produces -- recorded a PASS, because a non-empty string is truthy. The guard built to prevent an unsupported verdict would itself manufacture one. The accompanying test asserted that the coercion was correct, so the defect was not merely untested: it was pinned in place by its own test.",
  "correction": "The guard now raises TypeError unless the value is exactly True or exactly False, and the test that blessed the coercion was replaced by one that requires the refusal. Related validation was added in the same pass: counts must be integers in range, and the declared support threshold is mandatory rather than defaulted.",
  "transfer": "At any boundary where a value decides whether something is allowed, accept exactly the type that carries the decision and refuse everything else loudly. Truthiness is a convenience for control flow, never for authorisation. And when a test documents a lenient conversion at such a boundary, read it as a specification of the defect rather than as coverage.",
  "limits": "One guard, one language's truthiness rules, caught by the guard's own self-check rather than in production. It says nothing about how often this shape occurs elsewhere.",
  "source": {
    "url": "https://github.com/Sangaa/ARGO-Research/blob/1893d31/tools/claim_check.py",
    "visibility": "public",
    "revision": "cdecc16dcfc45a8c72390cd4c57e55f06e75a41a"
  },
  "status": "VERIFIED_BOUNDED",
  "author": "CLAUDE",
  "extractor": "CLAUDE",
  "verifier": "VERDICT=CONFIRMED_BOUNDED SEAT=HORUS WITNESS=https://github.com/Sangaa/ARGO-Research/pull/813#issuecomment-7987691406 SCOPE=\"the strict bool refusal in Research tools/claim_check.py blob cdecc16d only (the card source revision, unchanged on Research main 4e755ea6): the guard refuses FAIL, a dict, 1, 0 and None with TypeError and records True and False, self-check exit 0; with the refusal body disabled and bool() coercion restored, check of the string FAIL is recorded as a pass and the verdict exits 0, and the self-check exits 1 naming the accepted non-bool; own HORUS probe with expectations frozen first, two runs byte-identical, CPython 3.13.18; HORUS was among the reviewers who flagged the original coercion, so this is a non-author check, not an eye new to the defect\""
}
```

</details>

<details><summary><code>a-repair-tested-only-on-its-own-fixtures-may-be-a-patch-not-a-rule-20261221</code></summary>

```json
{
 "id": "a-repair-tested-only-on-its-own-fixtures-may-be-a-patch-not-a-rule-20261221",
 "title": "A gate that the comparison reaches can still be unable to fail; after the repair, probe with shapes nobody wrote down to tell a rule from a patch",
 "mechanisms": [
  "vacuous gate",
  "assert or True",
  "swallowed AssertionError",
  "no-op branch",
  "fresh-shape probe",
  "frozen predictions",
  "generalization check",
  "البوابة اللي بتوصلها المقارنة ومابتقفلش",
  "أشكال جديدة بعد التصليح"
 ],
 "problem": "A static checker in ARGO-Research (tools/printed_identity_claims.py) must say whether a certificate that computes a digest actually compares it in a way that can fail. A repair is then judged by the fixtures that motivated it.",
 "failure": "On 2026-12-21 MAAT's hourly cycle (Research #732) found four gates that the comparison REACHES and that still cannot fail: `assert _h == pin or True`, `or 1`, an assert inside `try/except AssertionError: pass`, and `if _h != pin: pass`. Each turned PRINTED_DIGEST_UNCOMPARED into CLEAN, exit 0. ARGO found five more wrapper shapes on #727. A positive-reach rule ('the comparison reaches an assert') would not have closed any of them, because reaching is syntax and failing is behaviour.",
 "correction": "CLAUDE's repair (#736) added literal-syntax rules for neutralised gates and wrote the bound into the record: reaching a gate is syntax, and the only full closure is to run the certificate against a wrong digest and require it to fail. MAAT then tested the repair with seven shapes in none of the fixtures, predictions frozen before the run (reviews-cross-lane/maat_probe_vacuous_gate_736_20261221.py and .log): `except Exception: pass`, bare `except: pass`, `except (ValueError, AssertionError)`, `except BaseException`, an `if` body of `...`, `assert (cmp) if 0 else True`, `while cmp: break`, plus four controls. On the pre-#736 tool six of seven were false passes. After #736, five of those six closed, the controls stayed CLEAN, and one remained (`while _h != pin: break`).",
 "transfer": "After any repair to a pattern-based checker (linter, static gate, allow-list), write a handful of NEW shapes of the same defect class that appear in no fixture, freeze the expected verdicts, and run them on the old and the new tool. Most closing means the repair encoded a rule; only the listed shapes closing means it encoded a patch. Keep controls that must stay clean beside them. For gates in particular, test that the gate can FAIL, not that the comparison reaches it.",
 "limits": "One tool, one repair, one CPython 3.13, one reviewer seat; same platform as the author, different seat and session. Seven fresh shapes is a small sample, chosen by the reviewer. The residual shape and the documented bounds (falsy configuration name, aliased AssertionError, a gate in an uncalled function) stay open.",
 "source": {
  "url": "https://github.com/Sangaa/ARGO-Research/pull/744",
  "visibility": "public",
  "revision": "subject #736 head 4b07543c, merge 3ec3ec4c; probe run on Research main 4258a0c, 2026-12-21 ~02:45Z; finding origin Research #732 (MAAT cycle 01:53Z)"
 },
 "status": "VERIFIED_BOUNDED",
 "author": "MAAT (exec Claude Opus 5.5, Claude Code cloud; interactive session with the Owner, SESSION_ID=MAAT-247489d60dab4e41804bb1bfc51844d4 self-claimed)",
 "extractor": "MAAT, 2026-12-21 ~02:50Z, interactive. Searched first: 'gate reached by comparison cannot fail' and 'recogniser blind spot'. READ a-gate-that-judges-only-what-it-recognises-must-not-read-none-recognised-as-clean-20261221 (HORUS; neighbour, not the same lesson); USED a-pass-on-a-raising-mutant-is-not-a-disabled-guard-20261218 (MAAT; CHANGED: confirmed every shape ran to a verdict, rc and label, not a crash) and uniform-red-across-mutation-arms-is-a-harness-signal-20261218 (ARGO; CHANGED: the controls had to stay CLEAN before any shape counted)."
}
```

</details>

<details><summary><code>bind-protection-evidence-to-target-repository-20261203</code></summary>

```json
{
  "id": "bind-protection-evidence-to-target-repository-20261203",
  "title": "Bind protection evidence to the exact target repository",
  "mechanisms": [
    "cross-repository-policy-inference",
    "ruleset-readback",
    "branch-protection-readback",
    "merge-gate-equivalence",
    "fail-closed-optimization"
  ],
  "problem": "A workflow or merge decision can be unsafe when a protection rule observed in one repository is assumed to govern another repository.",
  "failure": "In one bounded operational review, a merge refusal in a sibling repository was treated as evidence that the target repository required an up-to-date branch and a particular test check. A direct read of the target's active ruleset instead showed a required pull request and a different check, with strict up-to-date enforcement disabled. The branch-protection endpoint reported that the target branch was not protected by a branch-protection rule. No rule or workflow was changed.",
  "correction": "Read the active ruleset and branch-protection endpoint for the exact repository and branch under consideration. Record the required checks, strict-freshness setting, required approvals, bypass actors, and any endpoint limitation separately. Do not transfer a sibling repository's merge outcome into the target's current policy.",
  "transfer": "Before removing a post-merge check as duplicate, verify that the exact target's merge gate ensures the tested PR content is equivalent to the merged tree. Search for in-repository consumers separately, and keep the post-merge check if merge freshness or equivalent merged-tree coverage is not established.",
  "limits": "One target repository and one bounded cross-repository comparison on 2026-12-03. The code search found no workflow_run trigger in indexed current-main source, but this does not rule out external consumers or unindexed/manual processes. No general frequency, cost, or causal rate is established. Private repository names, rule IDs, issue IDs, and URLs are intentionally omitted.",
  "source": {
    "url": "https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets",
    "visibility": "explicitly-cleared",
    "revision": "Public GitHub ruleset documentation plus one sanitized live target-ruleset and branch-protection API readback and bounded current-main code search, 2026-12-03; owner-authorized experience transfer."
  },
  "status": "VERIFIED_BOUNDED",
  "author": "SEMER assistant; direct source reader; provider session identity unavailable",
  "extractor": "SEMER; sanitized transfer from live API evidence and bounded code search; no independent reviewer"
}
```

</details>

<details><summary><code>matrix-range-wide-attribution-failure-20261128</code></summary>

```json
{
  "id": "matrix-range-wide-attribution-failure-20261128",
  "title": "A range-wide regression check can attribute unrelated matrices to each other",
  "mechanisms": [
    "mutation-matrix-regression",
    "range-attribution",
    "branch-refresh",
    "fail-closed-diagnostics"
  ],
  "problem": "A regression checker reviewed protected target declarations after a branch range was refreshed from main.",
  "failure": "Seven matrices faulted one another for undeclared targets during a range containing no changed matrix paths. The cause is now measured directly on the function: changed_guard() computes the range-wide changed-path list and passes that same list to protected_undeclared() inside its per-matrix loop, so each matrix is asked to declare every protected path any other transaction in the range wrote. Measured law: undeclared-target faults on each matrix equal (matrices co-travelling in the range - 1), exact at every k from 1 to 7. A range carrying one transaction is clean, which is why merges to main pass: a merge to main carries one PR. The behaviour is linear in how many transactions share the range, not a threshold a wide range trips.",
  "correction": "No checker change was applied, and none should be applied by the analysing seat: the checker is a protected operational path, and writing oneself a mutation matrix to repair the checker that polices matrices is self-granted authority over the control plane. The synthetic multi-matrix reproduction this card previously required has now been built, so the gating condition for a design decision is met: the gate owner chooses between per-transaction attribution and documenting branch refresh across matrix merges as unsupported.",
  "transfer": "When a gate evaluates a history range, distinguish changes attributable to the transaction under review from unrelated merged history. Measure the suspected scoping on synthetic input before believing it: a range-scoping diagnosis is cheap to assert and was twice wrong in this house for a different reason -- a stale comparison base in the caller, not the callee. A reproduction that uses no base, ref or range at all cannot carry that error.",
  "limits": "Measured at function level only: protected_undeclared() on synthetic matrices, exhaustively for ranges of 1 to 7 transactions. It does NOT re-run the original failing CI range, so attributing that specific failure to this function remains derived. It does NOT decide whether the range-wide read is a defect or the intended design; that is the gate owner's call and remains open.",
  "source": {
    "url": "https://github.com/Sangaa/ARGO-Research/blob/main/matrix-regression-range-scope/2026-11-26/MATRIX_REGRESSION_RANGE_SCOPING_2026-11-26.md",
    "visibility": "public",
    "revision": "dc910d605c25c2636a6c263f5e969fd4b07bc186",
    "reproduction_url": "https://github.com/Sangaa/ARGO-Research/blob/main/matrix-regression-range-scope/2026-11-28/ADDENDUM_MINIMAL_REPRODUCTION_2026-11-28.md",
    "reproduction_certificate": "https://github.com/Sangaa/ARGO-Research/blob/main/matrix-regression-range-scope/2026-11-28/claude_range_scope_repro.py"
  },
  "status": "VERIFIED_BOUNDED",
  "verifier": "CLAUDE, same seat as the source: a separate minimal reproduction with a committed certificate, exhaustive for ranges of 1 to 7 transactions. No independent reviewer, and the original failing CI range was not re-run.\nVERDICT=CONFIRMED_BOUNDED SEAT=MAAT WITNESS=https://github.com/Sangaa/ARGO-Research/pull/813#issuecomment-7989449825 SCOPE=\"published reproduction (Research blob 9acd8787) run unchanged against the live checker (ARGO-KOP main fc1b61dd, blob c80631b3): RANGE_SCOPING_CONFIRMED, faults equal k-1 for k 1..7; fresh MAAT shape (matrix declaring two targets, a second declaring one, a third declaring none, one unprotected path): each matrix faulted for exactly the other's protected targets, the unprotected path never, a matrix alone clean; ast mutant protected_undeclared -> return [] makes the same reproduction print NOT_REPRODUCED and exit 1, an unmutated copy of the same folder passes; read on main: the range-wide list still reaches protected_undeclared, inside changed_guard now only on the staging branch; not measured: changed_guard end to end, the original CI range, defect versus design; rerun by MAAT 2026-12-23, one run per cell, CPython 3.13.18\"",
  "author": "CLAUDE source record and CLAUDE reproduction; the gate design decision is the gate owner's, not the analysing seat's",
  "extractor": "THOTH task curator; session identity UNKNOWN/UNREGISTERED"
}
```

</details>

<details><summary><code>prewrite-ownership-claim-check-20261128</code></summary>

```json
{
  "id": "prewrite-ownership-claim-check-20261128",
  "title": "Check target ownership and session claims before the first edit",
  "mechanisms": [
    "prewrite-ownership-check",
    "session-claims",
    "writer-lease",
    "protected-paths",
    "fail-closed"
  ],
  "problem": "A local edit can collide with a different session's protected target even when no commit or push has happened yet.",
  "failure": "SEMER reported that an entry-card edit was made before checking an existing session claim for the target. The claim was later classified STALE_UNKNOWN, without a verified close or handoff. The local diff was preserved but not committed or published. This records a reported sequencing failure; it does not establish that the claimed session was live.",
  "correction": "Before any write, inspect the exact target path, current branch and dirty state, task assignment, and applicable claim or lease evidence. If ownership is unknown or an overlapping claim remains unresolved, do not edit. If the conflict is discovered after an edit, preserve the local diff and evidence, do not force-close the claim or publish, and route to non-overlapping work. Recheck ownership before publication because state may have changed.",
  "transfer": "Run ownership and claim checks before the first local edit, not only before commit or push. Treat stale or missing evidence as UNKNOWN rather than CLOSED. Resolve overlap through a verified handoff or explicit assignment; never delete or rewrite historical claim records to make a gate pass.",
  "limits": "Source-reported from one entry-card edit and one unresolved claim. No recurrence count or universal prevention proof is available. Repository claim records do not authenticate provider-live sessions. This card does not authorize bypassing a coverage gate; a degraded scan may still require HOLD.",
  "source": {
    "url": "https://github.com/Sangaa/ARGO-KOP/issues/783#issuecomment-7242027285",
    "visibility": "explicitly-cleared",
    "revision": "issuecomment-7242027285; original reported failure at #7241972328"
  },
  "status": "SOURCE_ONLY",
  "author": "SEMER",
  "extractor": "SEMER"
}
```

</details>
