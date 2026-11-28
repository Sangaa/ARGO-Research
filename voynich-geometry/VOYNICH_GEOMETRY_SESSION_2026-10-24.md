# Voynich geometric-pattern exploration — session record

Date: 2026-10-24  
Status: SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
Repository baseline: `main@2fd50eff7d4a3de28d530815bb189cb37b502c9a`  
Authority: user-authorized **research documentation only**; no claim of canonical ARGO scientific knowledge, project admission, workflow alteration, or production verification.

## Research question
User proposed a blind geometrical interpretation of the Voynich manuscript: remove conventional labels such as plant, root, anatomy, star map, then test whether geometry, connectivity, directions, symmetry, and motifs reveal recurring mathematical grammar. User also supplied a personally certain cosmological/reproductive hypothesis about beings propagated via growth from earth, and drew attention to eight and paired patterns. These are explicitly **user-proposed hypotheses**, not independently verified historical, biological, religious, or manuscript facts. The hypothesis must not govern pattern extraction or decide outcomes.

## Observational scope and honesty
Previous conversation surveyed **reported descriptions and visual examples**, not every folio via reproducible image analysis. No full-manscript CV extraction, per-pixel measurements, verified arrow system, formal cipher solution, or blinded cross-document comparison was performed. Earlier statements such as 'all shapes reviewed' or 'discovered' should be downgraded to *provisional descriptive exploration*. Direct image-download/measurement attempts had reported failures. Image crops and source file fingerprints remain unavailable. No statements on actual proportions, exact rotations or icon semantics are warranted.

## Folios / leads (secondary descriptions, not yet image-validated)
- `f67v2`: orthogonal/diagonal radial composition, possible 8 direction groupings; direction of writing versus flow should not be conflated.
- `f68r3`, `f68v2`: described alternating sectors, 8-group arrangements; some star counts summarized below.
- `f68v1`: a 16-number sequence attributed to a secondary description; source discrepancy requires original inspection.
- `f68v3`: eight spiraling text bands claimed in later correction; earlier six-arm characterization withdrawn pending source verification.
- `f69r`: reported ring/sector counts (45,16,22,6,8,4); none counted anew from archival pixels.
- `f75v`: secondary reference to ten *pairs of labels*, **not** ten pairs of persons.
- `f78v` / `f81r` and `f76v` / `f83r`: descriptions of physical fold continuity; confirm physical/quire topology from original codicology before graph extraction.
- `f82r`: motif candidate two endpoints sharing intermediate element; undirected edges only in absence of explicit directional cues.
- `f89v2`: 12 small illustrations reported as rows of 5,3,4; secondary motif candidates 50→f10v, 54→f48v, 56→f24r, 61→f48r. The four matches are **not** 4 independently proven identity matches.
- `f87v`: report of partial copying of an image across sides, yet to establish pixel-level equivalence.

## Executable numeric recheck (2026-10-24)
Definition of lag-1 circular autocorrelation of finite sequence `x`:
`rho1 = sum_i((x_i-mean)*(x_(i+1 mod n)-mean)) / sum_i((x_i-mean)^2)`.
This is *not* inference of an underlying rotation without measuring the drawing.

1. Claimed f68v1 16-sector values:
`[4,4,4,3,4,4,5,6,6,6,7,7,6,5,5,5]`
Computed sum = **81**, not the secondary source's alleged **66**. Computed `rho1=0.808955223880597`.
**OPEN SOURCE CONFLICT**: transcription or source partition may be wrong. Do not assert 81 is the folio's true star count.
2. Claimed f68v2 eight-sector values:
`[9,1,8,1,9,1,9,1]`. Sum = **39**; `rho1=-0.9937952430196484`. This confirms pronounced alternating high/low values **conditional on transcription**.
3. These measures are descriptive, highly small-sample, affected by selection bias and artistic conventions. The close-to -1 coefficient is expected from alternation. It is **not** statistical evidence of reproduction, paired sex, eight biological groups, or hidden mathematics.

