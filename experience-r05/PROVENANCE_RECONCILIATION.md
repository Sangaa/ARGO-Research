# R05 archive verification and provenance reconciliation (2026-12-18)

Source archive: `argo_experience_r05.zip`, SHA-256 `5b61f9efead30b0af638e83dfe19f0e16d5bbd05bf97eb4c40160fc7e498b11b`.

Fresh local extraction result:
- `sha256sum -c SHA256SUMS`: 23/23 payload entries OK.
- Archive contains 23 payload files plus the SHA256SUMS manifest (24 regular files total).
- `git hash-object runtime.py`: `45aae51bdfc0779f309e1cffacc80ddb1919aa07`.
- `git hash-object HANDOFF.md`: `19aa96482b7f98072831297f117073be09c7a437`.
- `git hash-object witness/thoth_full_search_witness/tools/search.py`: `6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a`.

Provenance decision:
- The archive's actual runtime.py identity is 45aae51b..., not 7aa8bc08... as stated in HANDOFF.md. This is a confirmed mismatch between the archived bytes and the handoff pin.
- The archive's full search.py identity is 6aa4603c...; it does not contain the separately claimed helper 74b84edc...
- Preserve the source archive and HANDOFF unchanged. Do not silently replace pins. The 7aa8bc08 and 74b84edc identities must be treated as external/unresolved artifacts unless their original source and byte identity are independently located.

Transport boundary:
- PR #532 currently contains 9 of the 23 payload files, plus SHA256SUMS. It does NOT yet contain the runtime or the other 13 payloads.
- Local manifest success is not GitHub readback verification. Full transport acceptance requires all 23 payload files fetched from the PR head, SHA-256 compared against this unchanged manifest, and Git blob identities recomputed for the pinned source files.
- No runtime tests rerun here. No changes to recovery PR #425. No merge.

This note records source provenance and acceptance criteria; it is not a claim that R05 is fully deposited or integrated.
