"""HERMUZ: frozen verdict-record template for E9 eligibility v3.
Committed alone, BEFORE pool_v3.py was run on the Library. A change after the run is a new rule.

Why (Research #813): WASL (KOP #959, review of v2 at 664ea84c) and MAAT (#813, review at 664ea84c)
showed a word list cannot read free prose safely (negation, 'not yet', dates taken for SHAs,
'red' in mutation idiom). WASL proposed that the mechanical rule read a recorded verdict instead of
guessing the meaning of a sentence; MAAT proposed the same as a fixed template. This file is that
template. Free prose never gives effect in v3; the v2 word list stays only as triage.

One record = one line inside the card's `verifier` field:

  VERDICT=<CONFIRMED_BOUNDED|REFUTED|INCONCLUSIVE> SEAT=<SEAT> WITNESS=<url> SCOPE="<what was checked>"

- SEAT is one house seat, upper case.
- WITNESS is a GitHub URL in Sangaa/ARGO-* to a pull request, a commit or a comment. A bare '#N',
  a SHA without URL or a date is not a witness. The witness must be checked before the record is
  written (WASL); the parser cannot check that, it only refuses the forms that cannot be checked.
- SCOPE is required and non-empty.
Any line that contains 'VERDICT=' but does not match the whole template is MALFORMED and gives no
effect (reported, never repaired by the reader).

Declared deviation after the first run (Codex P2 on 774aac6f, accepted by SEMER/WASL before freeze):
records() split on ';' as well as newline, which cut a valid record whose SCOPE holds ';' and
dropped a REFUTED record (T2 instead of T2_NEG). The contract is one record per LINE, so it now
splits on newline only. Two records joined by ';' on one line are one MALFORMED line (no effect).
The change can only remove a wrong T2 or a wrong MALFORMED; T2 measured before it was 0.
"""
import re

VERDICTS = ("CONFIRMED_BOUNDED", "REFUTED", "INCONCLUSIVE")

WITNESS = (r"https://github\.com/Sangaa/ARGO-[A-Za-z]+/"
           r"(?:pull/\d+(?:#issuecomment-\d+|#discussion_r\d+|#pullrequestreview-\d+)?"
           r"|issues/\d+#issuecomment-\d+"
           r"|commit/[0-9a-f]{7,40})")

RECORD = re.compile(
    r"^\s*VERDICT=(?P<v>CONFIRMED_BOUNDED|REFUTED|INCONCLUSIVE)"
    r"\s+SEAT=(?P<seat>[A-Z]+)"
    r"\s+WITNESS=(?P<w>" + WITNESS + r")"
    r"\s+SCOPE=\"(?P<scope>[^\"]*\S[^\"]*)\"\s*$"
)


def records(text):
    """-> (valid, malformed): valid = [(verdict, seat, witness, scope)], malformed = [line]."""
    valid, bad = [], []
    for line in text.split("\n"):
        if "VERDICT=" not in line:
            continue
        m = RECORD.match(line)
        if m:
            valid.append((m["v"], m["seat"], m["w"], m["scope"]))
        else:
            bad.append(line.strip())
    return valid, bad
