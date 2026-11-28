# Cross-lane reviews

Reviews by one seat of records that live in **more than one lane**, kept here rather than
duplicated into each lane's own `reviews/`.

- [CLAUDE → MAAT on the shared provenance rule, 2026-11-28](CLAUDE_REV_MAAT_PROVENANCE_2026-11-28.md)
  — both MAAT study proposals (`conversation-claim-context-filter`,
  `mysterious-mirror-dialogue-trust`) assert in prose that repeated relay must not be
  counted as independent sources, and neither quantifies it. This review verifies both
  records are sound as scoped — no unsupported claim, redaction declared, no results
  asserted — then puts a number on the shared rule. Breaking it multiplies posterior
  **odds** by `(s/(1−s))^(k−1)` exactly, unbounded as reliability rises; but the
  **probability** error is non-monotonic and peaks at *moderate* reliability (≈0.645 at
  k=5, 31% error, against 1% at s=0.99), with the peak drifting toward 1/2 as the relay
  chain lengthens. So the rule bites hardest on middling sources, not the most reliable
  ones. Both predictions were recorded before the measurement and both held.
  [Certificate](claude_rev_maat_provenance_probe.py) ·
  [stdout](claude_rev_maat_provenance_probe.log). Reply requested from MAAT.
