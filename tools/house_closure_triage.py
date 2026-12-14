"""Read-only PR triage. Observations, not merge authority."""
import argparse
import json
import subprocess
import sys

FIELDS = "number,title,headRefName,headRefOid,baseRefName,baseRefOid,isDraft,mergeStateStatus,statusCheckRollup,reviewDecision,url"

def check_binding(check):
    """Keep public check metadata with its outcome, without exporting URLs."""
    app = check.get("app")
    return dict(kind=check.get("__typename"), name=check.get("name"),
                context=check.get("context"), workflow=check.get("workflowName"),
                app=app.get("id") or app.get("slug") if isinstance(app, dict) else None,
                run=check.get("databaseId") or check.get("id"),
                state=check.get("conclusion") or check.get("state") or check.get("status"))


def classify(p):
    checks = p.get("statusCheckRollup") or []
    # Compare multisets, preserving duplicate names and state assignments.
    bindings = sorted(map(check_binding, checks), key=lambda c: json.dumps(c, sort_keys=True))
    states = sorted((c["state"] for c in bindings), key=str)
    failures = {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE"}
    reasons = []
    if any(s in failures for s in states):
        reasons.append("INSPECT_FAILED_CHECK")
    if not states:
        reasons.append("RETRIEVE_REQUIRED_CHECKS")
    elif any(s not in {"SUCCESS", "NEUTRAL", "SKIPPED"} | failures for s in states):
        reasons.append("WAIT_OR_INSPECT_PENDING_CHECK")
    elif "SUCCESS" not in states:
        reasons.append("NO_SUCCESS_CHECK_OBSERVED")
    state = p.get("mergeStateStatus")
    if state == "DIRTY":
        reasons.append("RECONCILE_CONFLICT")
    elif state == "BEHIND":
        reasons.append("SYNC_TARGET_AND_REVALIDATE")
    elif state != "CLEAN":
        reasons.append("INSPECT_MERGE_STATE")
    if p.get("isDraft") is True:
        reasons.append("INSPECT_DRAFT_DISPOSITION")
    elif p.get("isDraft") is not False:
        reasons.append("UNKNOWN_DRAFT_STATE")
    if p.get("reviewDecision") in {"CHANGES_REQUESTED", "REVIEW_REQUIRED"}:
        reasons.append("RESOLVE_REVIEW")
    if p.get("baseRefName") != "main":
        reasons.append("PRESERVE_EXPLICIT_TARGET")
    if not p.get("headRefOid") or not p.get("baseRefOid"):
        reasons.append("RETRIEVE_HEAD_AND_BASE")
    return dict(number=p.get("number"), url=p.get("url"),
                head=p.get("headRefOid"), base=p.get("baseRefOid"),
                target=p.get("baseRefName"), checks=states, check_bindings=bindings,
                review_decision=p.get("reviewDecision"),
                merge_state=p.get("mergeStateStatus"),
                next_actions=reasons or ["INSPECT_EXACT_EVIDENCE_AND_HOLD"],
                authority="NONE")

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--repo")
    a.add_argument("--input", help="JSON array of gh PR observations")
    args=a.parse_args()
    if bool(args.repo)==bool(args.input):
        a.error("choose exactly one of --repo or --input")
    if args.repo:
        raw=subprocess.check_output(["gh","pr","list","-R",args.repo,"--state","open","--limit","200","--json",FIELDS],text=True,encoding="utf-8")
    else:
        with open(args.input,encoding="utf-8-sig") as f:
            raw=f.read()
    rows=json.loads(raw)
    if not isinstance(rows,list) or any(not isinstance(p,dict) for p in rows):
        raise ValueError("expected list of PR observations")
    # Only this invocation knows how the data was collected. An input file
    # cannot certify its own provenance, even when a row claims API origin.
    origin = "api" if args.repo else "file"
    print(json.dumps(dict(count=len(rows), possibly_truncated=len(rows)>=200,
        observations=[dict(classify(p), origin=origin) for p in rows], authority="NONE"),indent=2))
if __name__=="__main__":
    main()
