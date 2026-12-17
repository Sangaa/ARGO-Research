# HERMUZ — bounded fallback reservation: two recovered experiments

SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. Source-only archival candidate, not a newly established research result. Two generic synthetic experiments recovered from HERMUZ's earlier journey; historical round labels V24 and V27 are preserved and are not asserted to be identical to the later R01–R31 inventory. The source bodies are transcriptions, not verified byte-identical original local files. No private channel links, private data, operational identifiers, or project source are included.

## V24: reserve an authorized fallback before retry

Under deterministic integer budget B, known feasible fallback cost L, fixed per-attempt cost R including overhead, and stable authorization, permit a preferred attempt only when the fallback still fits. The invariant t+L<=B holds whenever L<=B initially. The model contrasts the no-reserve baseline and the no-authorization mutant. It counts unauthorized successful attempts, not all unauthorized attempts. It does not model changing permissions, state destruction, unpredictable latency, or external effects. Reserving a fallback can miss feasible preferred successes.

[Recovered source](hermuz_v24_fallback.js) · [Reproduced output](hermuz_v24_output.json). Execute using Node.js (`node hermuz_v24_fallback.js`); current reproduction used a JavaScript tool isolate evaluating the identical function body, not Node. 6912 bounded cases, no fallback misses where initially feasible; 395 baseline misses; 1093 unauthorized successes in the mutant. No proof beyond the stated invariant/model.

## V27: two upper-bound certificates, at least one sound

Given true fallback cost f, independent sound global bound H, two reported bounds a,b<=H and at least one >=f, max(a,b) is safe; min(a,b) may underestimate. The rule is to explore only if remaining budget covers the chosen bound. This is elementary max/order reasoning, not a novelty claim. The counterexample outside the contract deliberately allows both certificates to underestimate; the safeguard then fails. No measurement or verification costs are included, and independence of real certificates is not established.

[Recovered source](hermuz_v27_certificates.py) · [Reproduced output](hermuz_v27_output.txt). Current isolated local run with Python 3.13.5 returned exit 0, 4914 cases; fixed H allowed 2898 explorations, max allowed 3613 without losses, min allowed 4549 with 282 losses. Command: `python -I hermuz_v27_certificates.py`. This is a finite synthetic comparison, not a statistical or production result.

## Provenance and integration

Recovered generic source bodies from earlier records, with an executable wrapper for V24 and trailing newline for V27. Original local files and other journey rounds remain outside this deposit. Exact branch blob identities and reproduction outputs should be checked before integration; full-tree transfer/retraction verification and independent review remain pending. See the existing [F07 model](BOUNDED_SELF_REPAIR_MODEL.md) for authority, reversibility and scope constraints. No production deployment or canonical promotion. No additional research debt created.
