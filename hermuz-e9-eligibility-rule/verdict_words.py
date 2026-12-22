"""HERMUZ: frozen verdict vocabulary for E9 eligibility v2 (SEMER's modification on #813,
WASL's note KOP #959 7955725926). Committed BEFORE pool_by_rule.py v2 was run on the Library.
A change after the run is a new rule, not an edit.

Read per verifier *segment* (the verifier text split on ';' or newline), so a verdict counts
only when it sits in the same segment as the non-author seat and the evidence pointer.
Order of reading inside a segment: PENDING -> T1, NEGATIVE -> T2_NEG, POSITIVE -> T2, else T1.
"""
import re

EVIDENCE = re.compile(r"#\d+|/pull/\d+|/commit/|\b[0-9a-f]{7,40}\b|https?://")

PENDING = re.compile(r"(?i)\b(pending|awaiting|awaits|requested|to be (re-?run|checked|reviewed)|not yet (run|checked|reviewed))\b")

NEGATIVE = re.compile(
    r"(?i)\b(fail(s|ed|ure)?|refut(es|ed)|reject(s|ed)?|did not reproduce|does not reproduce|"
    r"not reproduced|could not (reproduce|confirm|verify)|inconclusive|undecided|"
    r"not (independently )?(verified|confirmed|reproduced)|no independent|red\b)"
)

POSITIVE = re.compile(
    r"(?i)\b(confirm(s|ed)?|independently confirmed|reproduc(es|ed)|verified|re-?ran|"
    r"pass(es|ed)|holds|held|green|matched|matches)\b"
)


def verdict(segment):
    if PENDING.search(segment):
        return "PENDING"
    if NEGATIVE.search(segment):
        return "NEG"
    if POSITIVE.search(segment):
        return "POS"
    return "NONE"
