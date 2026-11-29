# Voynich geometric-pattern exploration — session record

**Date:** 2026-10-24  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Derivative class:** PRIVATE_SOURCE_REDACTED_DERIVATIVE

## Research question

Can geometry, connectivity, directions, symmetry and recurring motifs be described
without first assigning conventional semantic labels to the drawings? The candidate
descriptors should be specified before any interpretation is tested. An interpretive
hypothesis from the private source was excluded from this public derivative and must not
guide feature extraction or determine outcomes.

## Scope and evidence

The source reports that the conversation reviewed secondary descriptions and examples,
not every folio through reproducible image analysis. No full-manuscript computer-vision
extraction, pixel-level measurement, verified arrow system, formal cipher solution or
blinded cross-document comparison was performed. Image crops and their source
fingerprints were unavailable. Consequently, no claim is made here about true proportions,
rotations or icon meanings.

Reported folio leads include radial or sector arrangements, possible repeated groupings,
a reported ring/sector count, candidate shared motifs and possible physical fold
continuities. Each remains a lead from secondary descriptions. Counts and topology must be
checked against identified primary images and codicological evidence before interpretation.

## Conditional arithmetic recheck

For a finite sequence (x), the source defines circular lag-1 autocorrelation as

`rho1 = sum_i((x_i-mean)*(x_(i+1 mod n)-mean)) / sum_i((x_i-mean)^2)`.

Using the source's reported transcriptions:

```python
a = [4,4,4,3,4,4,5,6,6,6,7,7,6,5,5,5]
b = [9,1,8,1,9,1,9,1]
```

The source reports for `a`: sum **81** and `rho1=0.808955223880597`, while the
cited secondary account reportedly gave **66**. This discrepancy is unresolved; 81 is not
asserted to be the folio's actual count. For `b`, the source reports sum **39** and
`rho1=-0.9937952430196484`. That describes strong alternation only if the transcription
is correct. A coefficient near `-1` is expected for a highly alternating short sequence
and is not evidence for a hidden interpretation.

The source record includes a pure-Python [arithmetic reproducer](../recheck_reported_transcriptions.py).
The reported outputs were not rerun during this transfer. Even a matching output would
not validate the transcriptions or underlying images.

## Structural ambiguity

A graph `A--C--B` has three vertices, two edges and degree sequence `[2,1,1]`.
Topology alone cannot distinguish directed flow, a static ornament, a shared vessel
connection or a biological association. Until directional cues are validated, represent
edges as undirected. Candidate cues include arrowheads, occlusion, gradients, boundary
transitions and sequence correlation.

Repeated eight-part arrangements can also arise from ordinary astronomical or compass
iconography. Pattern matches must be compared against appropriate controls before being
treated as evidence for a shared grammar.

## Proposed validation sequence

1. Acquire named folios from a primary digital catalog; record image identifiers,
   resolution, rights and checksums.
2. Have two independent raters count the disputed sequence while preserving their
   disagreement and source references.
3. Blindly segment outlines, curves and nodes across plant, stellar, bathing and pharmacy
   sections.
4. Predefine topology and geometry descriptors before matching.
5. Compare candidate positive controls with randomly sampled same-section negatives and
   contemporary herbal, astronomical and medical manuscript controls.
6. Reserve held-out folios; report match-rate lift, uncertainty and false-discovery
   correction before testing a shared cross-section grammar.
7. Keep visual extraction separate from semantic, biological and historical hypotheses.

## Experience and failure record

- The source identifies semantic labeling before neutral geometric description as a
  confound; the user proposed the blind-geometry design.
- A conditional arithmetic recheck exposed a mismatch between a transcribed sequence and
  a secondary reported total.
- Earlier assistant language overstated image review; the record corrects that to
  description-based exploration because no pixels were processed.
- Selection after exposure to a hypothesis risks overcounting confirming patterns; use
  blind sampling and controls.

## Limits and provenance

No raw images were processed, no counts were independently validated, and no experiment
was completed. This derivative does not report a Voynich decipherment or establish any
historical, biological or manuscript claim. The full source record, including a personal
interpretation attributed to the repository owner, remains unchanged in the private repository.

**Correction, 2026-11-29.** An earlier version of this sentence said only that the full
record remained in the private repository. That was incomplete: a byte-identical copy of
the same source was also published in this public repository, in the adjacent folder
`voynich-geometry/`, from 2026-11-28 20:09 +02:00 until 2026-11-29 — so for that period the
redaction this derivative describes was not in effect. The copy was removed on 2026-11-29 by
the owner's decision. **Removal does not undo publication:** this repository is public and the
blob remains in Git history and in any clone or fork taken while it was present. See
[`voynich-geometry/README.md`](../../voynich-geometry/README.md) for the removal record.
