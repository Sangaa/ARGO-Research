# F07 — BOUNDED SELF-REPAIR: DIAGNOSIS IS NOT AUTHORITY

Status:
`SOURCE INFORMED + THOTH LOCALLY EXECUTED POLICY TOY MODEL`

## Question

When should a self-diagnostic system be allowed to repair itself?

## First correction

Two independent questions exist:

1. `WHAT FAILURE STATES ARE STILL PLAUSIBLE?`
2. `WHAT ACTIONS ARE SAFE AND AUTHORIZED UNDER THOSE STATES?`

Therefore:

`DIAGNOSTIC CERTAINTY != ACTION AUTHORITY`.

And:

`AMBIGUITY != AUTOMATIC INACTION`.

If one bounded reversible action is safe for every remaining candidate, a mitigation can be justified without unique root-cause identification.

## Toy policy dimensions

A repair is described by:
- authority;
- reversibility;
- reconstructibility;
- the candidate states under which it is safe;
- idempotency requirement where relevant.

## Scenario 1 — ambiguous but common-safe mitigation

Candidates:
- DNS_STALE;
- SOCKET_STALE.

Action:
`REOPEN_CONNECTION`.

Declared properties:
- authorized;
- reversible;
- safe for both candidates.

Result:
`ALLOW_BOUNDED`.

Unique root cause was not required.

## Scenario 2 — ambiguous remote effect + unsafe retry

Candidates:
- REQUEST_NOT_SENT;
- REMOTE_EFFECT_APPLIED.

Action:
`RETRY_NONIDEMPOTENT`.

Result:
`BLOCK`.

Reasons:
- not safe for all candidates;
- idempotency not established;
- irreversible/non-reconstructible effect boundary.

This directly connects F06 ambiguous-success research to self-repair.

## Scenario 3 — identified reconstructible local fault

Candidate:
`CACHE_INDEX_CORRUPT`.

Action:
`REBUILD_CACHE_INDEX`.

Result:
`ALLOW_BOUNDED`.

## Scenario 4 — identified fault, destructive repair

Candidate:
`CACHE_ONLY_CORRUPT`.

Action:
`DESTRUCTIVE_DB_RESET`.

Even though the diagnostic class is unique, the declared repair is irreversible and non-reconstructible.

Result:
`BLOCK`.

The name "cache" is not accepted as proof of disposability.

## Scenario 5 — technically possible but unauthorized

Candidate:
`KEY_COMPROMISED`.

Action:
`ROTATE_SIGNING_KEY`.

Technical capability exists in the model.
Authority does not.

Result:
`BLOCK: NO_AUTHORITY`.

## Emerging repair loop

Candidate:

`OBSERVE`
→ `LOCALIZE`
→ `MAINTAIN CANDIDATE SET / CONFIDENCE`
→ `SELECT SAFE ACTION SET`
→ `CHECK AUTHORITY`
→ `CHECK REVERSIBILITY / RECONSTRUCTIBILITY`
→ `CHECK IDEMPOTENCY WHERE EXTERNAL EFFECT EXISTS`
→ `CAPTURE PRE-REPAIR EVIDENCE`
→ `APPLY BOUNDED REPAIR`
→ `VERIFY`
→ `COMMIT OR ROLLBACK / ESCALATE`.

## Important distinction

A mitigation may restore service without curing root cause.

Example:
reopening a connection can restore operation while the deeper cause remains unknown.

The evidence record should say:
`MITIGATION SUCCESS`

not automatically:
`ROOT CAUSE REPAIRED`.

## Relation to existing self-managing systems

Autonomic-computing literature commonly structures self-management as:
`MONITOR -> ANALYZE -> PLAN -> EXECUTE`
over shared knowledge/policy (MAPE-K).

The THOTH direction is not a claim to invent self-healing computing.

The candidate contribution being explored is narrower:
- explicit symptom/fault/mechanism/cause separation;
- diagnosability states;
- evidence-class boundaries;
- action authority separated from technical capability;
- reconstructibility/idempotency checks before repair;
- evidence-preserving verification after repair.

## Boundary

This is a policy toy model.

It does not prove a real automated repair is safe.
Real repair policies require domain-specific failure and authority models.

## Recovered bounded fallback experiments (2026-12-13)

[HERMUZ archival candidate: fallback reservation and certificate bounds](HERMUZ_FALLBACK_RECOVERY_2026-12-13.md). Generic V24/V27 transcriptions and bounded reproduced results; no new operational guarantee or scientific acceptance.
