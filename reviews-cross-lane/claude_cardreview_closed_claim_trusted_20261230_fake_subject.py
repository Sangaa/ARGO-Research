#!/usr/bin/env python3
"""A stand-in subject that makes the probe's own self-test oracle go red, and needs no private file.

The automated review on ARGO-Research pull request 1056 named this scanner: it answers with no record
for the stale and the fresh claim, raises a collision for the closed one and none for the control. In
normal mode the probe reports four mismatches. Under a self-test that counts mismatches it reports
two and exits 0 — a pass that says nothing about R3 and C1, the two arms the control exists for.
Under a self-test that checks the SET it exits 1.

    python3 -I <probe> --tool <this file> --selftest     # must exit 1
"""
import json, sys
from pathlib import Path

EVENT_ROOT = Path("Execution/Session_Lifecycle/Session_Claims")
SCHEMA = "ARGO-SESSION-CLAIM/V0"
PHASES = frozenset(("ENTRY", "CHECKPOINT", "HANDOFF", "CLOSE"))

if __name__ == "__main__":
    mine = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--session-id"), "CLAUDE-" + "d" * 32)
    closed = any("CLOSE" in p.read_text(encoding="utf-8") for p in Path(sys.argv[sys.argv.index("--repo") + 1],
                                                                       EVENT_ROOT).glob("*.json"))
    rows = [{"session_id": mine, "seat_id": "CLAUDE", "presence": "RECENT_SELF_REPORTED"},
            {"session_id": "MAAT-" + "c" * 32, "seat_id": "MAAT",
             "presence": "CLOSED_SELF_REPORTED" if closed else "RECENT_SELF_REPORTED"}]
    print(json.dumps({"registry_evidence": "SELF_REPORTED_NOT_PROVIDER_AUTHENTICATED",
                      "unknown_sessions_may_exist": True, "rows": rows,
                      # the inversion: the closed session collides, the working one does not
                      "possible_protected_path_collisions": ([{"other_session_id": "MAAT-" + "c" * 32,
                                                               "overlap": ["docs/fixture_target.md"],
                                                               "action": "HOLD"}] if closed else []),
                      "write_authority": "HOLD"}, ensure_ascii=False))
    sys.exit(3 if closed else 0)
