# F06 SOURCE PROVENANCE

External source reviewed:

Stripe API reference — Idempotent requests.

Relevant documented behavior:
- an idempotency key allows safe retries of create/update requests without performing the same operation twice within the service's idempotency behavior;
- the first endpoint result is stored for the key once execution begins;
- retries with the same key return the stored result;
- parameters are compared to prevent reuse with different request semantics;
- keys may be removed after a retention period, after which reuse can create a new request.

THOTH experiment:
- naive retry;
- stable-key retry;
- parameter mismatch;
- dedup pruning;
- local intent/outbox crash windows.

Evidence class:
`SOURCE SUPPORTED + THOTH LOCALLY EXECUTED TOY MODEL`.

No real external-system verification is claimed.
