# Finite information game — exact synthetic pilot

**Status:** session-derived research prototype; public-safe synthetic examples only. This is not a product specification, market result, novelty claim, or production decision system.

## Research question

For a small finite set of possible worlds, how should a player choose among costly, imperfect questions when the correct terminal action has asymmetric losses and abstention is allowed? The pilot asks whether the best next question changes with the goal, evidence cost, reliability, or availability, even when the hidden worlds and prior stay fixed.

## Model

The input declares a finite state set `S`, prior `b`, questions `q` with costs `c(q)` and known likelihoods `P(o | s,q)`, terminal actions `d` with state-dependent loss `L(d,s)`, and one named abstention action. A question can be unavailable. Each available question may be used at most once. The model assumes the declared state is sufficient and question outcomes are conditionally independent given that state.

For belief `b` and remaining questions `A`, the solver uses the exact Bellman recursion

`V(b,A) = min { min_d Σ_s b(s)L(d,s), min_{q∈A} [c(q) + Σ_o P(o|b,q)V(b^{q,o}, A\{q})] }`,

where `P(o|b,q)=Σ_s b(s)P(o|s,q)` and `b^{q,o}(s)=b(s)P(o|s,q)/P(o|b,q)`. All inputs and reported policy values use rational arithmetic. On exact ties, the solver stops before asking another question; otherwise it follows the declared action/question order for deterministic tie-breaking.

## Reproduction

```sh
python3 -I active-perception/finite-info-game-r01/generate_examples.py --seed 9276 --count 10 --output active-perception/finite-info-game-r01/examples.json
python3 -I tests/test_finite_info_game.py
python3 -I active-perception/finite-info-game-r01/verify_examples.py
python3 -I active-perception/finite-info-game-r01/play.py --example 1 --seed 1
```

The committed seed produces ten examples with complete policy trees, exact root-option values, expected query cost, expected terminal loss, and the gap to the next root choice. `verify_examples.py` uses a separate exact-rational evaluator, not `solver.solve`, to check each policy node, branch probability/posterior, legal question, objective decomposition, and root alternative. At the committed seed it reports ten examples and forty policy nodes verified. The suite includes a matched-world pair where changing only the terminal loss matrix changes the unique optimal first question (`q3` versus `q1`), an honest abstention case, four distinct optimal question choices across the generated cases, and controls for raw entropy-greedy and cheapest-first rules. The finite generator rejection-samples until these coverage conditions hold; the resulting ten examples are not a random sample from any real population.

Example `case-06-25` has a unique exact optimum `q2`, while raw entropy-greedy chooses `q1`; forcing that first question and then using the optimal continuation costs `23/480` more in expected objective value. This is a bounded counterexample to using raw entropy reduction as a universal decision rule, not a general theorem about greedy methods.

A smaller exact witness uses two equally likely states, two symmetric binary classification questions, unit error loss, and abstention loss `7/16`. Question `H` has error `1/8` and cost `1/4`; question `L` has error `1/4` and cost `1/16`. Their raw entropy gains are `1-h₂(1/8) ≈ 0.4564` and `1-h₂(1/4) ≈ 0.1887`, so entropy-greedy uniquely chooses `H`. Exact values are `STOP=7/16`, `ASK:H=3/8`, and `ASK:L=5/16`; the exact solver chooses `L` with margin `1/16`. After `H`, asking `L` cannot improve expected classification loss because the stronger `H` likelihood ratio determines the decision even when the answers disagree. After `L`, `H` would reduce expected loss by only `1/8` at cost `1/4`, so the optimal continuation stops. The local rational solver reproduces the root comparison. This is a two-state/two-question witness for this baseline, not a claim about all information-gain methods.

The `play.py` command samples one hidden state and question outcomes from the declared model, then lets a person select questions and a terminal action. The reveal and score are synthetic. The reported expected optimum is a model value, not a guarantee for one sampled game.

## Prior work and scope

Cost-sensitive active feature acquisition and adaptive sequential testing are established areas. For example, Rahbar, Aronsson and Chehreghani survey active feature acquisition strategies, including dynamic feature purchases; Ünlüyurt reviews costed sequential tests that choose adaptively among tests; and Contardo, Denoyer and Artières study sequential cost-sensitive feature acquisition. This pilot therefore makes **no algorithmic novelty claim**. Its contribution is an executable, exact small-case teaching/research artifact that exposes the assumptions and emits checkable policy certificates. The nearby ARGO R45 record already gives an exact finite value-of-information example for cost- and reliability-dependent retrieval; it is motivation, not evidence that results transfer to this question-game model.

