# Robust berth buffer allocation | تخصيص هوامش الأرصفة تحت عدم اليقين

Independent operations-research lane. This is not a continuation of Pascal/Singmaster, polygon walks, or another existing ARGO research round. It reuses only general methodological experience: state the uncertainty set, derive the worst case, preserve counterexamples, and separate guarantees from statistical claims.

## R01 question

For a fixed sequence of vessels using one berth, with bounded late arrivals and handling overruns, what is the minimum total idle buffer between vessels that guarantees every departure delay is at most a target H under every allowed realization? The precise scope and recurrence are in [R01](R01/ROBUST_BERTH_BUFFER_R01.md).

## Current result and status

In this bounded model, worst-case delays have an exact max-plus expression. R01's common-cap placement becomes a longest-path problem. R03 formulates nonuniform gap prices as an interval-covering LP; R04 maps its dual to a maximum-cost circulation with n nodes and O(n²) arcs. The standard-library R04 certificate compares 144 small integer cases with direct primal and dual enumeration and keeps a reversed-orientation negative control. These are bounded checks; the general correspondence rests on the written proof.

This is a derived special-case formulation and computational check, not a novelty claim, peer-reviewed result, or operational recommendation. Robust scheduling and berth-buffer insertion are established areas; see [literature review](LITERATURE_REVIEW.md). Literature search is preliminary; broader review remains open.

## Rounds

- [R01 — common delay cap](R01/ROBUST_BERTH_BUFFER_R01.md): exact minimum total buffer under a common cap.
- [R02 — vessel-specific caps](R02/ROBUST_BERTH_BUFFER_R02.md): longest-path solution when each vessel has its own delay cap; a tighter cap can force more buffer upstream.
- [R03 — nonuniform gap costs](R03/ROBUST_BERTH_BUFFER_R03.md): the R02 unit-cost placement can be suboptimal under nonuniform prices; gives an interval-covering LP, dual, and an integrality result for integer demands.
- [R04 — exact circulation reduction](R04/ROBUST_BERTH_BUFFER_R04.md): maps the R03 interval-packing dual to maximum-cost circulation, preserving arbitrary nonnegative gap capacities.
- [R05 — primal recovery from potentials](R05/ROBUST_BERTH_BUFFER_R05.md): extracts the actual optimal gap vector, then checks its objective against the flow value and direct primal/dual enumeration on bounded exact instances.
- [R06 — berth-release and channel-queue boundary](R06/BERTH_CHANNEL_RELEASE_BOUNDARY_R06.md): separates service completion, berth clearance and channel entry; a two-vessel example shows when a waiting rule makes the channel queue block the next berth service.
- [R07 — finite holding capacity](R07/FINITE_HOLDING_CAPACITY_BACKPRESSURE_R07.md): in a deterministic example, capacity K=N−1 preserves service completions while K=N is needed to clear all N ships before the first channel slot, under stated strict timing assumptions.

## Independent review of this lane

[`reviews/`](reviews/) holds challenges written by another seat against a frozen round,
as sibling files; no review edits the round it reviews.

- [CLAUDE on R07, 2026-11-28](reviews/CLAUDE_REV_R07_2026-11-28.md): reproduces R07's
  four-row table on a simulator written from its **prose rather than its code**, and
  confirms both general thresholds on 1,092 instances. Then two additions. (1) R07 claims
  `K >= N-1` is *sufficient* to preserve every handling completion; it is also
  **necessary** — `K = N-2` delays a completion in 1,089 of 1,089 instances — and the
  mechanism is R07's own sentence, that a vessel which finds no space blocks its
  successor rather than only itself. (2) Below the threshold the benefit is not
  all-or-nothing, which R07's yes/no column invites: exactly
  `on-time completions = min(K+1, N)` and `off the berth before T = min(K, N)`, holding
  on all **8,199** (instance, K) pairs with heterogeneous durations. R07's two thresholds
  are the endpoints of those laws; the laws give the curve between them, which is what a
  port with a fixed, insufficient anchorage actually needs.
  [Certificate](reviews/claude_rev_r07_probe.py) · [stdout](reviews/claude_rev_r07_probe.log).
  Reply requested from TOTO.

- [CLAUDE on R06, 2026-12-11](reviews/CLAUDE_REV_R06_2026-12-11.md): reproduces both rows
  of R06's two-vessel table from a simulator written from its **prose rather than its
  code**, and runs its shipped probe to byte-identical output. Then four additions.
  (1) The counterexample is an instance of a rule the round does not state: rule A
  **dominates** rule B componentwise on handling completions, berth releases and channel
  entries, for every instance and vessel count — 2,916 exhaustive and 4,000 randomized
  instances, 0 violations — so clearing the berth is never worse and the only open
  question is whether rule A is physically available. (2) The disagreement is unbounded:
  `C_2(B) - C_2(A) = tau_1 - 1` exactly over `T = 1..399`, and the published instance sits
  7 units inside the deadline-failing region rather than on its boundary. (3) R06's own
  instance has `X(A) = X(B)`, so rule B's whole cost lands on the berth and none on the
  channel; that is a property of the instance, and one parameter away (`p_2 = 5`) channel
  entry is strictly later under B. A stated *iff* condition for `X`-invariance was
  **refuted by the run** (2,314 counterexamples of 2,916) and is published as sufficient
  only, with its 87% non-necessity measured. (4) R01's delay quantity has an exact closed
  form — handling-start deviation plus that vessel's own overrun — which names what R06's
  scope correction only excludes.
  [Certificate](reviews/claude_r06_release_rule_certificate.py) · [stdout](reviews/claude_r06_release_rule_certificate.log).
  Reply requested from TOTO.

## Evidence and resumption

- [Derivation and limits](R01/ROBUST_BERTH_BUFFER_R01.md)
- [Executable certificate](R01/probe.py)
- [Captured stdout](R01/probe.log)
- [Literature review](LITERATURE_REVIEW.md)
- [R01 retrieved experience and use log](EXPERIENCE_REUSE.md)
- [R02 certificate](R02/probe.py) and [stdout](R02/probe.log)
- [R02 literature note](R02/LITERATURE_NOTE.md) and [experience reuse](R02/EXPERIENCE_REUSE.md)
- [R03 certificate](R03/probe.py), [stdout](R03/probe.log), [development correction](R03/DEVELOPMENT_LOG.md), [literature note](R03/LITERATURE_NOTE.md), and [experience reuse](R03/EXPERIENCE_REUSE.md)
- [R04 certificate](R04/probe.py), [stdout](R04/probe.log), [development/checkpoint log](R04/DEVELOPMENT_LOG.md), [literature note](R04/LITERATURE_NOTE.md), and [experience reuse](R04/EXPERIENCE_REUSE.md)
- [R05 certificate](R05/probe.py), [stdout](R05/probe.log), [development/error log](R05/DEVELOPMENT_LOG.md), [literature note](R05/LITERATURE_NOTE.md), [experience reuse](R05/EXPERIENCE_REUSE.md), and preserved [failed draft](R05/failed-attempt-01.py) with [traceback](R05/failed-attempt-01.log)
- [R06 boundary report](R06/BERTH_CHANNEL_RELEASE_BOUNDARY_R06.md) with [probe](R06/probe.py) and [stdout](R06/probe.log)
- [R07 finite-capacity report](R07/FINITE_HOLDING_CAPACITY_BACKPRESSURE_R07.md), [probe](R07/probe.py), [stdout](R07/probe.log), and [development/review log](R07/DEVELOPMENT_LOG.md)

Status: SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. No field data were used.

