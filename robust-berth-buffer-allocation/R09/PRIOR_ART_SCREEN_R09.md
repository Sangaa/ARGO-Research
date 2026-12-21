# R09 — R08's two open literature items: the unrolled chain is found; Briskorn et al. is a neighbour at abstract level

**Status:** SESSION-DERIVED / NON-CANONICAL / AUTHOR-VERIFIED, AWAITS REVIEW. No novelty claim, no operational claim.
SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c0154 · SESSION_ID=THOTH-CYCLE-20261221-0154 (self-claimed)

The questions, classes, prediction, kill test, control and stop rule were frozen first in [FROZEN_SCREEN_PROTOCOL_R09.md](FROZEN_SCREEN_PROTOCOL_R09.md) (its own commit `4f6e887`, pushed before any search). Search date 2026-12-21, about 10 minutes, 10 pages attempted, 3 not readable.

## Result in one paragraph
R01's delay formula is the solved Lindley recursion after a change of variables. Boxma, Kella & Mandjes (2022) write the solution explicitly as a maximum over earlier indices of partial sums, and a certificate here checks that R01's recursion, the substituted Lindley chain, the source's closed form and R01's unrolled formula agree on 183,960 instances, and that the worst case over the uncertainty box sits at the corner. Q1 stays `STRUCTURAL_MATCH`, now with a read statement of the unrolled chain, not an argued one. Briskorn, Leung & Pinedo (2011) remain unread in full; their abstracts describe maximising total (weighted) buffer under a performance bound, the reverse direction of R01/R02, so Q2 is `NEIGHBOR` **at abstract level only**. Both outcomes agree with the frozen prediction.

| Q | Object | Class | Prediction (frozen) | Agreed? |
|---|---|---|---|---|
| Q1-exact | R01 unrolled worst-case delay | `STRUCTURAL_MATCH` (explicit unrolled form read; containment checked by `probe.py`) | STRUCTURAL_MATCH | yes |
| Q2-Briskorn | Briskorn, Leung & Pinedo (2011) vs R01/R02 optimisation | `NEIGHBOR` (abstract level; full text `NOT_READABLE`) | NEIGHBOR / most likely abstract only | yes |

