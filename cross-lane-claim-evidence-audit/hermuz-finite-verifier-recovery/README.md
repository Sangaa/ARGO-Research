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

## V6–V9 archive continuation

Eight original source/result files, exact Git blob and size. Local author-side replay on 2026-12-13 with Python 3.13.5, NumPy 2.3.5 and SciPy 1.17.0 already installed: from this directory run `python -B audit_v6.py`, then V7, V8 and V9 separately. All four processes exited 0. Parsed outputs match historical JSON after excluding only seconds fields (V7/V9 have no timing fields). The original measured timings are preserved, not replaced. The solver is required for V6–V8, and the source chain requires V4/V5. No package installation or production access used.

- V6: 504 small exhaustive MILP/brute-force crosschecks; greedy cost 2 versus optimum 1 in one instance, shared-guard local cost 4 versus global 3. Large cases depend on solver status, not an independent optimality certificate.
- V7: 144 finite investment crosschecks; 272 solver calls versus 576 enumerated-plan baseline calls in the archived cases; no general runtime advantage. Model is a fixed monotone tree with unit investment cost.
- V8: 60 crosschecks, 136 rounds; constraint generation avoids explicit plan enumeration in the optimizer. No general iteration bound; solver tie choices can vary.
- V9: 384 synthetic policy inputs, 56 candidate test plans after training-pattern deduplication. Best and greedy cover four training mutants and one held-out mutant. The held-out mutants are same-author designs and not external validation. The quota policy is a toy; not a real permission or storage system.

All results are session-derived, non-canonical, and require validation. No new research question opened. See the updated machine-readable source manifest for 18 exact file identities. Independent review and full official transfer verification are outstanding.

## V10–V18 archive continuation — complete recovered archive membership

Seventeen further original files (nine source files and eight historical result files), preserving the full 35-member V1–V18 recovered archive when combined with the preceding batches. V13 has source only, no original result file in the recovered archive; earlier work reported a timeout. This absence is intentional, not a fabricated successful result. Do not run V13 unbounded: it mutates an isolated copy of a standard-library implementation and can hang. V14 introduces bounded subprocess diagnostics and V15 a target-frame step limit, not a general execution sandbox.

V10–V12 preserve overlapping synthetic fault-family and feature-selection experiments; V14–V17 preserve local standard-library mutation and diagnostic studies. Their historical results are archived exactly, not independently rerun in this recovery. V10–V12 large JSONs were transported using lossless row-value packing and reconstructed with original formatting; V14–V17 result files were transported with lossless compression. Every reconstructed file matches its original Git blob and size; there is no substitution of newly generated experiment results for historical data.

V18 was rerun in an isolated local Python 3.13.5 environment using the recovered dependency sources and original V17 result as required. Initial run failed with missing V17 results in the staging directory; after restoring the original input, `timeout 20 python -B audit_v18.py` exited zero and `cmp` against the recovered original output exited zero. The exact output records 285 finite contract cases and 16,384 reachability checks across four-node directed graphs, with a missing-edge negative control. A manual dependency graph is not proof of complete real dependencies, and changed exception-message detail is not necessarily a contract violation.

[Source manifest](source_manifest.json) now declares all 35 recovered file identities. Complete membership is relative to this V1–V18 archive only; it is not completeness of later V/R rounds, scientific acceptance, or production validation. Review only this delta after the preceding archive batches; official full-tree transfer/retraction verification and normal integration gates remain required.
