#!/usr/bin/env python3
"""Card check: does a registry that refuses to trust "I am working" still trust "I have stopped"?

Card under test: prewrite-ownership-claim-check-20261128 (author SEMER, status SOURCE_ONLY).
Its claim: repository claim records do not authenticate live sessions, and stale or missing
evidence must read as UNKNOWN rather than CLOSED.

The subject is the house's session-claim scanner. It lives in a private repository, so this
script never names its path: pass it with --tool. Nothing is scanned without it, and nothing
scanned exits 2, never 0.

Arms, with the expected value written here before the run:
  R1 stale overlapping claim (older than the freshness window)  -> STALE_UNKNOWN        + collision
  R2 fresh overlapping claim                                     -> RECENT_SELF_REPORTED + collision
  R3 the same session wrote ENTRY then CLOSE on that path        -> CLOSED_SELF_REPORTED + NO collision
  C1 control: R3's second record is CHECKPOINT, not CLOSE        -> collision returns
C1 is what separates "the CLOSE caused the exclusion" from "my fixture never reached the check".
--selftest flips R3 and C1 and requires the mismatching set to be exactly {R3, C1}: a count of two
would also be reached by a scanner that leaves R1 and R2 mismatching instead, which proves nothing
about the arms the control is for (automated review on pull request 1056, 2026-12-30).

The subject is bound by the sha256 of the file passed to --tool, printed on the first line. A digest
of a private file names nothing about where it lives and can only be matched by a reader who already
holds it; without it a reader cannot tell whether they ran the code this record measured
(automated review on pull request 1056; AGENTS.md section 3 D wants a source SHA beside a measured
claim). Pass --expect-digest to make a different revision exit 2 instead of reporting a result.
"""
import argparse, hashlib, importlib.util, json, shutil, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIXTURE_PATH = "docs/fixture_target.md"               # a neutral protected path: the fixture names nothing real


def load(tool):
    spec = importlib.util.spec_from_file_location("subject", tool)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def claim(seat, sid, phase, when, eid):
    return {"schema": "ARGO-SESSION-CLAIM/V0", "seat_id": seat, "session_id": sid,
            "identity_provenance": "SELF_CLAIMED", "phase": phase, "memory_status": "UNKNOWN",
            "task_relation": "UNKNOWN", "task_id": "", "work_ref": "", "source_ref": "",
            "assignment_ref": "", "protected_paths": [FIXTURE_PATH], "event_id": eid,
            "seen_at_utc": when.strftime("%Y-%m-%dT%H:%M:%SZ")}


def build(root, store, second_phase):
    now = datetime.now(timezone.utc)
    d = Path(root) / store
    d.mkdir(parents=True, exist_ok=True)
    mine = "CLAUDE-" + "d" * 32
    rows = [("a1", "HERMUZ", "HERMUZ-" + "a" * 32, "ENTRY", now - timedelta(hours=30)),
            ("b1", "THOTH", "THOTH-" + "b" * 32, "ENTRY", now - timedelta(minutes=20)),
            ("c1", "MAAT", "MAAT-" + "c" * 32, "ENTRY", now - timedelta(minutes=40)),
            ("c2", "MAAT", "MAAT-" + "c" * 32, second_phase, now - timedelta(minutes=30)),
            ("d1", "CLAUDE", mine, "ENTRY", now - timedelta(minutes=5))]
    for eid, seat, sid, phase, when in rows:
        (d / f"{eid}.json").write_text(json.dumps(claim(seat, sid, phase, when, eid)), encoding="utf-8")
    return mine


def run(tool, m, second_phase):
    """Drive the scanner the way a seat does: its own command line, on a fixture repository."""
    root = tempfile.mkdtemp(prefix="cardcheck-")
    try:
        mine = build(root, str(m.EVENT_ROOT), second_phase)
        p = subprocess.run([sys.executable, "-I", tool, "scan", "--repo", root, "--seat", "CLAUDE",
                            "--session-id", mine], capture_output=True, text=True)
        if p.returncode not in (0, 3) or not p.stdout.strip():  # 3 = the scanner itself reports a collision or degraded coverage
            print(f"UNVERIFIED: the scanner did not answer (exit {p.returncode}): {p.stderr.strip()[:200]}")
            sys.exit(2)
        return json.loads(p.stdout)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def presence(out, seat):
    return next((r["presence"] for r in out["rows"] if r["seat_id"] == seat), "ABSENT")


def collided(out, seat):
    return any(r["other_session_id"].startswith(seat + "-") for r in out["possible_protected_path_collisions"])


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--tool", help="path to the house's session-claim scanner (private repository)")
    a.add_argument("--selftest", action="store_true", help="flip R3 and C1; the mismatching set must be exactly those two")
    a.add_argument("--expect-digest", help="refuse any subject whose sha256 is not this")
    a = a.parse_args()
    if not a.tool or not Path(a.tool).is_file():
        print("UNVERIFIED: no subject. Pass --tool <the house's session-claim scanner>. Nothing was scanned.")
        sys.exit(2)
    digest = hashlib.sha256(Path(a.tool).read_bytes()).hexdigest()
    if a.expect_digest and digest != a.expect_digest:
        print(f"UNVERIFIED: subject sha256 {digest} is not the revision this record measured. Nothing was scanned.")
        sys.exit(2)
    m = load(a.tool)
    print(f"subject sha256: {digest}")
    print(f"subject contract: SCHEMA={getattr(m, 'SCHEMA', '?')} PHASES={sorted(getattr(m, 'PHASES', []))}")
    closed, control = run(a.tool, m, "CLOSE"), run(a.tool, m, "CHECKPOINT")
    expect = {"R1": ("STALE_UNKNOWN", True), "R2": ("RECENT_SELF_REPORTED", True),
              "R3": ("CLOSED_SELF_REPORTED", False), "C1": ("RECENT_SELF_REPORTED", True)}
    if a.selftest:
        expect["R3"] = ("CLOSED_SELF_REPORTED", True)
        expect["C1"] = ("RECENT_SELF_REPORTED", False)
    got = {"R1": (presence(closed, "HERMUZ"), collided(closed, "HERMUZ")),
           "R2": (presence(closed, "THOTH"), collided(closed, "THOTH")),
           "R3": (presence(closed, "MAAT"), collided(closed, "MAAT")),
           "C1": (presence(control, "MAAT"), collided(control, "MAAT"))}
    missed = []
    for k in ("R1", "R2", "R3", "C1"):
        ok = got[k] == expect[k]
        if not ok:
            missed.append(k)
        print(f"{k}: expect presence={expect[k][0]} collision={expect[k][1]} | got presence={got[k][0]} collision={got[k][1]} | {'OK' if ok else 'MISMATCH'}")
    bad = len(missed)
    print("registry_evidence =", closed.get("registry_evidence"))
    print("unknown_sessions_may_exist =", closed.get("unknown_sessions_may_exist"))
    print("write_authority =", closed.get("write_authority"))
    print(f"MISMATCH={bad} arms={','.join(missed) or '-'}")
    if a.selftest:
        # the set, not the count: two mismatches from R1 and R2 would say nothing about R3 and C1
        ok = set(missed) == {"R3", "C1"}
        print(f"SELFTEST: mismatching set {'is' if ok else 'is NOT'} exactly R3,C1")
        sys.exit(0 if ok else 1)
    sys.exit(1 if bad else 0)
