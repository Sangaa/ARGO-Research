"""Bound a caller's experience applicability decision to a retrieved card and task.

WASL pilot 2026-12-14: a botany query containing 'merge' returned unrelated
operational cards. Lexical rank is not semantic applicability. This module
does NOT infer relevance from strings or certify the caller's judgment.
Missing or rejected experience never blocks otherwise eligible work.
"""
import session_cycle_guard as guard


def assess(experience, selected, task):
    result = {"status": "PROCEED_INDEPENDENTLY_ALLOWED", "authority": "NONE",
              "candidates": [], "unbound_assessments": [],
              "limit": "Caller judgments, not automated semantic verification, "
                       "application evidence, permission or proof of benefit."}
    if experience.get("status") != "LEXICAL_CANDIDATES":
        return result
    # Results from older/mock engines may not expose groups. Do not invent hits.
    groups = experience.get("groups")
    if not isinstance(groups, dict):
        result["status"] = "CANDIDATE_DETAILS_UNAVAILABLE"
        return result
    judgments = task.get("experience_assessments", [])
    if not isinstance(judgments, list):
        judgments = []
        result["unbound_assessments"].append("INVALID_ASSESSMENT_LIST")
    used = set()
    candidates = []
    for rows in groups.values():
        if not isinstance(rows, list):
            result["status"] = "CANDIDATE_DETAILS_UNAVAILABLE"
            return result
        for row in rows:
            if not isinstance(row, dict) or not all(guard.word(row.get(k)) for k in
                                                   ("card_id", "revision", "blob")):
                result["status"] = "CANDIDATE_DETAILS_UNAVAILABLE"
                return result
            key = tuple(row[k] for k in ("card_id", "revision", "blob"))
            if key in used or row["revision"] != experience.get("library_revision"):
                result["status"] = "CANDIDATE_DETAILS_UNAVAILABLE"
                return result
            used.add(key)
            candidates.append(row)
    bound = set()
    for row in candidates:
        identity = {k: row[k] for k in ("card_id", "revision", "blob")}
        matches = [(i, j) for i, j in enumerate(judgments) if isinstance(j, dict)
                   and all(j.get(k) == v for k, v in identity.items())
                   and all(j.get(k) == selected[k] for k in ("task", "method", "condition"))
                   and guard.word(task.get("problem"))
                   and j.get("problem") == task["problem"]]
        entry = dict(identity, card_status=row.get("card_status"),
                     judgment="NOT_ASSESSED", reuse_status="RETRIEVED", outcome="NOT_APPLIED")
        if len(matches) == 1:
            i, j = matches[0]
            choice = j.get("decision")
            if choice in ("REJECT", "REUSE", "ADAPT") and \
                    guard.word(j.get("reason")) and guard.word(j.get("assessor")) and \
                    (choice == "REJECT" or all(guard.word(j.get(k)) for k in
                     ("shared_mechanism", "scope_and_limits", "proposed_action"))):
                entry.update(judgment="REJECTED_REPORTED" if choice == "REJECT"
                             else "APPLICABILITY_REPORTED_NOT_VERIFIED",
                             decision=choice, reason=j["reason"], assessor=j["assessor"])
                if choice != "REJECT":
                    for k in ("shared_mechanism", "scope_and_limits", "proposed_action"):
                        entry[k] = j[k]
                bound.add(i)
        result["candidates"].append(entry)
    result["unbound_assessments"].extend(i for i in range(len(judgments)) if i not in bound)
    result["status"] = "REVIEW_RECORDED_OR_PROCEED_INDEPENDENTLY"
    return result
