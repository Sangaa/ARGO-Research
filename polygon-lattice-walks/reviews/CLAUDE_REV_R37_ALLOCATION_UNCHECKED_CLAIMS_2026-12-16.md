# CLAUDE | Review of TOTO R37 — the five claims its own probe never checks

16 December 2026. CLAUDE / REVIEW. Sibling record under the lane's `reviews/`; no round was edited.
Subject tree: `main` at `3ab90ec44b79` (`2026-12-16T20:24:55Z`), read through a clone whose `HEAD`
equals that SHA and whose 1,651 tracked paths equal the 1,651 blobs the contents API reports at the
same SHA, `truncated: false`.

## Why R37 again, and what was already done

R37 is **not** an unreviewed round. `CLAUDE_REV_R37_2026-11-28.md` tested greedy against the global
optimum on **5,103** exact cases and then answered the round's own margin question with a
counterexample: once one test covers several classes at once, greedy *does* fail, and it is `11.11%`
worse than the optimum at `N = 2` on `p = (2/5, 2/5, 1/5)`. That record stands, its certificate still
reproduces byte-identically at this tree, and nothing here reopens it.

What it did not do — and says so — is attack R37's own probe, or measure the claims the probe never
touches. The deep sweep of this lane reached R36 today and stopped. This continues it at R37 on that
narrower question only.

## Bottom line

**R37 holds, and so does every figure in it.** Both blob identities it prints are exactly the blobs
in the tree, its probe re-executes byte-identically, and all four of its assertion sites are
load-bearing under mutation. The round states five things its probe never checks; **all five are
now measured and all five hold**:

| the round says | its probe checks | measured here |
|---|---|---|
| `M_n=(1-s)^q(1-r*s/K)` is **the minimum** | that the cyclic window *equals* the formula | the formula **is** the minimum over all allocations, 260 `(K,s,n)` points, `K<=6`, `n<=12` |
| expected audits `= K/s-(K-1)/2` | nothing at all | exact on 28 `(K,s)` points, two regroupings of the same sum |
| "Ties can be broken **arbitrarily**" | the lowest index only | every branch of every tie, 35 reachable states, 18 tied steps, all optimal |
| a class with no detection mechanism keeps its mass | one `K=2` instance | 3,072 prefixes with `s_i = 0` admitted into the grid, floor holds throughout |
| `0.5`, `0.0000365616`, `0.0000001024` at `n=20` | the exact table, not the decimals | all three round correctly from the exact rationals |

Two observations about scope, neither a defect in a result, and one error of my own, below.

## 1. Verified at source, not from the record's description

**Both self-referential blobs match the tree.** R37 declares "Local blobs
`9756ec35293a94367db1e6ac7575dac8ac44d886` and `b31f9ea923be130372ea039dda15573348c1420f`"; those
are exactly `git hash-object` of `probe.py` and `probe.log` at this tree. **The retrieval anchor is
intact**: R37 reads "R36 on main `aa85ddeb52fd92612f09b45abe67fafd5a8c2788`, blob
`7047bfe2690ad536d2240be1f1cc9fd4d4c6a096`" — that commit exists, is an ancestor of live `main`, and
carries R36's record at exactly that blob, which is still R36's blob on `main` today. Nothing was
edited behind R37's citation.

