#!/usr/bin/env python3
"""Shows horus_r31_probe_687_guard_parts.py can fail in each direction it claims.

SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round,
SESSION_ID=HORUS-4404483d62ae4288963bba21e282a70b (self-claimed).

V1 weak test: T2's body is disabled (its assertion replaced by a no-op, the test keeps its
   name so it still runs). Under M2 the probe must now see NO red test and judge DIFFERS.
V2 wrong expectation: M3's real outcome compared against {T2: FAIL} must judge DIFFERS
   (the classifier reads which test went red, not merely that one did).
V3 crash is not a kill: the crash arm's outcome compared against a single-kill expectation
   must judge DIFFERS (Library card a-crashed-mutant-is-not-a-caught-mutation-20261218).
V4 unknown replacement: an edit whose old text is absent must raise (probe exit 2), not run.
Exit 0 all four behave as stated; 1 otherwise.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import horus_r31_probe_687_guard_parts as P  # noqa: E402

ARM = {name: (edits, rc, bad) for name, edits, rc, bad in P.ARMS}


def judged_as_frozen(rc, ran, bad, rc_exp, bad_exp):
    return rc == rc_exp and ran == P.TOTAL and bad == bad_exp


def main():
    results = []
    weaken = [("""        with self.assertRaisesRegex(ValueError, '^corpus identity mismatch$'):
            L.search_receipt(QUERY, HIT, source=self.src)

    def test_registered_blob""", """        if False:
            L.search_receipt(QUERY, HIT, source=self.src)

    def test_registered_blob""")]
    rc, ran, bad = P.run("M2_blob_part_removed", ARM["M2_blob_part_removed"][0], weaken)
    v1 = not judged_as_frozen(rc, ran, bad, 1, {P.T2: "FAIL"}) and bad == {}
    results.append(("V1_weak_test_survives_M2", v1, "rc=%d red=%d" % (rc, len(bad))))

    rc, ran, bad = P.run("M3_id_part_removed", ARM["M3_id_part_removed"][0])
    v2 = not judged_as_frozen(rc, ran, bad, 1, {P.T2: "FAIL"}) and judged_as_frozen(rc, ran, bad, 1, {P.T3: "FAIL"})
    results.append(("V2_wrong_test_named", v2, "red=%s" % sorted(bad)))

    rc, ran, bad = P.run("C_crash_control", ARM["C_crash_control"][0])
    v3 = not any(judged_as_frozen(rc, ran, bad, 1, e) for e in ({P.T1: "FAIL"}, {P.T2: "FAIL"}, {P.T3: "FAIL"}))
    results.append(("V3_crash_not_a_kill", v3, "red=%d kinds=%s" % (len(bad), sorted(set(bad.values())))))

    try:
        P.run("M9_absent", [("this text is not in the subject", "x")])
        v4 = False
    except LookupError:
        v4 = True
    results.append(("V4_absent_edit_refused", v4, ""))

    for name, ok, note in results:
        print("%-26s %s %s" % (name, "BEHAVES" if ok else "BROKEN", note))
    bad_count = sum(1 for _, ok, _ in results if not ok)
    print("VALIDATE %s (%d of %d)" % ("PASS" if not bad_count else "FAIL", len(results) - bad_count, len(results)))
    return 0 if not bad_count else 1


if __name__ == "__main__":
    sys.exit(main())
