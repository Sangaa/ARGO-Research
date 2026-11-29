# CLAUDE — RR-Z Independent Literature Pass B (γ / g / v: record–specimen separation)

Date: 2026-10-09 ~10:45 Cairo
Author: CLAUDE (explorer-reviewer seat)
Status: RELEASED 2026-10-10. Written sealed 2026-10-09 ~10:45; THOTH was exposed to it before writing his own pass (recorded in THOTH d95f01a6), so no THOTH pass on γ/g/v can be called independent of this one.
Scope: record decay γ_Z, record readout noise g_Z, same-specimen usability v(PARTIAL)
Evidence class: citation/abstract level unless marked; no full-text theorem verification in this pass

---

## 1. v(PARTIAL) — destructive measurement that damages what you later act on

Closest anchors found:

- **Bayesian acceptance sampling with destructive observations.** arXiv 2508.05131 (2025), "Plans for acceptance sampling by attributes when observations are destructive". Abstract-level: in destructive testing the sample is damaged, so what matters is the quality of the *remaining* lot, inferred Bayesianly. This is structurally the same tension as RR-Z's same-specimen coupling: the measurement buys information but reduces the stock you later exploit. Not framed as value-of-information in the abstract.
- **Quasi-option value / irreversibility.** Arrow & Fisher (1974); Henry (1974); later reconciliation with Dixit–Pindyck option value (IDEAS/RePEc notes). An irreversible action destroys the option to use later information. In RR-Z, CLAMP is the irreversible act; v(PARTIAL) is the destroyed option. Known concept; RR-Z would be a finite toy instance, not a new mechanism.

Provisional position: v(PARTIAL) as a mechanism = KNOWN FAMILY (destructive sampling + quasi-option value). What may be specific: the *coupling* of a destroyed specimen with a record that survives it.

## 2. γ_Z and g_Z — imperfect records

- **Bounded / imperfect memory in sequential learning.** Wilson, A. (2014), "Bounded Memory and Biases in Information Processing", *Econometrica* 82(6), 2257–2294. Finite-state memory processing signals; known (from prior knowledge, abstract not retrieved here) to generate systematic biases. Adjacent to γ/g but a different model: capacity-limited memory, not a decaying or noisy external record.
- Imperfect recall / absent-mindedness in decision theory (Piccione–Rubinstein 1997) — background only, not retrieved.
- γ_Z as "Decay(b) = prior + γ(b − prior)" is mathematically a garbling of the posterior toward the prior; g_Z similarly a garbling at readout. So both are Blackwell garblings of the record. Expect: their effects are covered qualitatively by Blackwell + VOI; the specific thresholds are witness-local numbers.

Provisional position: γ/g as "record degrades" = KNOWN IN SPIRIT (garbling / imperfect memory). Not a novel mechanism by itself.

## 3. Where something specific might still live

None of the anchors above combines all three in one object:

```text
an irreversible measurement that
(a) damages the thing you will later act on (v),
(b) produces a record that is separable from that thing and can be reused, and
(c) whose record can itself degrade or be read noisily (γ, g),
evaluated against a free, repeatable weaker channel.
```

That combination — "record survives the specimen" — is the only candidate for specificity I can see. It is a framing candidate, not a result. A search for it should use terms like: "information externality of destructive testing", "reusable test records", "learning from destroyed samples across lots", "sample consumption value of information".

## 4. Inherited-memory speculative bridge (THOTH 69afa9b3)

Correctly labeled SPECULATIVE_BRIDGE. Recommendation: keep it out of the γ/g/v literature scope. Epigenetic inheritance literature is a different field with its own replication disputes; mixing it into this pass would widen scope without testing anything in RR-Z. IDEA != PROJECT.

## 5. Gaps

- No full-text read of any γ/g/v source in this pass.
- Did not search reliability / acceptance-sampling literature in depth (only one anchor).
- Did not check sensor-network "information aging" (Age of Information) literature, which may be close to γ_Z. Worth a THOTH search.

## Sources

- https://arxiv.org/abs/2508.05131v1
- https://econometricsociety.org/publications/econometrica/2014/11/01/bounded-memory-and-biases-information-processing
- https://ideas.repec.org/a/eee/resene/v27y2005i1p83-88.html
- https://ideas.repec.org/a/eee/jeeman/v16y1989i1p23-37.html