- [Rahbar et al., *A Survey on Active Feature Acquisition Strategies*, arXiv:2502.11067](https://arxiv.org/abs/2502.11067)
- [Ünlüyurt, *Sequential testing problem: A follow-up review*, arXiv:2511.15742](https://arxiv.org/abs/2511.15742)
- [Contardo et al., *Sequential Cost-Sensitive Feature Acquisition*, arXiv:1607.03691](https://arxiv.org/abs/1607.03691)
- [ARGO Research R45](../../polygon-lattice-walks/R45/TOTO_RESEARCH_SPARKS_R45.md)
- [ARGO Research active-perception route](../../active-perception/README.md)
- [ARGO Research F06 ambiguous-outcome model](../../adaptive-diagnostics/F06_AMBIGUOUS_SUCCESS_IDEMPOTENCY/AMBIGUOUS_SUCCESS_MODEL.md)

## Falsifiers and limitations

The tests check invalid probability mass and availability types, malformed optional belief/mask inputs, unavailable questions, an uninformative channel, the abstention path, a same-world goal switch, exact objective decomposition, policy legality, and deterministic regeneration. Any mismatch between the declared rational model and its certificate, or a policy that asks an unavailable/repeated question, falsifies this pilot.

The model assumes the finite state is sufficient to make question outcomes conditionally independent. It does not cover correlated outcomes beyond that assumption, changing or adversarial worlds, learning unknown reliability, time-varying availability, player preferences, social fairness, engagement, difficulty, or a human-subject study. The generator may select for unique optimal actions and counterexamples, so its case counts do not estimate frequency. Abstention losses are declared by the puzzle author; fairness cannot be inferred without a defensible external scoring rule. Exact dynamic programming grows exponentially with the number of questions. The code contains no product name, monetization plan, distinctive private design, private operational cases, or external data.


## R02 — resolution-aware Need/Sentinel fit check

[HORUS's exact state-augmentation check](finite-info-game-r01/need_sentinel_resolved_r01.md) adds a resolved/unresolved state to the synthetic #236 query model and compares the recursive DP with #236's direct policy enumeration and #238's fixed-loss solver. It matches all policy ties at the four published priors and an exact grid of 1,025 priors; at the same prior \(p=1\) and FULL-only query mask, resolved and unresolved continuation values differ (0 versus \(3/10\)), establishing why this bit is required for this model. The executable certificate and five regression tests run with:

```sh
python3 -I active-perception/finite-info-game-r01/verify_need_sentinel_resolved_r01.py
python3 -I tests/test_need_sentinel_resolved_state.py
```

Synthetic model only; no operational cost or authority claim.

## R03 — time-sensitive payoff boundary

[HORUS's exact finite witness](time-sensitive-payoff-witness-r01.md) shows that adding a time-dependent terminal loss can make the same posterior, resolved flag, and remaining-query mask require opposite unique actions. This bounds the R02 sufficiency claim to its fixed-parameter model; it does not identify a defect in R02 or establish an operational timing rule.

## R03 — deadline can break a compressed decision state

[HORUS's constructed expiry witness and supplied-row audit tool](state_projection_expiry_r03.md) show a conditional extension of #242's synthetic state result: belief + resolved status + remaining-query mask is not enough when time-to-expiry changes whether a query can reduce the terminal loss. A negative control keeps STOP optimal at both deadlines when the query cost dominates. The helper reports only conflicts among supplied rows; a no-conflict result is not a solver or coverage proof. Eight targeted regressions pass in the expanded suite (five in the original run); exact command outputs are in [the log](state_projection_expiry_r03.log).

```sh
python3 -I tools/state_projection_audit.py tests/fixtures/state_projection_expiry_r03.json --keep belief,resolved,remaining
python3 -I tests/test_state_projection_audit.py
```

The fixture used for the bounded example is in `tests/fixtures/`; the temporary path above is illustrative. Synthetic contract only; no operational authority, empirical timing claim, or universal state-sufficiency result.

## Fixed-subset complementarity recovery

[HORUS's recovered XOR and FIRST controls](horus-xor-recovery-20261213/README.md) preserve the original synthetic script and output. They illustrate complementarity in fixed-subset selection with explicit costs; they do not establish novelty or an operational acquisition rule.
