# Voynich geometric-pattern exploration

**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. This is a preserved research-session record, not a finding, exegesis, historical conclusion, or peer-reviewed paper.

## Provenance and transfer

The source is `Research/Explorations/Voynich/VOYNICH_GEOMETRY_SESSION_2026-10-24.md` at ARGO-KOP commit `1d26eff47733acdb60dc980d13f0183d58c89a39`. Its original blob is preserved byte-for-byte as [the session record](VOYNICH_GEOMETRY_SESSION_2026-10-24.md); the source remains in ARGO-KOP. See [the transfer manifest](source_manifest.json). This transfer does not promote or independently validate the underlying research.

## What the record supports

- The copied note reports earlier conversation-level visual descriptions and labels them as unverified leads.
- The exact-arithmetic certificate recomputes sums, circular lag-1 correlations and the degree sequence of a stated three-node path **conditional on the transcribed inputs**.
- The source note itself records failures, corrections, alternative explanations, selection-bias risks and a preregistered plan for future image-based work.

## What remains unresolved

No primary folio image or crop was available to this reproduction, and no pixel measurement, count verification, folio identity check, blinded comparison, historical interpretation, cipher solution, biological claim or independent peer review was performed. In particular, the 16-entry f68v1 transcription sums to 81 while the cited secondary account allegedly says 66. Neither value is established as the correct count. The f68v2 result is also conditional on its transcription. Graph topology alone does not determine direction or semantic meaning.

The user-proposed cosmological/reproductive interpretation remains explicitly attributed to the user and must not guide neutral feature extraction. It is not adopted as a result.

## Reproduce the bounded arithmetic

Run from this directory with Python 3 in isolated mode:

```sh
python3 -I reproduce_transcribed_summary.py
```

The recorded stdout is [reproduce_transcribed_summary.log](reproduce_transcribed_summary.log). The script uses only the Python standard library and checks exact rational values. This verifies the arithmetic implementation against the stated lists; it does not verify that those lists match manuscript imagery.

## Next research step

If the work resumes, first obtain primary, identified folio images and record their identifiers and checksums. Have two independent raters resolve the f68v1 source conflict before defining any image-derived counts. Keep extraction blind to semantic hypotheses, preserve disagreements, and compare prespecified features against same-section and historical controls before considering interpretation.
