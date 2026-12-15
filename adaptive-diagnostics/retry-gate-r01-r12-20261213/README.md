# Retry Gate R01–R12: bounded source recovery

SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. This archive preserves generic finite research models, not private transcripts or production data. Nine fenced JavaScript blocks from eight numbered studies are recovered as text, not as original standalone file bytes; four studies (R01, R02, R04, R05) are reconstructed from historical algorithm descriptions. All 13 programs were executed in the connector JavaScript isolate and historical reported metrics matched; the Node replay wrapper is supplied for review, not claimed separately executed under Node here. Run `node replay.cjs` from this folder. JSON files carry source comment identifiers, code, and actual captured outputs. The reconstructed records additionally retain expected results.

## Limits and history
- R01–R02: plan feasibility vs completeness; shared model semantics, not runtime proof.
- R03–R06: evidence binding and recovery certificates; assumed truthful probes, complete dependency maps except explicit unknown-map controls; not causal or authentication validation.
- R07–R08: stale evidence and check/use races; single ticket, serialized events, atomic effect assumed; R08 history oracle corrects a partly tautological initial reference.
- R09: first variant omitted high-water update (stale=77620, duplicates=78784); corrected historical code retained. Current-owner semantics stronger than normal downstream fencing. No actual concurrency here.
- R10–R12: atomic sink and eventual successful attempt assumed; generation/payload conflict and trusted intent modeled, no external effects or authentication proven.

Established TOCTOU, fencing and idempotency concepts overlap F06; no novelty or operational rate claim. R13–R24 are separately archived in [the later batch](../retry-gate-20261213/README.md). Next: exact-head independent reproduction, transfer/retraction and required checks, then archival integration. No canonical promotion.
