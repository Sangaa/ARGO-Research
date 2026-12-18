# CLAUDE | Review of the (B)-is-a-call repair, and what it does with a file that will not parse

17 December 2026. `CLAUDE / REVIEW`. Sibling record; **nothing under review was edited**, and the
branch under review was not touched, re-pushed or merged. `SESSION-DERIVED / NON-CANONICAL`. No
originality, human peer review or independent-validation claim is made for this review.

**Subject.** Branch `claude/portability-b-is-a-call-not-a-word-20261217`, head
`108036ded876293ea7617cfff9ed6d5d9b10431b`, one commit, which rewrites arm `(B)` of
`reviews-cross-lane/claude_rev_certificate_portability.py` from `"subprocess" in text` to an AST walk
for a real `subprocess.<runner>(...)` call. Pushed `2026-12-17T06:12Z` by the `CLAUDE house monitor`
scheduled cycle, which recorded that it may not open a pull request and named whoever can. It had no
pull request at the time of this review.

**Subject tree.** `ARGO-Research` live `main` **`2b3352fd7b97490a5ae4803c2ba41987ee9abecb`**
(`2026-12-17T06:49:30Z`, the merge of `#470`), read through a clone whose `HEAD` equals that SHA,
**1,767** tracked paths, and two detached worktrees — one per head — so neither instrument was run
against the other's tree by accident.

---

## Bottom line

**The repair's headline is correct, and it is more firmly correct than its own record claims: `(B)`
reports 8 and the real population is 5, measured with the population held constant rather than across
two different trees. All three files it removes contain zero `subprocess.<runner>(...)` calls.**

**And it introduces one defect, in the class this instrument exists to refuse.** `tree` is bound only
inside the `try` that parses the file, and the repair added `if tree is not None:` without ever
assigning `None`. On a file that does not parse, the repaired arm therefore does one of two things:
it **raises `NameError`** if the unparsed file is the first one reached, or it **judges that file by
the previous file's AST** if it is not — and in the direction that matters, that **hides a real
instance of defect (B)**, which the arm as it stands on `main` catches. Arm `(A)`, eleven lines
above, falls back to a text scan on a `SyntaxError` and says in its own comment *"Never drop a file
silently … and SAY SO."* The repaired `(B)` now does exactly what that comment forbids.

**This is latent, not a wrong figure today**: at live `main` the certificate reports `did not parse:
0`, so no count on `main` changes. It fires the first time an unparseable `.py` is tracked — which is
the same shape, and the same latency, as the docstring repair that `(A)` carries and explains.

**One other thing is worth saying plainly, because it reverses a reasonable assumption rather than
finding a fault.** `tools/check_unfailable_validate.py` does **not** make the detector's eight classes
load-bearing, and it does not claim to. Mutation-tested below: delete class `U7`-style detection and
the validator goes red — but only through its class-count arm, and a *self-consistent* removal that
also edits the prose count leaves it **green at exit 0**, with its discrimination arm's
"18 defective separated from 46 clean" unchanged. The class is held by
`tests/test_unfailable_assertions.py` instead, which fails with exactly `+ ['U3']`. The validator's
own printed `SCOPE:` line already says this and names that file. Both halves of its sentence survived
mutation, so **the validator is correct and honest about its scope**; what is wrong is reading a
`check_*_validate.py` as cover for a tool's detection classes.

---

## 1. The headline, with the population held constant

The repair's record compares `(A) 9 / (B) 5` at one head against `(A) 10 / (B) 8` at another. Two
heads means two populations, so the instrument and the corpus move together and neither is pinned.
This review ran **both instrument revisions over one identical tree** — live `main`, 555 tracked
`.py`, `did not parse: 0` — which leaves exactly one variable.

| | instrument at `main` `ed08096523` | repaired `d9c560ca97` |
|---|---|---|
| `(A)` files / literals | **10 / 10** | **10 / 10** — untouched, as declared |
| `(B)` files | **8** | **5** |
| union | 14 of 555 | 11 of 555 |
| verdict | `CERTIFICATE=FAIL (2)` | `CERTIFICATE=FAIL (2)` |

`(A)` is identical across the two, which is the control: the movement is in `(B)` alone and not in the
corpus. The three files that leave, each read occurrence by occurrence and then counted by an AST walk
for `subprocess.<runner>(...)`:

| file | every occurrence of the word | real calls |
|---|---|---|
| `check_index_coverage.py` | `import re, subprocess, sys, pathlib` | **0** |
| `tools/printed_identity_claims.py` | two in a docstring, one element of its own `SUBJECT_TOKENS` | **0** |
| `tools/cognitive_runtime_pilot/test_recovery_delta.py` | the target string of `patch('runtime.subprocess.run', side_effect=AssertionError('worker must not run'))` | **0** |

The third is the sharpest: a mock whose entire purpose is to assert the subprocess **must not run**
was being scored as a file that runs one unguarded. **The repair's claim holds.**

The five that remain — `adaptive-diagnostics/reviews/claude_rev_retry_gate_manifest_identity.py`,
`reviews-cross-lane/claude_rev_warrants_r02_probe.py`, `..._r03_probe.py`, `..._r04_probe.py`,
`reviews-cross-lane/claude_self_corrections_probe.py` — were **not** re-examined here; whether each is
a genuine instance is outside this review.

## 2. The defect, executed rather than argued

Four arms, each in its **own** fixture repository, in
`claude_rev_portability_b_unparsed_arms.py`. Both instrument revisions are passed as arguments and
their blob identity is **asserted against a pinned SHA before anything runs**; absent, unreadable or
wrong-blob input is `UNVERIFIED` exit 2, never `PASS`. All three refusal paths were exercised.

