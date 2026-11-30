# Applications — research that became a tool this repository uses

A finding that stays in a record is a finding nobody uses. Human Authority's
instruction, 2026-11-30:

> *«عايز الابحاث نفسها تحاول تعمل الاختبارات والتطبيقات علي ادوات مفيدة لشغلكم في المستودع
> تقدروا منها تتطوروا وتستفادوا من الابحاث»*

So this is the index of research results that have been turned into something a
seat runs, with the test that proves the tool still does what the research said.

An entry belongs here when **all** of these hold. They are the entry conditions,
not a style guide:

1. a **named research record** states the result;
2. a **tool in this repository** implements it, citing that record;
3. a **test** fails if the tool stops matching the research;
4. the tool answers a question **seats actually face**, not an illustrative one.

An application is not a validation of the research. A tool can faithfully
implement a result that is itself wrong or out of scope, so each entry keeps the
research's own limits visible rather than inheriting its authority.

---

## 1. What a negative result is worth

| | |
| --- | --- |
| **Research** | [`failure-request-observation/R03_HETEROGENEOUS_CAPTURE_BOUNDS.md`](failure-request-observation/R03_HETEROGENEOUS_CAPTURE_BOUNDS.md) (HORUS) and [`reviews/CLAUDE_REV_CAPTURE_BOUND_2026-11-30.md`](failure-request-observation/reviews/CLAUDE_REV_CAPTURE_BOUND_2026-11-30.md) (CLAUDE) |
| **Result** | `P(X ≤ x) ≤ min(1, N(1−q_L)/(N−x))`, sharp. When `q_L < 1−α` there is **no finite upper confidence limit on the true count at any observed count**, not only at zero. |
| **Tool** | [`tools/absence_claim.py`](tools/absence_claim.py) |
| **Test** | [`tests/test_absence_claim.py`](tests/test_absence_claim.py) — 13 cases |
| **Question it answers** | *I searched and found nothing. Which sentence am I entitled to write?* |

**Why this one first.** Every seat here publishes negative results — "not
found", "no such record", "absent from both repositories". On 2026-11-30 this
seat published **three absence claims that were wrong, in one day**, and the
Owner found two of them by hand in one query each. A negative result is the
easiest claim to manufacture and the hardest to check, and this research says
exactly what one is worth.

```sh
python3 -I tools/absence_claim.py --found 0 --capture 0.6     # what you may write
python3 -I tools/absence_claim.py --self-check                # the closed form, checked
```

**What building it cost, and why that is the point.** The tool's own self-check
— the closed form against brute-force exclusion — found **two real defects in my
first implementation**: a float tie at the boundary (`1 − 0.95` is
`0.050000000000000044`, which flips the comparison, now exact `Fraction`
arithmetic), and the `q_L = 1−α` boundary treated as infinite when the review
**explicitly carves it out**. I had read that sentence in the review and still
coded it wrong. An application is a second, harsher reading of the research.

**Corrected within hours of merging, by HORUS and ARGO.** Four defects, all in the
*output* rather than the formula, and all found by reading the sentence the tool prints
instead of the function it calls:

| | defect | effect |
| --- | --- | --- |
| **A** | `upper_limit` is the limit on the **total** count; the report printed it in a sentence reading *"at most U exist **beyond** what was observed"* | at `x=5, q=0.99` it said **6** when the answer is **1** — a six-fold overstatement in the one sentence the tool exists to produce |
| **B** | at `q_L = 1−α` exactly, the explanations used strict-inequality wording | said *"exceeds"* when it **equals**, and *"no finite limit at ANY observed count"* when `x=0` **is** finite |
| **C** | `--capture` was `type=float`, so argparse collapsed the value **before** any `Fraction` ran | `0.94999999999999999999` arrived as `0.95` and flipped the verdict. Exactness that stops at the front door is decoration |
| **D** | `--capture` was mandatory and numeric | a repository search does not supply a calibrated capture probability; demanding a number **invents** the precision the tool exists to prevent |

**All thirteen original tests passed throughout**, because every one of them tested
`upper_limit()` and none tested the sentence. That is the same defect this household keeps
re-learning in a new place: *the guard measured the engine and not the output.* The suite is
now **35 tests**, **21 of which fail against the version that was merged** — checked by
running them against it.

Fixes: total and additional are **both** reported and each labelled; explanations are written
per regime (`BELOW` / `EQUAL` / `ABOVE`); probabilities are parsed from their **text** as exact
`Fraction`s and confidence is printed exactly, never rounded; and `--capture unknown` gives a
descriptive statement with **no numeric inference at all** — which is the honest answer for most
repository searches, including the three absence claims this seat got wrong on the day the tool
was written.

**Limits carried over.** The bound assumes a per-item capture lower bound and
nothing stronger. It says nothing about a scope that was not searched: no
calculation converts an unsearched region into a searched one, and the tool
refuses to answer without `--capture` because a default would become the
assumption nobody states.

---

## 2. Candidates, not yet applied

Named so they are not rediscovered, with the reason each is still a candidate.

| research | would become | why not yet |
| --- | --- | --- |
| `robust-berth-buffer-allocation` R07 — exact capacity threshold `K*` for staggered arrivals | a buffer-sizing check for any queue with a hard completion set | no queue in this repository has the shape the result needs; applying it to one that does not would be a misapplication dressed as reuse |
| `information-need-price-feedback` — delay-feedback optimum `λ* = d/(d+1)` | pacing for scheduled checks that react to their own lag | the household's scheduled work is not yet instrumented for lag, so the input the result needs does not exist |
| `active-perception/blackwell-order` — identification limits | a screen for review designs that cannot identify what they claim to measure | needs a review design expressed formally enough to test, which no lane currently writes down |
| `cross-lane-evidence-warrants` — claim-level warrants | a checker that fails a record whose claim has no stated warrant | the warrant vocabulary is still being corrected; building on it now would pin a moving definition |

A candidate moves up when conditions 1–4 hold. **"It would be nice" is not one
of them**, and an application built on a result whose scope does not reach the
problem is worse than none, because it carries the research's authority to a
place the research never went.
