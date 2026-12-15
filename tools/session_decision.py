#!/usr/bin/env python3
"""Read-only session decision interface R01; integrates existing tools.

Source: SESSION_OPERATION_ARCHITECTURE_R01.md and Library #139.
No action dispatch, permission grants, remote freshness or actor verification.
Trusted operator supplies local checkouts and bounded, observed task state.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import session_cycle_guard as guard
import merge_execution_witness as witness
import review_scope_delta as scope
import session_recovery_route as recovery
import session_capability_probe as capability
import session_experience_applicability as applicability
import session_receipt_review as receipts


# Exit classification, exhaustive by construction. Anything outside both sets
# exits 2 as UNVERIFIED rather than 0; see the note in main().
NEEDS_ATTENTION = (
    "VIOLATION", "RECONCILE_REPORTED_COMPLETION", "CAPABILITY_REOBSERVATION_REQUIRED",
    "RECONCILE_COMMAND_RECEIPTS",
    "INDEPENDENT_CANDIDATES_IDENTIFIED", "INDEPENDENCE_UNESTABLISHED",
    "NO_DECLARED_INDEPENDENT_CANDIDATE",
    "PRIOR_STOP_REQUIRES_AUTHORIZED_RESOLUTION",
    "RECONCILE_UNRESOLVED_ATTEMPTS", "RECONCILE_CHECKPOINT_DISPOSITIONS",
)
MAY_PROCEED = (
    "STOP_RECORDED", "RESUME_LEDGER_PREPARED", "CONTINUE_ELIGIBLE_WORK",
    "CYCLE_END_CONSISTENT", "END_OR_WAIT_CONSISTENT", "REFRESH_TASK_OBSERVATION",
    "RESOLVE_OUTCOME",
)


def unavailable(reason):
    return {"status": "UNAVAILABLE", "reason": reason, "authority": "NONE"}


def library_review(library, spec, capsule=None, capsule_blob=None):
    if library is None:
        return unavailable("no trusted Library executable root supplied")
    if (capsule is None) != (capsule_blob is None):
        return unavailable("explicit capsule and expected blob must be supplied together")
    if not isinstance(spec, dict):
        return unavailable("task has no retrieval specification")
    try:
        query, revision, authors = spec["query"], spec["revision"], spec["own_authors"]
        own = spec.get("own_cards", [])
        if not guard.word(query) or not guard.word(revision) or not guard.unique_words(authors) \
                or not authors or not guard.unique_words(own):
            raise ValueError("invalid retrieval specification")
        path = Path(library).resolve() / "tools" / "session_experience_review.py"
        cmd = [sys.executable, "-I", str(path), "--repo", str(Path(library).resolve()),
               "--revision", revision, "--query", query, "--limit", "3"]
        if capsule is not None:
            cmd.extend(["--capsule", str(Path(capsule).resolve()),
                        "--expected-capsule-blob", capsule_blob])
        for label in authors:
            cmd.extend(["--own-author", label])
        for card in own:
            cmd.extend(["--own-card", card])
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if proc.returncode:
            return unavailable("Library retrieval exited " + str(proc.returncode))
        out = json.loads(proc.stdout)
        if not isinstance(out, dict) or out.get("library_revision") != revision \
                or out.get("query") != query or out.get("authority") != "NONE" \
                or out.get("status") not in ("LEXICAL_CANDIDATES", "NO_LEXICAL_HIT_IN_PINNED_CARDS"):
            return unavailable("retrieval result binding mismatch")
        if capsule is not None and (out.get("corpus_scope") != "SELECTED_CARDS_ONLY"
                                    or out.get("capsule_blob") != capsule_blob):
            return unavailable("selected capsule result binding mismatch")
        return out
    except (KeyError, ValueError, TypeError, OSError, subprocess.SubprocessError) as e:
        return unavailable(str(e))


def decision(data, repo, library=None, capsule=None, capsule_blob=None, receipt_root=None):
    guard.require(isinstance(data, dict), "request must be object")
    # STOP takes precedence over inventory, retrieval, and all Git checks.
    stop = data.get("stop")
    if stop is not None:
        guard.require(isinstance(stop, dict) and stop.get("reason") in
                      ("OWNER_STOP", "SAFETY", "PLATFORM_LIMIT", "COST_LIMIT")
                      and guard.receipt(stop.get("evidence")), "invalid stop record")
        return {"status": "STOP_RECORDED", "authority": "NONE", "next": None,
                "limit": "Caller-supplied stop record; no further tool checks performed."}
    if "resume_request" in data:
        guard.require("ledger" not in data, "choose ledger or resume_request, not both")
        guard.require("command_receipts" not in data, "review receipts on current ledger before resume")
        request = data["resume_request"]
        guard.require(isinstance(request, dict), "resume_request must be object")
        routed = recovery.route(request)
        if routed["status"] == "RESUME_LEDGER_PREPARED":
            prepared = routed["reconciliation"]["ledger"]
            result = decision({"ledger": prepared}, repo, library, capsule, capsule_blob, receipt_root)
            result["recovery"] = routed
            return result
        # Do not silently treat declared independence as permission or as a
        # replacement ledger. Preserve reconciliation and expose candidates.
        return {"status": routed["status"], "authority": "NONE", "next": None,
                "recovery": routed,
                "next_decision": ("VERIFY_INDEPENDENT_CONTEXT" if
                    routed["independent_candidates"] else
                    "HONOR_STOP" if routed["status"] == "STOP_RECORDED" else
                    "RECONCILE_AFFECTED_CHECKPOINT"),
                "limit": "No dispatch, no replacement ledger or authorization."}
    ledger = data.get("ledger")
    checked = guard.assess(ledger)
    out = {"status": checked["status"], "authority": "NONE", "guard": checked,
           "next": None, "experience": None, "review_scope": None, "completion_evidence": [],
           "limit": "Advisory local checks only; caller verifies live eligibility, "
                    "permissions, HOLD, CI, receipt authenticity and actor. No action is executed."}
    if checked["status"] in ("VIOLATION", "STOP_RECORDED"):
        return out
    tasks = {t["id"]: t for t in ledger["tasks"]}
    attempts = {e["id"]: e for e in ledger["events"] if e["kind"] == "attempt"}
    if "command_receipts" in data:
        out["command_receipts"] = receipts.review(
            ledger, checked, data["command_receipts"], receipt_root)
        out["receipt_reconciliation"] = [
            x["attempt"] for x in out["command_receipts"] if x["needs_reconciliation"]]
    merge_claims = data.get("merge_claims", {})
    guard.require(isinstance(merge_claims, dict), "merge_claims must be object")
    done = {aid for aid, result in checked["recorded_outcomes"].items() if result == "DONE"}
    guard.require(set(merge_claims) <= done, "merge claim without DONE outcome")
    for aid in sorted(done):
        a = attempts[aid]
        task = tasks[a["task"]]
        evidence = {"attempt": aid, "task": a["task"], "status": "REPORTED_ONLY"}
        if aid in merge_claims:
            claim = merge_claims[aid]
            binding = task.get("merge_binding")
            keys = ("target_ref", "before", "head", "merged", "tested")
            if not isinstance(claim, dict) or not isinstance(binding, dict) \
                    or not all(guard.word(claim.get(k)) for k in keys) \
                    or any(binding.get(k) != claim[k] for k in ("target_ref", "before", "head")):
                evidence["status"] = "BINDING_MISMATCH"
            else:
                try:
                    result = witness.assess(repo, *(claim[k] for k in keys))
                    evidence["witness"] = result
                    evidence["status"] = ("LOCAL_EFFECT_TREE_MATCH_ONLY" if result["status"] ==
                                          "MERGE_EFFECT_AND_TREE_MATCH" else "MISMATCH")
                except (ValueError, TypeError, OSError, subprocess.SubprocessError) as e:
                    evidence.update(status="UNAVAILABLE", reason=str(e))
        out["completion_evidence"].append(evidence)
    # Never turn caller-supplied DONE into a certified completion. Other
    # eligible tasks can still proceed while a receipt is reconciled.
    out["unverified_completion_attempts"] = [
        x["attempt"] for x in out["completion_evidence"]
        if x["status"] != "LOCAL_EFFECT_TREE_MATCH_ONLY"]
    options = checked["next_actions"]
    if not options:
        if out["unverified_completion_attempts"]:
            out["status"] = "RECONCILE_REPORTED_COMPLETION"
        if out.get("receipt_reconciliation"):
            out["next_decision"] = "RECONCILE_COMMAND_RECEIPTS_AND_TASK_EFFECT"
            if out["status"] != "RESOLVE_OUTCOME":
                out["status"] = "RECONCILE_COMMAND_RECEIPTS"
        return out
    # An uncertain command receipt is not evidence that a write failed safely.
    # Preserve the existing ledger and expose other candidates for a live
    # independence check, rather than dispatching a speculative retry.
    if out.get("receipt_reconciliation"):
        affected = {attempts[x]["task"] for x in out["receipt_reconciliation"]}
        out["status"] = "RECONCILE_COMMAND_RECEIPTS"
        out["next_decision"] = "VERIFY_INDEPENDENT_CONTEXT_OR_RECONCILE_COMMAND_RECEIPTS"
        out["other_candidates_unverified"] = [
            x for x in options if x["task"] not in affected]
        return out
    selected, probes = capability.select(options, tasks, repo)
    out["capability_probes"] = probes
    if selected is None:
        out["status"] = "CAPABILITY_REOBSERVATION_REQUIRED"
        out["next_decision"] = "VERIFY_CAPABILITIES_OR_USE_INDEPENDENT_CONTEXT"
        return out
    out["next"] = selected
    task = tasks[selected["task"]]
    out["experience"] = library_review(library, task.get("experience"), capsule, capsule_blob)
    out["experience_applicability"] = applicability.assess(out["experience"], selected, task)
    spec = task.get("review_scope")
    if spec is not None:
        keys = ("reviewed_head", "reviewed_base", "candidate_head", "candidate_base",
                "reviewed_paths", "dependencies")
        try:
            guard.require(isinstance(spec, dict) and all(k in spec for k in keys),
                          "incomplete review scope")
            guard.require(spec["candidate_head"] == selected["condition"],
                          "review scope is not bound to selected condition")
            out["review_scope"] = scope.compare(repo, *(spec[k] for k in keys))
        except (ValueError, TypeError, OSError, subprocess.SubprocessError) as e:
            out["review_scope"] = unavailable(str(e))
    # A suggestion to inspect scope or reconcile evidence is not permission.
    out["next_decision"] = ("ASSESS_REVIEW_DELTA_BEFORE_RELYING_ON_REVIEW"
        if out["review_scope"] is not None and out["review_scope"]["status"] != "SCOPED_IDENTITY_ONLY"
        else "ASSESS_EXPERIENCE_AND_ELIGIBILITY_THEN_ACT_IF_AUTHORIZED")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--repo", default=".")
    p.add_argument("--library", help="trusted Library executable root, never from ledger")
    p.add_argument("--library-capsule", help="explicit selected-card data file")
    p.add_argument("--expected-library-capsule-blob", help="trusted exact Git blob of data file")
    p.add_argument("--receipt-root", help="trusted private root containing attempt directories")
    a = p.parse_args()
    try:
        with open(a.input, encoding="utf-8") as f:
            out = decision(json.load(f), a.repo, a.library,
                           a.library_capsule, a.expected_library_capsule_blob, a.receipt_root)
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as e:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(e)}))
        return 2
    status = out["status"]
    if status in NEEDS_ATTENTION:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 1
    if status in MAY_PROCEED:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    # A verdict this CLI does not classify is not a pass. The mapping used to
    # be an allowlist of non-zero statuses with `else 0`, so a status added to
    # the resume, recovery or guard modules -- which this lane adds weekly --
    # would have exited 0 while saying it could not proceed. Measured under
    # mutation by CLAUDE's #332 review: a fabricated refusal status printed
    # `"next": null` and exited 0. Nothing reachable did that, which is exactly
    # why it could sit here unnoticed. `session_recovery_route.py` already
    # names its success statuses and defaults the other way; this matches it.
    # Single JSON document on stdout: callers parse this output.
    print(json.dumps({"status": "UNVERIFIED", "authority": "NONE",
                      "error": "decision status not classified by this interface: " + str(status),
                      "decision": out}, ensure_ascii=False, indent=2))
    return 2


if __name__ == "__main__":
    sys.exit(main())
