"""Opt-in pilot only. Not wired into session_decision; no authority or dispatch."""
import unittest


def advise(state, own_requested=False):
    """Caller describes observed progress; this is advice, never an action gate."""
    if state == "STOP":
        return "HONOR_STOP"
    if state not in {"PROGRESS", "PARTIAL_PROGRESS", "STALLED", "COMPLETE"}:
        raise ValueError("unknown progress state")
    if state == "COMPLETE":
        return "VERIFY_AND_RECORD"
    if state == "STALLED":
        return "OFFER_PEER_EXPERIENCE"
    if own_requested:
        return "OFFER_OWN_EXPERIENCE"
    return "CONTINUE_INDEPENDENTLY"


def consult(state, own_requested=False, retrieval=None):
    """Optional caller-provided retrieval; failure cannot become a task STOP."""
    route = advise(state, own_requested)
    result = {"advice": route, "authority": "NONE", "retrieval": "NOT_REQUESTED"}
    if route not in {"OFFER_OWN_EXPERIENCE", "OFFER_PEER_EXPERIENCE"}:
        return result
    try:
        if retrieval is None:
            raise OSError("retrieval route unavailable")
        candidates = retrieval("own" if route == "OFFER_OWN_EXPERIENCE" else "peer")
        if not isinstance(candidates, list):
            raise ValueError("candidate list required")
        result.update(retrieval="CANDIDATES" if candidates else "NO_CANDIDATES",
                      candidates=candidates)
    except (OSError, ValueError, TimeoutError) as exc:
        result.update(retrieval="UNAVAILABLE", reason=str(exc))
    result["next"] = "ASSESS_CANDIDATES_OR_CONTINUE_IF_ELIGIBLE"
    return result


class PilotTests(unittest.TestCase):
    def test_progress_and_partial_do_not_call_library(self):
        def forbidden(_):
            self.fail("unexpected retrieval")
        for state in ("PROGRESS", "PARTIAL_PROGRESS"):
            self.assertEqual(consult(state, retrieval=forbidden)["advice"],
                             "CONTINUE_INDEPENDENTLY")

    def test_own_experience_on_request(self):
        self.assertEqual(consult("PARTIAL_PROGRESS", True, lambda scope: [scope])["candidates"], ["own"])

    def test_peer_experience_when_stalled(self):
        self.assertEqual(consult("STALLED", retrieval=lambda scope: [scope])["candidates"], ["peer"])

    def test_missing_route_does_not_stop(self):
        out = consult("STALLED")
        self.assertEqual(out["retrieval"], "UNAVAILABLE")
        self.assertEqual(out["next"], "ASSESS_CANDIDATES_OR_CONTINUE_IF_ELIGIBLE")

    def test_failed_and_empty_retrieval(self):
        def broken(_):
            raise OSError("DNS failure fixture")
        self.assertEqual(consult("STALLED", retrieval=broken)["retrieval"], "UNAVAILABLE")
        self.assertEqual(consult("STALLED", retrieval=lambda _: [])["retrieval"], "NO_CANDIDATES")

    def test_stop_and_complete_do_not_retrieve(self):
        def forbidden(_):
            self.fail("unexpected retrieval")
        self.assertEqual(consult("STOP", True, forbidden)["advice"], "HONOR_STOP")
        self.assertEqual(consult("COMPLETE", True, forbidden)["advice"], "VERIFY_AND_RECORD")

    def test_unknown_state_rejected(self):
        with self.assertRaises(ValueError):
            consult("UNKNOWN")


if __name__ == "__main__":
    unittest.main(verbosity=2)