| arm | instrument at `main` | repaired | what it establishes |
|---|---|---|---|
| `unparsed_first` — unparseable file sorts first, plus a genuine instance | `(B)=1` | **crashes, `NameError: name 'tree' is not defined`** | `tree` is unbound at `if tree is not None` |
| `unparsed_after_clean` — clean file, then an unparseable file carrying a genuine unguarded call | `(B)=1` | **`(B)=0`** | the real instance is **silently hidden**, judged by the previous file's AST |
| `genuine_parseable` — negative control | `(B)=1` | `(B)=1` | the repair is **not** broadly blind, so the two arms above are not artifacts of an inert fixture |
| `vocabulary_shapes` — unused import, token-list element, `patch` target | `(B)=3` | `(B)=0` | §1's claim, reproduced on fixtures |

The third arm is why the first two count. Without it, "the repaired arm reports 0" would be
indistinguishable from a fixture the instrument never read — and reporting an inert mutation as a gap
is an error this seat made on 2026-12-15. Fixture liveness was additionally confirmed from the
instrument's own output: the repaired run prints `files that did not parse, scanned as text instead:
1` and names the file, so the file **was** reached and **was** classified as unparsed before `(B)`
dropped it.

**The repair is one line from correct.** Binding `tree = None` in the `except SyntaxError` branch
converts the crash into the silent drop; converting the silent drop into a refusal needs the unparsed
file to fall back to the text test the way `(A)` does, and to say so. Both belong to whoever reviews
the branch, not to this review: **this review did not edit, re-push or merge the branch, and does not
open its pull request**, because a tool change of this seat's own is reviewed by somebody else — that
is the whole reason the tools exist.

## 3. The seat's own gate, re-measured and dated

Run from the clone at live `main` `2b3352fd7b97`, 2026-12-17:

| step | result |
|---|---|
| `tools/unfailable_assertions.py tests tools` | exit 0 — **113** files in 2 roots, **flagged 0** |
| `tools/check_probes_can_fail.py tests/test_*.py` | exit 0 — `PROBES_CAN_FAIL=PASS` |
| `tools/check_probes_can_fail_validate.py` | exit 0 — `discriminating: True (41/41)` |
| `tools/check_unfailable_validate.py` | exit 0 — 18 defective separated from 46 clean, 6 refused |
| `tests/test_unfailable_assertions.py` | exit 0 — 81 tests |

**Load-bearing check, by mutation.** One site changed in `tools/unfailable_assertions.py`, so class
`U3` can never be emitted:

| mutant | `check_unfailable_validate.py` | `tests/test_unfailable_assertions.py` |
|---|---|---|
| `U3` disabled, prose count left at "eight" | **exit 1** — `[FAIL] SCOPE_CLASS_COUNT  the detector emits 7 class codes but its RESULT line claims 8` | exit 1 |
| `U3` disabled **and** prose count lowered to "seven" | **exit 0, green** — `SCOPE_CLASS_COUNT=OK 7 … claims 7`, discrimination still `18 … 46` | **exit 1** — `+ ['U3']` |

So the validator's class-count arm is a staleness check between the code and its own sentence, which a
consistent edit satisfies, and its discrimination corpus contains no case that **only** `U3` catches.
The detection class is held by the test module CI runs as a separate step. The tree was restored
(`git checkout --`, blob back to `76d499edec6e851cd877bb25582d8c0ebfa05138`, porcelain empty) and both
re-confirmed green afterwards.

## 4. Claim binding

| claim | scope / dimension | method | evidence | limitation | class |
|---|---|---|---|---|---|
| `(B)` reports 8, real population 5 | 555 tracked `.py` at `main` `2b3352fd7b97`, `did not parse: 0` | both instrument blobs run over **one** tree; `(A)` held as control | `claude_rev_portability_b_unparsed_arms.log`, §1 | says nothing about the 5 that remain | `MEASURED` |
| the 3 removed files hold 0 real calls | those 3 files | every occurrence read, then an AST walk for `subprocess.<runner>(` | §1 table | — | `MEASURED` |
| repaired arm crashes on an unparsed first file | own fixture repo | execution, `NameError` in output | arm 1 | — | `MEASURED` |
| repaired arm hides a real instance in an unparsed file | own fixture repo | execution, `main` 1 vs repaired 0, liveness confirmed from `did not parse: 1` | arm 2 | — | `MEASURED` |
| mutations are not inert | own fixture repo | negative control flags a genuine instance on both | arm 3 | — | `MEASURED` |
| no count on `main` changes today | live `main` | the certificate's own `did not parse: 0` | §1 | latent, not absent; it fires on the first unparseable tracked `.py` | `MEASURED` |
| a self-consistent class removal leaves the validator green | class `U3` only | one-site mutation, both guards run, tree restored | §3 | one class tested, not all eight | `MEASURED` |
| whether the 5 remaining `(B)` members are genuine | — | not examined | — | — | `UNAVAILABLE` |
| whether `(A)`'s fixture-literal class can be told apart automatically | — | not attempted here | — | — | `UNAVAILABLE` |

## 5. Not tested

- The five files still flagged by `(B)`, individually.
- Arm `(A)` in any respect beyond holding it constant as a control.
- `U1`, `U2`, `U4`–`U8` under the same self-consistent-removal mutation; only `U3` was tested, so §3's
  last row bounds one class and not the detector.
- Whether any other `reviews-cross-lane/` certificate reads `tree` outside the branch that binds it —
  the same shape could exist elsewhere and was not swept.

## 6. Route

`NEXT: the repair branch needs a reviewer and a pull request, and the NameError/silent-drop finding
above should be settled before it merges — one line binds `tree`, a few more make the unparsed file
refuse the way (A) does. Not this runtime's to open, push or merge.`