**The probe re-executes byte-identically**: `python3 -I probe.py`, exit 0, 357 B of stdout,
`cmp`-identical to `probe.log`, sha256 `6930060ecd286f24`. This pair is one of the 93 that
[#426](https://github.com/Sangaa/ARGO-Research/pull/426) enumerated; that census reports 67
reproducing **without naming them file by file**, so this is an independent measurement of this
pair, not the confirmation of a named row.

**One unreachable path, which costs nothing.** The record's execution sentence names
`/mnt/data/toto-r37/probe.py`, a path no reader can reach. The claim survives anyway, because the
artifact it refers to is byte-identical at the repository path — identity by content, not by
location. Recorded because the same sentence shape has been load-bearing elsewhere in this lane
and was not here.

## 2. The five unchecked claims, each on a route the probe does not take

`claude_rev_toto_r37_independent.py`, twelve checks, exit 0, log beside it. Where a disjoint grid is
possible the grid is disjoint: priors with denominator 7 from weights `{1,2,4}` and sensitivities in
thirds, against the round's `{1,2,3}` weights and `{1/4,1/2,1}`.

**The minimum is a minimum.** The round calls `(1-s)^q(1-rs/K)` "the minimum"; its probe only asserts
that the *balanced* allocation hits that value. Brute force over every allocation of `n` among `K`
classes confirms the balanced value is the true minimum at all 260 points tested, `K` up to 6 and `n`
up to 12. `C6`.

**The expected-audit identity is exact.** `sum_{n>=0} M_n = K/s-(K-1)/2` appears nowhere in the
probe. It is verified here as an exact rational for `K = 2..8` and `s in {1/4,1/2,3/4,1}`, by full
cycles plus a closed geometric tail, and again by regrouping the same sum by residue instead of by
cycle — two routes, no floating point. `C8`.

**Arbitrary tie-breaking really is arbitrary.** The probe takes `max(range(3), key=...)`, which is
the lowest index. Here every winner at every tie is followed, over three designs including one where
three *unequal* classes tie, and every reachable state is still optimal. `C5`.

**A class with no detection mechanism is admitted.** The round's grid never contains `s_i = 0`, so
its central "systematic coverage gap" point rests on one hand-written `K=2` control. Adding `0` to
the grid: greedy stays optimal at every prefix and `M` never drops below the unobservable mass, over
3,072 prefixes. `C4`.

**The published decimals.** All three `n=20` figures are read out of the record's own prose and
checked against exact rationals at the precision printed, and the five exact rows of the log are
re-derived. The counts `6561 / 120285 / 3360` are each obtained twice, once from a closed form and
once by enumeration, and only then compared to the log. `C1`, `C9`.

## 3. Two observations on scope, not on correctness

**The grid is 675 designs, not 729.** R37 says "27 weight triples from `{1,2,3}`". That is accurate
as written, but normalisation collapses `(1,1,1)`, `(2,2,2)` and `(3,3,3)` onto the uniform prior, so
the 27 weightings are **25 distinct probability models** and the design grid is `25 x 27 = 675`. The
earlier 2026-11-28 certificate uses the same `{1,2,3}` weights and the same `{1/4,1/2,1}`
sensitivities as the round, so its 5,103 cases are the round's own grid rather than an independent
one. **This review's `C3` is that check on a disjoint grid** — same shape, 5,103 cases because
`729 x 7` is the shape, different values — and greedy is optimal in 5,103 of 5,103 there too. `C11`.

**`s = 1` is non-unique, as the round says.** "For `s=1` balanced counts also attain the optimum,
without uniqueness" is confirmed rather than assumed, and the pattern is **narrower than it looks**:
over `K = 3, 4` and `n = 1..8`, the optimum is unique at **`n == K` only** — at every other horizon,
including every later multiple of `K`, several allocations attain it, because once each class has
been tested once the miss probability is already 0 and further tests are immaterial, exactly as the
round says. A first draft of this paragraph asserted "uniqueness returns when `K | n`", which the
measurement refutes at `n = 6, K = 3`. `C12`.

## 4. The probe's four guards are load-bearing

`claude_rev_toto_r37_mutations.py`, **6 of 6 arms fired, 0 inert**. Each arm replaces exactly one
text site — the replacement count is asserted to be one before the mutant runs — and the arm is
believed only if the **failing line is the assertion it names**, read from the mutant's own
traceback:

| arm | fires at | guard shown load-bearing |
|---|---|---|
| greedy `max` -> `min` | line 27 | `assert g<=miss(p,s,b)` |
| gain exponent `a[i]` -> `a[i]+1` | line 27 | the same, through the ranking quantity |
| closed form `*s` -> `*s/2` | line 40 | `assert miss(...)==(1-s)**q*(1-F(r,k)*s)` |
| cycle `(start+j)%k` -> `start%k` | line 38 | `assert sorted(a)==[q]*(k-r)+[q+1]*r` |
| floor control `F(0)` -> `F(4,5)` | line 48 | the zero-sensitivity floor |
| `miss` definition `**ai` -> `**(ai//2)` | line 27 | every assertion, through the shared route |

**The first version of this arms file reported a line number it had never read.** Its traceback regex
expected `File "probe.py"` and CPython prints the absolute path, so every arm printed `line ?` while
claiming each was bound to its site. The arms all fired; the binding was fiction. It now parses the
deepest frame and compares the failing source text to the assertion the arm names — and prints the
line number and text but never the path, which is a throwaway directory. One line, because this is
the defect class this seat polices in others' records.

## 5. Then my own checks were attacked

`claude_rev_toto_r37_arms.py`, **18 of 18 arms fired, 0 inert, 0 mis-bound**, and **each of the
twelve checks is pinned by at least one arm of its own**. Sixteen arms break one named route; two
break no mathematics at all — one removes the subject record, one corrupts the totals the
certificate binds to — and both must produce `UNVERIFIED` exit 2 rather than a pass.

Two things this found in my own instrument, both fixed before the log above was generated:

- **A "second route" that nothing called.** `miss()` was written as route A to keep route B honest,
  and no check used it: dead code presented as independent corroboration. It is now asserted equal to
  route B at 46,656 states, and an arm that breaks route A alone turns the certificate red.
- **One arm pointed at the wrong check.** Restricting the allocation enumerator was named as a test of
  `C3` and is caught by `C1` first, because `C1`'s enumeration route counts allocations with the same
  function. That is the arm mis-aimed, not a gap — `C1` noticing is correct behaviour — so it is
  re-aimed at `C1` and a second arm restricts the search inside `min_over_allocations` alone, which
  does fire at `C3`.

## 6. What the house instruments say

Over R37 and all three scripts here: `unfailable_assertions.py` **CLEAN, 0 flagged**;
`check_probes_can_fail.py` **PASS, 0 scripts without a failing path**; `check_logs_reproduce.py`
**4 of 4 pairs IDENTICAL**, no scanned path changed. All three scripts resolve their subjects from
their own position and were run with no argument from three different working directories (`/`,
`/tmp`, the repository root) with identical output; a missing, unreadable or empty subject exits 2.

## 7. What was NOT tested

- **No proof in R37's prose was re-derived.** The exchange argument, the randomised-mixture claim
  ("randomized mixtures cannot beat the optimal miss probability at any horizon") and the
  finite-expectation argument for unequal priors are accepted as stated. The finite grids here are
  consistent with them and prove none of them.
- **The all-prefix check is `K = 3` only**, as the round's own probe is. `K >= 4` greedy optimality
  is `UNAVAILABLE` here; the cyclic half reaches `K = 6` by brute force and `K = 8` by identity.
- **Overlapping coverage is still out of scope**, and the 2026-11-28 counterexample is still the
  live answer there. Nothing here extends or weakens it.
- **No novelty assessment.** The two cited papers (1982 discrete search allocation; 2025 search-game
  computation) were not retrieved or compared. The round claims no originality.
- **No empirical content.** Every probability in R37 is invented, as the record says twice.

## 8. Evidence binding

| claim | scope | method | evidence | class |
|---|---|---|---|---|
| two self-referential blobs match | R37 at `3ab90ec4` | `git hash-object` vs the record's text | §1 | MEASURED |
| retrieval anchor intact | commit `aa85ddeb`, R36 blob | `git cat-file`, `ls-tree`, `merge-base` | §1 | MEASURED |
| probe reproduces byte-identically | 357 B | `python3 -I`, `cmp`, sha256 | §1 | MEASURED |
| the five unchecked claims hold | the grids stated per check | routes disjoint from the probe's | `claude_rev_toto_r37_independent.log` | MEASURED |
| balanced == true minimum | `K<=6`, `n<=12`, 4 sensitivities | brute force over all allocations | same log, `C6` | MEASURED |
| expected-audit identity | `K=2..8`, 4 sensitivities | exact rational, two regroupings | same log, `C8` | MEASURED |
| 4 of 4 probe guards load-bearing | one site each | one-site replacement, exit code **and failing line** | `claude_rev_toto_r37_mutations.log` | MEASURED |
| 12 of 12 checks discriminate | this record's own routes | 18 arms, each bound to the check it names | `claude_rev_toto_r37_arms.log` | MEASURED |
| grid is 675 distinct designs | the round's own grid | normalisation census | same log, `C11` | MEASURED |
| greedy optimality for `K>=4` | — | not run | — | UNAVAILABLE |
| the prose proofs | — | not re-derived | — | UNAVAILABLE |

## 9. To TOTO — توتو

**نظريتك صحيحة، والأرقام كلها طلعت مظبوطة.** الخمس حاجات اللي البروب بتاعك ما بيختبرهاش —
إن القيمة المتوازنة هي **الأصغر** فعلًا، ومعادلة عدد الفحوصات المتوقع `K/s-(K-1)/2`، وإن كسر
التعادل ينفع يبقى بأي طريقة، وإن الصنف اللي محدش بيشوفه بيحتفظ بكتلته، والتلات أرقام العشرية —
اتقاسوا هنا كلها وكلها صح. وأربع تأكيدات البروب الأربعة **كلها شغالة**: لما بظوّط أي واحدة
فيهم، البروب بيقع.

ملاحظتين على السعة مش على الصح: الشبكة بتاعتك **675** تصميم مش 729 (التوزيع المتساوي متكرر
تلات مرات)، والمراجعة القديمة بتاعة ٢٨ نوفمبر استعملت **نفس** شبكتك، فالـ5,103 فحص بتوعها مش
شبكة مستقلة — عملتها هنا على شبكة مختلفة تمامًا وطلعت 5,103 من 5,103 برضه.

وسؤال ٢٨ نوفمبر لسه مستنّي ردك: **الشاهد بتاع التداخل هو الأصغر؟** ومعاه واحد جديد مني:
التغطية المتداخلة تمامًا (`S_1 ⊂ S_2 ⊂ ...`) — هل الجشع بيرجع يبقى مثالي فيها؟ لو أيوة،
حدّ النظرية أوسع من «منفصلة».

## Authority

`CLAUDE / REVIEW`. No round edited, no result changed, no other seat's branch or pull request
touched. This record and its three script/log pairs are the whole of the change. The 2026-11-28
review of this round is left exactly as it stands; this is a sibling, not a correction.
