# Authorization recovery R10–R12
Recovered original synthetic experiments from cumulative R31 conversation bundle, with byte identity checked using Git blobs after remote upload. Not production authorization, accepted science or canonical knowledge. All keys and claims are fixtures.
 
## Reproduce
cd tools/authorization_recovery
python -m unittest hermuz_r10 hermuz_r11 hermuz_r12 -v

Local rerun 2026-12-13: R10 8 tests; R11 6 tests; R12 4 tests; 18/18 in 7.276s, exit 0. R11 concurrency 20 rounds of 8 contenders; R12 four forced process exit stages and eight concurrent worker processes. Original historical logs reported 8/8 in 0.001s, 6/6 in 0.437s, 4/4 in 4.089s respectively; these timings are historical, not new measurements.

## SHA256
- hermuz_r10.py: 587eaa256d22c5fe754919a49e2c8bf39e7c8b2904db52a32bdd988f943a2457
- hermuz_r11.py: 0780d51b48c3adc2c73628769d0218e0d0763f9dd47dd000582677eaa7d4cab9
- hermuz_r12.py: a2da1cc5791cc109fac88f83f782de8ea63349a92ce4c95de576c214080bc131

R11 depends on R10; R12 standalone. Tests embedded. R10 verifies signed context, expiry and supplied revocation set; no live authority proof. R11 reserves once locally, but authorization and reservation are not a single live authority transaction. R12 has transactional local effect only, not exactly-once external execution. Later rounds address these gaps. Exact-head independent review and repository checks pending; no claim of complete corpus or deployment. R13–R29 next, R01–R09 originals unrecovered in this batch. R30–R31 separate PR #274.
