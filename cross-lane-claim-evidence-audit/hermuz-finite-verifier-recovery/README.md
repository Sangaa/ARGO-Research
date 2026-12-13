# Recovered finite verifier audit — HERMUZ V2 and V3

SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. Archive recovery, not a claim of originality, operational verification, or independent scientific approval. Earlier generic synthetic source and result files are preserved byte for byte. Historical round labels V2/V3 are not asserted to equal later R01–R31 labels. The original private source reference remains in the private provenance record.

## Reproduction

Python 3.13.5, standard library only; in an isolated local container on 2026-12-13:

```sh
python -IB audit_v2.py > v2_rerun.json
cmp audit_v2_results.json v2_rerun.json
python -IB audit_v3.py > v3_rerun.json
cmp audit_v3_results.json v3_rerun.json
```

Both commands completed exit 0, with byte-identical outputs to the recovered records. V2 contrasts mutation adequacy against the separately specified finite oracle, including a missing path guard and duplicated guard. V3 finds minimal jointly disabled AND-guard subsets and cross-checks them by brute-force enumeration of removal subsets. V3 includes 16,384 exhaustive small truth-table cross-checks. Both oracles are self-authored, not independent reviewers. The examples are finite and synthetic; no actual permissions, repository gates or production claims are validated.

## Exact file identities

| File | Bytes | Git blob |
|---|---:|---|
| [audit_v2.py](audit_v2.py) | 2814 | `12216fed9319763f2a01e10781b31ebddd384d78` |
| [audit_v2_results.json](audit_v2_results.json) | 2777 | `f058282cdbac3bf8bee709882c0637c0298735ec` |
| [audit_v3.py](audit_v3.py) | 2648 | `ac8b55b9a4ba9ae25f7fc122f97ea9d75b71039a` |
| [audit_v3_results.json](audit_v3_results.json) | 2570 | `b090aaf88214f70f3da8263e23240a21ec3f2ae2` |

Recovered file hashes were checked against the mounted archive and the four-file recovery payload. Full-tree transfer/retraction verification and independent review are required before integration. No private links, private raw transcripts, project material or secrets are included. Remaining journey assets are not claimed recovered.

## V1, V4 and V5 archive continuation

These three previously recovered rounds preserve the six original files exactly. V1 replay matched original stdout byte-for-byte; V4/V5 parsed JSON matched after excluding only historical timing fields named seconds. Commands from this directory: `python -B witness.py`, `python -B audit_v4.py`, `python -B audit_v5.py`. V4 depends on the V3 source fingerprint; V5 imports V4. The already-reviewed V2/V3 files are unchanged. See [source_manifest.json](source_manifest.json) for exact blob/size records for all ten files.

V1 checks 32 finite cases and five single-predicate removal mutants; it cannot establish completeness of the intended specification. V4 compares monotone AND/OR cut enumeration against brute force in 40 configurations. V5 compares a single inclusion-minimal witness query with explicit cuts in 320 configurations; it is not a minimum-cardinality algorithm. On the synthetic 256-guard example it uses 257 predicate evaluations for one witness, not enumeration of all 2^128 minimal sets. These are author-designed bounded checks, not a general CPU-time guarantee or production validation. Historical timings remain intact. Independent review and full official transfer verification remain pending. No new research claim or canonical promotion.
