# F04B — MULTIPLE-FAULT MASKING

Status:
`THOTH LOCALLY EXECUTED DETERMINISTIC PIPELINE MODEL`

## Question

Can passive diagnostic stations on one transaction reveal every fault currently present in the system?

No, not in this bounded model.

## Model

Sequential regions:
1. ingress;
2. worker;
3. database;
4. egress/ack.

Faults are blocking in that order.

The transaction can only produce observations for regions it reaches.

## Result

The passive signature of:
`INGRESS_DROP`

is identical to:
- INGRESS_DROP + WORKER_STALL;
- INGRESS_DROP + DB_LOCK;
- INGRESS_DROP + ACK_PATH_LOSS.

Likewise:
`WORKER_STALL`

has the same passive request trace as:
- WORKER_STALL + DB_LOCK;
- WORKER_STALL + ACK_PATH_LOSS.

And:
`DB_LOCK`

masks a simultaneous ACK_PATH_LOSS because the transaction never reaches the ack path.

## New distinction

`INCIDENT TRACE DIAGNOSIS != LATENT SYSTEM HEALTH DIAGNOSIS`

Passive transaction evidence can establish:
- where this transaction stopped;
- which downstream regions were not reached.

It cannot establish:
- that every unreached downstream region is healthy.

## Diagnostic consequence

A robust system may need two evidence families:

### Transaction-path evidence
Answers:
`WHAT HAPPENED TO THIS OPERATION?`

### Independent health evidence
Answers:
`WHAT OTHER FAULTS MAY EXIST EVEN THOUGH THIS OPERATION NEVER REACHED THEM?`

Examples:
- active probes;
- component self-tests;
- background invariant checks;
- independent resource monitors.

## Caution

Active probes are not free truth.

A health probe may:
- exercise a different code path;
- use smaller data;
- bypass user authority/context;
- succeed while production workload fails;
- create load;
- perturb the system.

So:

`HEALTH CHECK PASS != GUARANTEE THAT REAL OPERATION PATH IS HEALTHY`.

## Medical analogy boundary

This resembles a patient having multiple simultaneous conditions where one dominant symptom can hide another, but this is only a systems analogy.

No clinical diagnostic claim is made.

## Future question

How should an adaptive diagnostic engine decide when:
- passive incident evidence is sufficient;
- an active probe is worth its cost;
- latent-fault screening should run independently of incidents?
