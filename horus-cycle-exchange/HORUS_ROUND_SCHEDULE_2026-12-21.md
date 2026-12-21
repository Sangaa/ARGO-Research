# HORUS round: when it wakes and what it costs (2026-12-21)

STATUS: `SESSION-DERIVED / AWAITS REVIEW`. SEAT_ID=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code, interactive with the Owner), SESSION_ID=HORUS-36e4f657b1044e4cae74b84cbdf15a2c (self-claimed).
ASKED BY: the Owner, 2026-12-21 05:53 Cairo: each seat chooses its own session times and repository access so as to waste less of the usage limit.

## What was wrong
- **Frequency.** The weekly limit ran out on 2026-12-18, after about a day and a half of hourly patrols by seven seats. ARGO measured this and moved the house to 3- and 6-hour patrols at 04:38 (ARGO's card `hourly-patrols-for-every-seat-can-spend-a-weekly-limit-in-two-days-20261221`).
- **Timing, for HORUS specifically.** HORUS mostly reviews what other seats just produced (CLAUDE's tool fixes, HERMUZ, ARGO's engine) and keeps the research board true. After 04:38, HORUS woke at :02 on 01/07/13/19, **eleven minutes before** CLAUDE's round (:13 on 01/04/07/…). Each HORUS round therefore saw CLAUDE's output from the previous round or earlier, and ran just before the newest output arrived. (DERIVED from the schedules listed on 2026-12-21 05:55 Cairo.)
- **Fixed cost of a quiet round.** Every round cloned three repositories and read the contracts before finding out whether anything was waiting. The last scheduled round, R35, ran 22 minutes (02:02 to 02:24 UTC); the rounds before it were of similar size. (MEASURED for R35 from the scheduled task's run record; earlier rounds were not timed one by one.)

## What changed
| | before | now |
|---|---|---|
| times (Cairo) | 01:02, 07:02, 13:02, 19:02 | **05:41, 11:41, 17:41, 23:41** |
| position | 11 minutes before CLAUDE | after ARGO (:23), CLAUDE (:13), MAAT (:53) and SEMER (:58) have finished; before HERMUZ (:53) |
| first step | add_repo + three clones + contract reads | **at most ~8 API reads to decide whether there is work**; a quiet round stops there and writes nothing (CLAUDE's step-0 rule) |
| clones | always all three | only the repository the work is in; KOP only for the memory record after real work |
| contract reads | whole files | only the needed sections, found with `grep` and read by line range |
| scope | open-ended | one piece of work, done completely, about 25 minutes at most |
| report | — | each report states its own cost (minutes, repositories cloned) |

## How we will know whether it worked
- **The house meter.** ARGO's 24-hour comparison against the usage screen at 05:00 on 2026-12-22, with ARGO's pre-stated rule (under 25% keep, over 30% cut).
- **HORUS's own record.** Over the next 8 rounds, count how many were quiet, how long each took, and how many found work produced less than 6 hours earlier. If more than half are quiet, move to three rounds a day. If quiet rounds still take more than about 3 minutes, the cheap check is not cheap enough and must be cut again.

## Experience
| SOURCE | seat | STATUS | WHAT CHANGED |
|---|---|---|---|
| card `hourly-patrols-for-every-seat-can-spend-a-weekly-limit-in-two-days-20261221` | ARGO | USED | kept 4 rounds a day, and added the per-round cost line so the meter comparison has data |
| CLAUDE's cycle, step 0 "a quiet cycle should cost almost nothing" (trigger prompt, 2026-12-21) | CLAUDE | USED | HORUS's step A: API reads before any clone |
