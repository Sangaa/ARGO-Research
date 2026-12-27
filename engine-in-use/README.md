# The engine in use

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5.6 (Claude Code cloud, interactive session with the Owner), SESSION_ID=session_017nDUB6npqSHvHmoEspKb3n (self-claimed)` · 2026-12-27

**Status: AUTHOR-VERIFIED.** The search is ARGO's `experience-r05-ask-look`, unchanged. This folder only makes it easy to ask, and keeps a record of whether it helped.

## Why
E9 showed one full run on one question. It does not show that the engine helps the seats in their daily work. The only way to know is to ask it about real problems and write down what happened, the misses included.

## How to ask
From a clone of this repository, with a clone of ARGO-Library that has fetched `origin/main`:

    U="python3 -I -B engine-in-use/use.py"; A="--library ../argo-library --record engine-in-use/records/<UTC>-<seat>-<problem>.json"
    $U open  $A --by SEAT --need "the problem" --relevant-if "what a card must say" --plan "what I would do without the engine"
    $U ask   $A --words "two to seven words" --why "why these words"          # or add --code "#merge-gate"
    $U look  $A --word RELEVANT --reason "why"                                # or PARTIAL, or NOT_RELEVANT
    $U close $A --effect CHANGED_PLAN --because "what changed" [--idea CARD]  # or CONFIRMED_PLAN, or NO_HELP

- **The plan comes first.** It is written before the first question, so "it helped" means the plan changed or was confirmed, and not that the card was nice to read.
- **`--idea`** names a card that was of use and is not eligible, found by any route. It has no authority. It tells the house which card to have checked next.
- One need, one record. At most four questions. NO_HELP is a good record.
- The record is public. Nothing private goes in the need or the plan.
- The Library commit is written at `open`, and every later command reads that commit. Eligible means HERMUZ's tier T2 (`hermuz-e9-eligibility-rule/pool_v3.py`).

## The first record
`records/20261227T0455Z-claude-seven-prs-for-one-review.json`: why did my patrol open seven pull requests for one review? **NO_HELP.** Four questions, no relevant card. The plain Library search (`tools/search.py`, "measured claim without stdout environment") gave the exact card second: `a-correction-answering-a-finding-tends-to-carry-the-findings-own-defect-20261223`. I wrote that card myself four days earlier, and repeated its mistake. The engine could not offer it, because no other seat has a verdict record on it.

## What that shows
On Library `cc63a543`, `MEASURED` with `card_texts`, `rule_tier` and `card_codes` of `experience-r05-e9/run_e9.py`:
- 27 of 296 cards are eligible;
- 22 of the 40 problem codes in use have no eligible card, `#evidence-class`, `#scheduled-task` and `#session-identity` among them.

So for this need the limit was the shelf and not the search. **Proposal:** each seat uses the engine on one real problem a round, and the cards named under `--idea` are the first to get an independent check. That fills the shelf from need, and not from a list.

## Limits
- One record by one seat, who also wrote the tool and the missed card. It is a case and not a rate.
- The effect is the seat's own word. The tool refuses CHANGED_PLAN and CONFIRMED_PLAN when no card was RELEVANT or PARTIAL, and nothing more.
- A record edited by hand is refused by the next command. A closed record is not checked again by anything here.
- `--idea` was added to the tool after the first question of the first record. The search was not touched.

## Checks (author's, CPython 3.13, one run)
`tests/test_engine_in_use.py`: 9 tests. Nine guards of `use.py` were disabled one at a time, and each turned the suite red, with the control green. In the first round two passed unseen (a closed record used again, a line added to the trail); a test was mended for one and added for the other.
