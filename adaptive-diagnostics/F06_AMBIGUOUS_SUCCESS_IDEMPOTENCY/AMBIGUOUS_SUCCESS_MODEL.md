# F06 — AMBIGUOUS SUCCESS, IDEMPOTENCY, AND DURABLE INTENT

Status:
`SOURCE SUPPORTED + THOTH LOCALLY EXECUTED DISTRIBUTED-STATE TOY MODEL`

## Core question

When the client does not receive a response, what does "retry safely" actually require?

## Ambiguity

A timeout/connection failure can be compatible with at least:

1. request never reached server;
2. server began work but did not commit;
3. server committed effect but response was lost;
4. response reached an intermediary but not the client.

Therefore:

`NO RESPONSE != NO EFFECT`.

## Experiment 1 — naive retry after lost response

Operation:
increment server value by 1.

First request applies effect.
Response is declared lost.
Client retries naively.

Result:
`SERVER VALUE = 2`.

One business intent produced two effects.

## Experiment 2 — stable mutation identity + server dedup

Mutation id:
`M-001`.

First request applies effect and stores result under M-001.
Response is declared lost.
Retry uses the same key and identical parameters.

Result:
`SERVER VALUE = 1`.

Retry receives the stored result.

## Experiment 3 — same identity, different parameters

Same key:
`M-001`.

Different delta.

Result:
`IDEMPOTENCY_KEY_PARAM_MISMATCH`.

This matters because identity without request-semantic binding can hide accidental key reuse.

## Experiment 4 — dedup retention expires

Delete the server dedup record.
Late retry reuses M-001.

Result:
`SERVER VALUE = 2`.

Therefore:

`IDEMPOTENCY PROTECTION HAS A RETENTION / DURABILITY ASSUMPTION`.

It is not an eternal property of the request string.

## Durable outbox crash-window model

Local transaction atomically records:
- user/business intent;
- pending outbox row;
- stable mutation id.

Then four crash windows are tested.

### Before local commit
No durable intent.
No server effect.

### After local commit, before send
Outbox survives.
Restart sends M-001.
One effect.
Local ACK recorded.

### After server commit, before response
Server effect exists.
Outbox remains pending.
Restart retries M-001.
Server replays prior result.
One effect.
Local ACK recorded.

### After response, before local ACK
Client has not durably remembered acknowledgement.
Restart retries M-001.
Server replays.
One effect.
Local ACK recorded.

## Stronger model

A useful bounded chain is:

`DURABLE LOCAL INTENT`
→ `STABLE BUSINESS MUTATION ID`
→ `RETRYABLE DELIVERY`
→ `SERVER-SIDE DEDUP / IDEMPOTENT APPLICATION`
→ `ACKNOWLEDGEMENT`
→ `LOCAL RECONCILIATION`.

Each arrow is a separate guarantee.

## What "exactly once" hides

The toy result is NOT an exactly-once theorem.

One-effect recovery depends on assumptions including:
- local intent/outbox atomicity;
- stable mutation identity;
- same semantic parameters on retry;
- server dedup durability;
- dedup retention covering the retry horizon;
- no second independent identity for the same human intent.

Candidate wording:

`EFFECT-ONCE WITHIN DECLARED IDENTITY + RETENTION + DURABILITY BOUNDARIES`

is more honest than:
`EXACTLY ONCE`.

## Diagnostic implication

If an operation is still pending locally after a timeout, the system should not label it simply:
`FAILED`.

Possible states include:
- NOT_SENT;
- SENT_EFFECT_UNKNOWN;
- REMOTE_EFFECT_CONFIRMED;
- REMOTE_EFFECT_REPLAY_CONFIRMED;
- PARAMETER_IDENTITY_CONFLICT;
- RETRY_SAFETY_EXPIRED / UNKNOWN.

## Recovery implication

Recovery decisions depend on the causal uncertainty.

`UNKNOWN REMOTE EFFECT + NON-IDEMPOTENT RETRY`
is a different class from:
`UNKNOWN REMOTE EFFECT + STABLE SERVER-DEDUP IDENTITY`.

## Boundary

The server is an in-memory simulator.

This does not establish:
- real network behavior;
- cross-region durability;
- server transaction isolation;
- durable dedup under server crash;
- payment semantics;
- infinite dedup retention;
- real backend correctness.
