# F05 — EVIDENCE-NATIVE LOG: ATTACK THE SIMPLEST BASELINE

Status:
`THOTH LOCALLY EXECUTED CRYPTOGRAPHIC TOY MODEL`

## Question

Can a small runtime evidence log make causal reconstruction stronger without turning the application into a giant event-sourcing system?

First baseline:
`HASH-CHAINED APPEND LOG`.

## Event chain

Toy evidence:
`INPUT -> DECISION -> ACTION -> RESULT -> ACK`.

Each row contains:
- sequence number;
- previous row hash;
- canonical event body;
- SHA-256 hash.

This is deliberately simpler than a Merkle transparency log.

## Attacks

### 1. Modify one recorded event without recomputing hashes
Detected:
`HASH FAILURE`.

### 2. Reorder rows
Detected:
`LINK / SEQUENCE FAILURE`.

### 3. Delete a middle row
Detected:
`LINK / SEQUENCE FAILURE`.

### 4. Truncate the tail
Local verification of the truncated chain:
`PASS`.

Verification against a separately retained trusted final head/expected length:
`FAIL`.

### 5. Rewrite an event and recompute the entire following chain
Local verification:
`PASS`.

Verification against the separately retained trusted head:
`FAIL`.

## Correction

A hash chain is NOT magical immutability.

It gives tamper evidence relative to information the attacker cannot rewrite.

Candidate rule:

`CRYPTOGRAPHIC INTERNAL CONSISTENCY != EXTERNAL HISTORY COMMITMENT`.

If the same authority can:
- rewrite all events;
- recompute all hashes;
- replace every checkpoint;

then the new history can be internally consistent.

## External anchoring

A trusted checkpoint outside the mutable log can detect a later rewritten history.

Periodic anchors bound the interval in which undetectable rewriting/truncation may occur.

More advanced transparency logs use Merkle-tree roots and consistency proofs to prove append-only growth relative to previously known tree states.

## Another important correction

`TAMPER EVIDENCE != EVENT TRUTH`.

If a bad sensor recorded the wrong temperature honestly, cryptographic integrity can prove:
"this is what was recorded"

but not:
"the physical temperature was actually correct".

Therefore an evidence-native system needs separate dimensions:
- provenance;
- integrity;
- observation quality;
- authority;
- semantic interpretation;
- causal confidence.

## Privacy hazard

Do not treat hashing sensitive raw evidence as automatic privacy.

Low-entropy values can sometimes be guessed and re-hashed.

Possible future mechanisms:
- minimization;
- detached payloads;
- keyed commitments/HMAC where appropriate;
- salted commitments;
- selective disclosure;
- retention limits.

These introduce key-custody and recoverability questions.

## Simplicity result

For many local applications, full event sourcing may be unnecessary.

A candidate minimal pattern is:

`SMALL SEMANTIC EVENT -> HASH LINK -> PERIODIC TRUSTED CHECKPOINT`

only for actions whose later reconstruction materially matters.

## Boundaries

This toy model does not provide:
- signatures;
- external time attestation;
- key management;
- rollback-resistant secure hardware;
- scalable inclusion proofs;
- production privacy guarantees;
- protection against a compromised recorder that lies at event creation time.