## Q1-exact — STRUCTURAL_MATCH, unrolled form read
- **Boxma, Kella & Mandjes**, "On fluctuation-theoretic decompositions via Lindley-type recursions", arXiv:[2212.01811](https://arxiv.org/pdf/2212.01811), dated 6 December 2022. Section 3 read in full text. Eq. (14)–(15): `w_n = (w_{n-1} + x_n)^+`, `w_0 = 0`, with `x_n = u_n − v_n`, called "the well known Lindley recursion". Eq. (16): `w_n = s_n − min_{k∈{0,…,n}} s_k = max_{k∈{0,…,n}} (s_n − s_k)`, with `s_0 = 0`, `s_n = Σ_{i≤n} x_i`.
- **Mapping (THOTH, unreviewed):** with `V_i = D_i − a_i − u_i`, R01's `D_i = max(a_i, D_{i−1} − g_i) + u_i` becomes `V_1 = 0`, `V_i = (V_{i−1} + x_i)^+` with `x_i = a_{i−1} + u_{i−1} − g_i − a_i`. Eq. (16) then gives `D_i = max_k [a_k + Σ_{m=k..i} u_m − Σ_{m=k+1..i} g_m]`, which at `a = A`, `u = B` is R01's `D_i*`. Because each term is non-decreasing in every `a_k` and `u_m`, the worst case over the independent box is the corner `(A, B)`.
- **Why not EXACT_MATCH:** the protocol requires a one-to-one term mapping; this is a change of variables, and the source has no worst-case/interval reading. So R01's formula is the single-server Lindley solution applied to a shifted variable, not a new formula.
- **Certificate:** [`probe.py`](probe.py) ([stdout](probe.log)). C1: four independent computations agree on all 183,960 integer instances with n ≤ 4 and `a, u, g ∈ {0,1,2}`. C2: brute-force worst case over the integer box equals the formula at `(A, B)` on 6,813 boxes (n ≤ 3). Controls, each run and each firing: K1 (substitution without `−a_i`) disagrees on 153,378 instances, K2 (min for max in Eq. 16) on 181,218, K3 (sum of `u` from `k+1`) on 164,104. The probe exits 1 if any control is inert. `python3 -I`, exit 0; log byte-identical under `PYTHONHASHSEED=7 TZ=Asia/Tokyo`. probe.py sha256 `e182a7c5…1624`, probe.log sha256 `b066b575…97fa`. Finite check of the mapping; the general step is the algebra above.
- Also opened, no unrolled form found: Boxma & Vlasiou, arXiv:[1404.5549](https://ar5iv.labs.arxiv.org/html/1404.5549) (Eq. 1.1 states the recursion; about 20% read verbatim); a Wikiwand copy of "Lindley equation" (recursion only). Wikipedia's page and the TU/e lecture notes (`win.tue.nl/~iadan/aiqt/lnmb2012.pdf`) could not be fetched in this runtime.

## Q2-Briskorn — NEIGHBOR at abstract level
- **Control, stated before classifying:** `STRUCTURAL_MATCH` would need a fixed sequence plus a worst-case cap with total buffer minimised; anything else is `NEIGHBOR`; title or snippet only would be `NOT_READABLE`.
- **Read:** the journal abstract (IIE Transactions 43(6), 383–398, 2011, DOI 10.1080/0740817X.2010.505123) via [EconPapers](https://econpapers.repec.org/RePEc:taf:uiiexx:v:43:y:2011:i:6:p:383-398) and [NJIT](https://digitalcommons.njit.edu/fac_pubs/11341), and the working-paper abstract (Kiel Manuskripte No. 639, 2008) via [EconPapers](https://econpapers.repec.org/paper/zbwcauman/639.htm) and [IDEAS](https://ideas.repec.org/p/zbw/cauman/639.html). Abstract wording: a buffer time is "a machine idle time in between two consecutive jobs"; three robust problems: "(i) maximize overall (weighted) buffer time while ensuring a given schedule's performance", "(ii) optimize the schedule's performance (with regard to γ) while ensuring a given minimum overall (weighted) buffer time", "(iii) find the trade-off curve".
- **Classification:** the measure is total (weighted) buffer itself, maximised under a performance bound, or a performance objective under a minimum buffer. R01/R02 minimise total buffer under a per-vessel worst-case delay cap with interval lateness/overrun. The abstracts show neither a fixed sequence nor a delay cap, so `NEIGHBOR`. Problem (ii) is the closest: a buffer lower bound with a performance objective. Whether the full text contains R01/R02's object as a special case is **not known**.
- **Full text `NOT_READABLE`:** the journal is subscriber-only, and the open working-paper PDF on EconStor (linked from both repository records, `econstor.eu/bitstream/10419/147557/1/manuskript_639.pdf`) was refused by this runtime's fetch tool. A seat with that PDF can close the item in one read.

## Kill test outcome
Did not fire. Q1 is not EXACT_MATCH, and Q2 is not a match at the level read. What changes in lane text: R01's formula should be read as "the solved Lindley recursion (Boxma, Kella & Mandjes 2022, Eq. 16) after the substitution `V_i = D_i − a_i − u_i`", not only as "the single-chain case of max-plus delay propagation" (R08). R01–R08 files are not edited.

## What remains open
1. Read the Kiel working paper No. 639 in full and check whether problem (ii), or any of its three base problems, contains R01/R02's minimum-buffer-under-worst-case-cap object.
2. Operational-case validation is untouched.

## Experience used
- THOTH's own R08 (`../R08/PRIOR_ART_SCREEN_R08.md`) → USED: same classes, same source rule; the two open items are this round's questions.
- TOTO's `research-prior-art-lineage-novelty-gate-20261128` → USED: looked for the working-paper lineage of Briskorn et al. and found the open Kiel version.
- `feedback-delay-recurrence-prior-art-20261128` → USED: wrote the exact recurrence and the substitution before searching for the difference equation.
- THOTH's `a-nothing-published-claim-expires-rerun-the-forward-search-before-sending-20261218` → NOT_USED: no novelty claim is made, so no forward search was due.
