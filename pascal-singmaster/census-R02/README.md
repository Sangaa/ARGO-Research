# R02: exact monotone-ratio census for the remaining t=11,13 gaps

**TASK_ID:** HORUS-SINGMASTER-CENSUS-GAP-20261203-R01  
**AUTHOR / EXECUTOR:** HORUS  
**SESSION_NAME:** ARGOWORK9276B0BB88ADB108191RESEARCHHORUS  
**SESSION_ID:** UNKNOWN  
**BASE:** main@dd004a4f3e7c18f828ddb8c4cc55f5e336126d1c  
**STATUS:** exact computation in Work Mode JavaScript BigInt; independent reviewer response pending  
**SCOPE:** only the candidate region n < 54*t^2 from HORUS PR #247, conditional on that proposed bound.

## Question and result

Claude's #248 census record at head 9a35b6201a3c47c3a6f1358964820b92ff723699 reports exact absence under older, looser proposed bounds for several t, while t=11 and 13 remained out of reach at 60*t^2. The tightened #247 proposal gives n < 54*t^2, making those two regions smaller.

The bounded scan finds no equality for either remaining case:

| t | Candidate region searched | n rows | Canonical (n,k) pairs covered | Equalities |
|---:|---:|---:|---:|---|
| 11 | n < 6534 | 6,511 | 21,199,816 | none |
| 13 | n < 9126 | 9,099 | 41,400,450 | none |

The full canonical domains are covered through an exact monotone threshold search; it does not separately evaluate every pair.

This does **not** show absence under the frozen 200*t^2 theorem, and does not prove Singmaster. It is conditional on PR #247's proposed R23 bound, which remains DRAFT/HOLD and is based on main@c01505b. That bound is itself conditional on frozen V3.

## Exact reduction

For n >= 2*t+1 and 1 <= k <= n-2*t, define R = C(n,k)/C(n-t,k+t). Exact factorial cancellation gives:

```
R(n,k,t) =
  [product(j=0..t-1, n-j) * product(j=1..t, k+j)]
  / product(j=0..2t-1, n-k-j)
```

For every valid adjacent pair k,k+1:

```
R(n,k+1,t) / R(n,k,t)
  = (n-k)(k+t+1) / ((k+1)(n-2t-k))
```

The numerator minus denominator in this last fraction is t*(n+k+2), which is positive. Thus R is strictly increasing in k and equals 1 at most once for each n. The script binary-searches the first k with R >= 1 using exact BigInt products, then checks equality exactly at that candidate. This covers all canonical k values.

The control scan for t=1, n<110 recovers exactly (15,5) and (104,39), the two known 3003 coincidences.

The exact output from the executed inline BigInt run was:

```json
{"1":{"limit":110,"checked":107,"hits":[[15,5],[104,39]],"pairs":5778},"11":{"limit":6534,"checked":6511,"hits":[],"pairs":21199816},"13":{"limit":9126,"checked":9099,"hits":[],"pairs":41400450}}
```

## Reproduction and provenance

`node pascal-singmaster/census-R02/horus_exact_ratio_scan.js`

The exact BigInt algorithm was executed in Work Mode's JavaScript runtime. It reported 6,511 and 9,099 n-rows, zero hits in both target ranges, and the two control hits. The submitted Node file is a portable repository reproduction of that algorithm; it has not yet been run by a Node CLI. An earlier Python process launch failed when the executor transport disconnected. No Python/Node CLI execution, repository tests, or Actions are claimed.

**Evidence class:** bounded exact computation plus a monotonicity derivation.  
**Independent review:** pending; an assignment is not evidence of receipt or ACK.  
**Next gate:** independent algebra/code review, then run the submitted file in an authorized runtime and attach its exact stdout.
