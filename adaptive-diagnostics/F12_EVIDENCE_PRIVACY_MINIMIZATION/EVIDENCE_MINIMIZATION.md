# F12 — EVIDENCE MINIMIZATION / PRIVACY PRESSURE TEST

Status:
`THOTH LOCALLY EXECUTED FIELD-SELECTION TOY MODEL`

## Question

Does evidence-native software require storing maximum detail?

No.

The evidence system should begin from:
`WHICH DIAGNOSTIC QUESTIONS MUST BE ANSWERABLE?`

not:
`WHICH FIELDS CAN WE LOG?`

## Toy diagnostic requirements

The bounded episode needs to answer:
- what transition occurred?
- in what sequence?
- which process/session?
- which business mutation?
- what error class?
- were retried parameters semantically the same?

Candidate fields include:
- event_type;
- sequence_id;
- session_id;
- mutation_id;
- error_code;
- payload_digest;
- exact timestamp;
- user email;
- auth token;
- raw request payload.

Each field receives an invented toy cost representing a mixture of sensitivity/storage/operational burden.

## Greedy selection result

Selected:
- event_type;
- sequence_id;
- session_id;
- error_code;
- mutation_id;
- payload_digest.

Not selected:
- timestamp_ms;
- user_email;
- auth_token;
- raw request_payload.

The selected fields cover every declared diagnostic requirement in the toy model.

## Important interpretation

The numeric cost is artificial.

The useful rule is:

`COLLECT THE MINIMUM EVIDENCE THAT PRESERVES REQUIRED DISCRIMINATION / RECONSTRUCTION.`

## Security/privacy distinctions

### Integrity != confidentiality

A tamper-evident log can still expose sensitive data.

### Hash != anonymity

A digest of low-entropy or guessable data can permit dictionary guessing.

Do not hash:
- email;
- small enum-like secrets;
- predictable IDs;
- sensitive payloads

and then call them private.

Possible alternatives depend on the requirement:
- omit;
- derive a non-sensitive semantic feature;
- tokenize/pseudonymize;
- keyed digest/HMAC;
- random salt/commitment;
- encrypt detached payload;
- short retention;
- access-controlled evidence.

Each adds its own key-custody/recovery concerns.

### Diagnostic identity != human identity

Many fault questions need:
- session identity;
- operation identity;
- mutation identity.

They do NOT necessarily need:
- person's email/name;
- account secrets.

## Secret rule

Credentials/tokens should not enter general diagnostic evidence merely because they are available.

A diagnostic record may need:
`AUTHENTICATION_STATE = EXPIRED`

without storing:
`RAW_REFRESH_TOKEN`.

## Timestamp minimization

If sequence ordering is enough, exact wall-clock time may not be necessary for every event.

If cross-system correlation requires time, precision should match the need.

## Threats still open

- malicious component injecting false observations;
- compromised recorder generating internally valid lies;
- cross-session correlation/privacy;
- anchor metadata leaking event existence/timing;
- key compromise;
- evidence retention after purpose expires.

## Candidate architecture correction

The Evidence Plane should carry a minimization policy as a first-class constraint.

`EVIDENCE VALUE - PRIVACY/SECURITY COST`

must be considered before collection, not after a breach.

## Boundary

The field-selection score is a toy optimization.

Real privacy decisions require domain/legal/security treatment.
