# F05 SOURCE PROVENANCE

Primary external sources reviewed:

1. RFC 9162 / RFC 6962 lineage — Certificate Transparency.
   Relevant concept:
   Merkle consistency proofs demonstrate append-only growth relative to a previously known tree state.

2. Transparency-log engineering references.
   Relevant concept:
   inclusion/consistency proofs bind a later log state to an earlier commitment.

THOTH experiment:
- first-principles SHA-256 hash chain;
- mutation;
- reorder;
- middle deletion;
- tail truncation;
- full rewrite + rehash;
- verification with and without a separately retained trusted head.

Evidence class:
`SOURCE SUPPORTED + THOTH LOCALLY EXECUTED TOY MODEL`.

The model is intentionally not represented as a production secure-audit design.