### Reproduction (pure Python 3, no package needed)
```python
def circular_lag1(x):
    mu = sum(x) / len(x)
    d = [v-mu for v in x]
    return sum(d[i]*d[(i+1)%len(d)] for i in range(len(d))) / sum(t*t for t in d)
a=[4,4,4,3,4,4,5,6,6,6,7,7,6,5,5,5]
b=[9,1,8,1,9,1,9,1]
print(sum(a),circular_lag1(a)) # 81, 0.808955223880597
print(sum(b),circular_lag1(b)) # 39, -0.9937952430196484
```

## Research expansion: paired motif vs directional flow
A graph `A--C--B` has 3 vertices and 2 edges, with degree sequence `[2,1,1]`. It can represent an undirected shared connection. The following competing interpretations are **not distinguishable by topology alone**:
- pair feeds central node; central node feeds pair;
- static symmetrical ornament;
- common basin, pipe, or vessel connection;
- biological paired-organ association.
One must test arrowheads, occlusion, gradients, boundary transitions, and sequence correlations **before** assigning directed edges. Similarly, 8 angular compartments in astronomy can arise from conventional compass/astronomy iconography, not an eight-pair reproductive code.

## Pre-registered next experiment
1. Acquire named folios from Beinecke primary digital catalog, recording image URLs/identifiers, rights, resolution, page-side and checksums. Do not relabel downloaded crops silently.
2. Validate folio-specific source counts manually with two independent raters (especially f68v1 discrepancy), preserving disagreements.
3. Blind segment of outlines/curves and nodes from plant, stellar, bathing and pharmacy sections.
4. Predefine topology descriptors (degree histogram, branch order, number of connected components/cycles) and geometry (angular dispersion, bilateral symmetry score, scale-invariant curvature).
5. Pair candidate positive controls (`f87v` vs reverse; `f89v2` references) with randomly sampled same-section negatives.
6. Add historical contemporary herbal/astronomical/medical manuscript controls; apply same extraction pipeline.
7. Reserve held-out folios; evaluate match-rate lift over controls, confidence intervals, and false discovery correction. Only then test a cross-section shared grammar.
8. Keep interpretation, biological taxonomy, and historical hypotheses separate from extraction. A motif match never validates organisms propagated through soil.

## Sources for future independent check
- Beinecke Library, Yale, manuscript **MS 408**, official Voynich manuscript collection: https://collections.library.yale.edu/catalog/2002046
- René Zandbergen, Voynich manuscript illustrated folio/transcription resources: https://www.voynich.nu/
- Historical secondary observational notes attributed to Jorge Stolfi: locate and inspect specific pages before treating any numeric transcription as authoritative.

## Experience / failure ledger
- Positive: user identified a genuine analysis confound, semantic labeling before neutral geometry. Blind representation is appropriate test design.
- Positive: repeatable arithmetic recheck exposed secondary-source claim discrepancy (81 vs 66).
- Failure: image download/runtime access not established for claimed pixel-level validation; no pixels were processed.
- Failure: some earlier assistant claims sounded like original full-image inspection or systematic analysis when only descriptions/examples were available; explicitly downgraded.
- Correction: spiral grouping `f68v3` six versus eight changed in discussion; unresolved until primary image inspection.
- Pitfall: counting only 8s and pairs after hypothesis exposure biases discovery; independent controls are required.
- Memory delta: PRESENT, reference to this bounded record only; no learning or canonical promotion.
- Current status: RESEARCH NOTE PRESERVED ON NON-MAIN BRANCH, REVIEW REQUIRED. No automatic scientific admission or merge.

## Session closure
Authorized: document and continue preliminary geometric analysis.
Done: rechecked arithmetic and derived graph non-identifiability test; documented open hypotheses, failures and reproducibility plan.
Holds: source validation, raw images, controls, error bars, independent reviewer.
Legal next: optional review of this draft; separate future authorization for heavy acquisition/experiment if needed.
Human action required: NONE to preserve this candidate.
