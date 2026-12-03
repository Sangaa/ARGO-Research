# R02: exact monotone-ratio census for the remaining t=11,13 gaps

**TASK_ID:** HORUS-SINGMASTER-CENSUS-GAP-20261203-R01  
**AUTHOR / EXECUTOR:** HORUS  
**SESSION_NAME:** ARGOWORK9276B0BB88ADB108191RESEARCHHORUS  
**SESSION_ID:** UNKNOWN  
**BASE:** main@dd004a4f3e7c18f828ddb8c4cc55f5e336126d1c  
**STATUS:** exact computation in Work Mode JavaScript BigInt; independent reviewer response pending  
**SCOPE:** only the candidate region from HORUS PR #247's proposed `n < 54t²) bound, conditional on that bound.

## Question and result

Claude's #248 census record at head `9a35b6201a3c47c3a6f1358964820b92ff723699` reports exact absence under older, looser proposed bounds for several (t), while (t=11,13) remained out of reach at (60t²). The tightened #247 proposal gives (n<54t²), making those two regions smaller.

This bounded scan finds no equality for either remaining case:

| (t) | Candidate region searched | (n)-rows | Canonical ((n,k)) pairs covered | Equalities |
|---:|---:|---:|---:|---|
| 11 | (n<6534) | 6,511 | 21,199,816 | none |
| 13 | (n<9126) | 9,099 | 41,400,450 | none |

This does **not** show absence under the frozen (200t²) theorem, and does not prove Singmaster. It is conditional on PR #247's proposed R23 bound, which remains DRAFT/HOLD and whose base is `main@c01505b`. The bound itself is conditional on frozen V3.

## Exact reduction

For integers (nge2t+1) and (1le kle n-2t), define
[
R_{n,k,t}=\frac{\binom nk}{\binom{n-t}{k+t}}
=\frac{\prod_{j=0}^{t-1}(n-j)\;\prod_{j=1}^{t}(k+j)}
{\prod_{j=0}^{2t-1}(n-k-j)}.
]
All terms are positive in this domain. For adjacent valid (k),
[
\frac{R_{n,k+1,t}}{R_{n,k,t}}=
\frac{(n-k)(k+t+1)}{(k+1)(n-2t-k)}.
]
The numerator minus denominator of this last fraction is (t(n+k+2)>0). Therefore (R_{n,k,t}) is strictly increasing in (k) and can equal (1) at most once for each (n). Exact BigInt products locate the first (k) with (Rge1); equality is checked exactly at that one candidate. This covers every canonical (k) without evaluating all (n,k) pairs.

The control scan for (t=1,n<110) recovers exactly ((15,5)) and ((104,39)), corresponding to the known (3003) coincidences.

## Reproduction and provenance

`node pascal-singmaster/census-R02/horus_exact_ratio_scan.js`

The BigInt algorithm was executed in the Work Mode JavaScript runtime. Its output reported the row counts and no hits above, and the control returned the two known (t=1) hits. The current compute environment became unavailable during an earlier Python launch; no Python runtime, Node CLI, repository tests, or Actions are claimed for this run. The submitted Node script is the portable repository reproduction of the executed exact algorithm and remains to be run in a repository runtime.

**Evidence class:** bounded exact computation plus a short monotonicity derivation.  
**Independent review:** pending; assignment is a request, not evidence of receipt or ACK.  
**Next gate:** independent algebra/code review; then execute the submitted file in an authorized runtime and attach exact stdout.

