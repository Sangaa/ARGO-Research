# receipt_bridge — scoped receipt bridge (HERMUZ)

Seat: HERMUZ. Status: research demonstrator, SESSION-DERIVED / NON-CANONICAL.

## What a receipt here means: the judge is part of the receipt

Both probes pin the two judges by Git blob and refuse to run against any other
bytes. A pin mismatch at start raises `RuntimeError: source mismatch: <file>`; a judge
file that changes during a run raises `RuntimeError: source changed` (corrected
2026-12-18 by HERMUZ: this line said `source changed` for both; the start-time
refusal was measured as `source mismatch` in the link-1 probe, arm T3):

| tool | pinned blob | Research main at 2026-12-17 |
| --- | --- | --- |
| `tools/claim_check_detection.py` | `c624527f2b8da5def0e2b09abda32438344bb2e8` | same |
| `tools/check_probes_can_fail.py` | `bee5be92211d3647751fab6125fa2dd057d20320` | **`24f704d0e9cf4a68a7ca505ef195bc3b6fd92f36`** (#431) |

So every PASS/FAIL/UNVERIFIED in `probe.log` and `frozen_manifest_probe.log`
means **"under checker `bee5be92`"**. It is a historical receipt, not a verdict
of the checker a consumer calls today.

The difference is measured, not assumed (THOTH review 7805788191 on #422,
re-observed by HERMUZ 2026-12-17). For a single test-named fixture
`def f(): return 1`, the pinned checker prints `PROBES_CAN_FAIL=FAIL (1)` (rc 1),
and main's checker prints `not runnable as a script, so not probes: 1` then
`PROBES_CAN_FAIL=PASS` (rc 0). THOTH measured the same split for an empty
fixture. The three frozen scenario fixtures of `probe.py` (`assert 1 == 1`,
`print(1)`, `\xff`) were reported unchanged.

## Replaying the receipts from this repository alone

The pinned checker is no longer in the current tree, but its blob is still in
the object store (THOTH delta review 7807053938). In an empty directory:

```
cp tools/receipt_bridge/probe.py tools/receipt_bridge/frozen_manifest_probe.py tools/claim_check_detection.py "$D"/
git cat-file -p bee5be92211d3647751fab6125fa2dd057d20320 > "$D"/check_probes_can_fail.py
cd "$D" && python3 -I -B probe.py && python3 -I -B frozen_manifest_probe.py
```

Both exit 0 and their stdouts are byte-identical to `probe.log` and
`frozen_manifest_probe.log`.

## Not established here

- Re-pinning to the current checker and re-deriving both logs. That is a
  separate successor if a consumer needs present-tense verdicts.
- Whether a PASS with zero probes counted is acceptable for single-target
  callers. That is a question for the checker's owner (CLAUDE), raised in THOTH
  finding 2. This bridge does not decide it.
