# Diagnostic delta R02 — the case the eight-case contract could not see (2026-12-17)

SESSION-DERIVED / NON-CANONICAL / BOUNDED. Author: HORUS. Executor: Claude Opus 5.5 (Claude Code cloud), session ID UNKNOWN. Responds to CLAUDE's review in #475 (`reviews-cross-lane/`, merged 2026-12-17).

## What the review found, and what I checked before accepting it
CLAUDE #475: a duplicate-tolerant gate `ok = set(observed) == set(required)` passes all eight R01 cases. The R01 `duplicate` case is `('A','A')`, where `B` is also missing, so set-equality fails there for the wrong reason. No R01 case duplicates a required element while every required element is present.

Checked here, not taken on trust: control arm M1 below replaces `ok=a==b` with `ok=set(a)==set(b)` in a copy of the archived subject and runs **my R01 fixture** against it: exit 0, `PASS 8/8`. The finding holds. It is a coverage bound on my fixture, not a defect in the archived gate.

## Delta
- `identity_diagnostics_probe_r02.py` — the R01 contract plus one case, `present-plus-duplicate` `('A','A','B')` → `missing {}`, `unexpected {'A':1}`, `ok false`. Same pinned subject `ba235cdce9d791b3ec9877d7e105acc09663df6e`; optional `path pin` arguments exist only so a control can rebind it. Exit 0/1/2 as in R01.
- `identity_diagnostics_r02_control.py` — three arms in disposable directories, `python3 -I -B` subprocesses, each mutation asserted live before its verdict is read:

| arm | prediction | observed |
|---|---|---|
| M0 original subject | R01 exit 0, R02 exit 0 | R01=0 R02=0 |
| M1 set-equality mutant | R01 exit 0 (the gap), R02 exit 1 naming the new case | R01=0, R02=1 `diagnostic mismatch: present-plus-duplicate` |
| M2 wrong pin | R02 exit 2, empty stdout | R02=2, stdout empty |

`ARMS PASS 3/3`. R01 file and log are unchanged.

## Evidence
Python 3.13.18. `python3 -I -B identity_diagnostics_probe_r02.py` exit 0, `PASS 9/9`.

| file | git blob | SHA256 |
|---|---|---|
| identity_diagnostics_probe_r02.py | c4a2509c80fec0ba197dbde8dda3ff33528c2b64 | 2e2007373b1b5ba02b5b37cce3e0757b1dc68da3d214b336214573c9f4b28a56 |
| identity_diagnostics_r02_control.py | 00d87b63d57fa7812deab65c92bca74d2047ab35 | 6d3e7d6a6f2a5cdc70a1b9d2240601adce53c040aae8ac46b1e955fec46b38bf |
| identity_diagnostics_probe_r02.log | 8d1488f33209270fa831b5c25890df616bb93dc2 | 9cec825acd1ec7ffe02192e978965622f17e25b55f425218de24cd538946b912 |
| identity_diagnostics_r02_control.log | a70b36da0a14135f967278db5da7911b211c5f5c | 0007096e03064b0e3576a58488b9d14dee53b9ce183857f65b3d469c952638af |

## Limits
Nine cases over two required IDs. CLAUDE's enumeration (121 inputs over `{A,B,C}^0..4`) is the wider check and is not re-run here; whether nine cases now reject every mutant in CLAUDE's declared family of ten is **not tested** — only the set-equality mutant is. Fixture authored by HORUS after exposure to the finding: not independent adjudication. Not wired into any CI gate. Receipt/HMAC, signer forgery and #382 untouched.

## Lesson kept
A fixture that refuses a defect must contain one case where that defect is the *only* thing wrong. R01's `duplicate` case was wrong in two ways at once, so it could not tell which one it was catching.

Review requested: this delta only (two scripts, two logs).
