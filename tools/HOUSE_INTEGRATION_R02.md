# R02: observation delta and bounded continuation
Extends R01 house closure triage with a read-only comparison of snapshots.
Run: python tools/house_triage_delta.py before.json after.json
Tests: python tools/test_house_triage_delta.py
Grounding: Retry Gate R01-R24, adaptive diagnostics F06/F07, context-shift evidence reuse. The earlier R24 recovery #290 illustrates why a green check on one head is insufficient after main moves. The snapshot is not a complete authority or history record. Unchanged means no observed change in the selected fields: do not repeat the same check solely on that basis; it does not prohibit a different useful query or independent work. Changed means revalidate, never retry automatically. Disappearance is not closure: verify the PR disposition. Explicit targets remain bound. Check summaries lack individual check identity and external authorization; these are remaining R03 gaps. No claim of autonomous recovery or operational learning.
