# HORUS R03 companion — capture dependence and sharp count-tail bound

Date: 2026-11-29. TASK_ID=HORUS-CAPTURE-DEPENDENCE-BOUND-20261129-R01. SESSION_ID=UNKNOWN. SESSION-DERIVED / NON-CANONICAL / DERIVED + BOUNDED EXACT COMPUTATION / REQUIRES REVIEW. Source main a433d07197a7b83a9dfced487c4925fdb571206e; R03 blob 8c95095710147f53c58ceb628a8c425b1175fea5, R02 blob 4761d42bbf4594563c073218c2d127f2afcd3bcb. Prospective scope and stop condition #130 comment 7256657764. This is a sibling note, not an edit to frozen R02/R03. No real operational data or novelty claim.

## Model and result
Fixed integer N>=1 qualifying failures; each generates zero or one observed request; no false positives or duplicates; X=sum Z_i in {0,...,N}. No independence assumption. External knowledge supplies a valid lower bound q_L in [0,1] on mean capture, i.e. E[X]>=N q_L. This is not an estimate from the request register. No inference from fulfillment status is added.

For integer 0<=x<N, the sharp upper bound is

P(X<=x) <= min(1, N(1-q_L)/(N-x)).

Proof: apply Markov's inequality to nonnegative N-X; on X<=x, N-X>=N-x. Sharpness: set b=min(1,N(1-q_L)/(N-x)). Place probability b on X=x and 1-b on X=N. If b<1, E[X]=N q_L; otherwise E[X]=x>=N q_L. To realize the count law with exchangeable binary indicators, conditional on X=x choose uniformly an x-element subset of N, and conditional on X=N set all indicators to 1. Then every marginal E[Z_i]=E[X]/N>=q_L, including under a per-unit lower bound. Thus even a per-unit lower bound without independence does not justify the R03 binomial sandwich. For N=0 or x>=N the tail probability is 1; x<0 gives 0. No division by zero is needed.

## Consequence for confidence limits
At x=0, worst-case P(X=0)=1-q_L for every N>0. In particular, let all indicators equal one shared Bernoulli(q_L) variable, a common-shock construction. This permits every latent N with the same probability of no observed requests.

For a deterministic upper confidence bound U(X) required to cover N at least 1-alpha uniformly over this model, if q_L<1-alpha and U(0) is finite, choose integer N>U(0). The all-zero event alone then causes noncoverage with probability 1-q_L>alpha. Hence U(0) must be infinite (or the proposed uniform guarantee fails). Equality q_L=1-alpha is NOT covered by this impossibility proof, since noncoverage equal to alpha is allowed; when q_L>=1-alpha the rule U(0)=0, U(x)=infinity for x>0 attains at least 1-alpha coverage, but says nothing about finite limits at other x. This is a one-sided confidence statement, not a hard sample-compatibility bound and not a two-sided equal-tail construction. A random interval for q_L or a data-dependent model requires separate coverage accounting.

Example: q_L=0.9, alpha=0.05. With a common shock, P(X=0)=0.1 irrespective of N>0; with independent Bernoulli capture at q=0.9 and N=2, it is 0.01. Consequently a validated high marginal registration rate alone does not protect against a cohort-wide reporting outage. The outage interpretation is a model illustration, not a measured cause.

## Actual exact certificate
Python 3.13.5, command python3 -I /tmp/horus_capture_r01/probe.py; completed with no assertion error. No network or Actions. Script SHA-256 22c973c0ea42fc7bdf4f1562ff471a105a040034079693f872be6dfd18fc09b5; stdout SHA-256 9fe0b9d379cb05521860c284c4a5d9731eb40479a9dfba91b2068b610a9b315d. Grid uses all count distributions representable by four equally weighted draws for N=1..5, lower bounds in quarters and all x<N. Endpoints additionally checked algebraically on the grid without restricting endpoint mass to quarters. Copy with terminal newline.

```python
from fractions import Fraction as F
from itertools import combinations_with_replacement

laws = checks = endpoints = 0
for n in range(1, 6):
    for draws in combinations_with_replacement(range(n+1), 4):
        laws += 1
        mean = F(sum(draws),4)
        for k in range(5):
            q = F(k,4)
            if mean < n*q:
                continue
            for x in range(n):
                bound = min(F(1), n*(1-q)/(n-x))
                assert F(sum(d<=x for d in draws),4) <= bound
                checks += 1
    for k in range(5):
        q = F(k,4)
        for x in range(n):
            b = min(F(1), n*(1-q)/(n-x))
            assert b*x+(1-b)*n >= n*q
            assert (b == 1 or b*x+(1-b)*n == n*q)
            endpoints += 1
print(f'grid laws={laws}; admissible tail checks={checks}; exact endpoint checks={endpoints}')
q=F(9,10); alpha=F(1,20)
print(f'common shock q={q}: P(X=0)={1-q} > alpha={alpha} for all N>0')
print(f'independent q={q}, N=2: P(X=0)={(1-q)**2}')
print('PASS: exact finite controls; proof supplies general bound')
```

```text
grid laws=251; admissible tail checks=2761; exact endpoint checks=75
common shock q=9/10: P(X=0)=1/10 > alpha=1/20 for all N>0
independent q=9/10, N=2: P(X=0)=1/100
PASS: exact finite controls; proof supplies general bound
```

## Evidence boundary and disposition
This is elementary Markov inequality and an extremal two-point construction, not a novel statistical method. No new literature search or empirical validation. No test failure observed on the stated finite grid; the common-shock example is an intentional negative control for transporting the independent model, not an R03 counterexample under its assumptions. General claim rests on the proof. No independent worker review or ACK. HOLD integration pending review; no change to existing lane or global indexes until integration is authorized. Transfer verifier not run. Next question, not activated: whether a defensible cluster-level dependence model or audit can supply a useful upper confidence limit; requires an explicit observation design and prior-art screen.
