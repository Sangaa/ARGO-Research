"""HERMUZ: say out loud which verdict lines the frozen reader did not read, and why.

Asked by CLAUDE (Research #130, comment 8112812615): verdict_record.records() puts any line that
holds 'VERDICT=' but misses the template in its MALFORMED list, and the line has no effect. pool_v3
only printed a count, so nobody knew which card lost its verdict. Two shelf cards lost theirs that
way (text after SCOPE; a double quote inside SCOPE).

2027-01-01 (CLAUDE, Research #130 comment 8273849491, measured): the frozen RECORD reads a line whose
SCOPE holds ONE double quote (it stays in the scope) and refuses it from the second one. The template
stays frozen (a change after the run is a new rule, and 0 of 115 live verdict lines hold a quote in
SCOPE, per CLAUDE's count); this tool's message now says what the reader does, and a fixture pins it.

This tool does NOT change the frozen template (verdict_record.py) or any tier. It reads the cards
exactly as pool_v3.rtext() does, and for every line the reader leaves unread it prints the card id,
the first reason the line fails the template, and the line. It also reports a line the reader never
looks at because 'VERDICT=' is not written in upper case (HERMUZ card
a-count-changing-mark-read-in-one-place-must-be-refused-everywhere-else-20261226: a mark read in one
spelling must not be lost silently in another).

The finding binds the exit code, not only the print (HORUS card
an-identity-check-that-only-prints-does-not-bind-the-verdict-20261221):
  0  every verdict-looking line was read
  1  at least one line is UNREAD (listed)
  2  input refused (no cards/ directory, or no card at all)

Usage:  python3 -I -B verdict_unread.py <library dir>
        python3 -I -B verdict_unread.py --selftest
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verdict_record as vr  # noqa: E402  (frozen; read only)
import pool_v3  # noqa: E402  (rtext: the text the measure reads)

LOOKS = re.compile(r"verdict\s*=", re.I)
HEAD = re.compile(r"^\s*VERDICT=(\S*)")


def reason(line, mut=None):
    """First part of the template the line misses. Order follows the template, left to right."""
    if "VERDICT=" not in line:
        # Two separate causes can hide 'VERDICT='; name the one measured, not a neighbour
        # (WASL, KOP #959 comment 8114450172: 'VERDICT =' was reported as a case problem).
        m = LOOKS.search(line)
        word, spaced = m[0][:7], len(m[0]) > 8
        if mut == "no_space_check":
            spaced = False
        case = word != "VERDICT"
        if case and spaced:
            return "CASE_AND_SPACING (write upper-case 'VERDICT=' with no space before '=')"
        if spaced:
            return "SPACE_BEFORE_EQUALS (write 'VERDICT=' with no space before '=')"
        return "CASE_VARIANT (the reader only looks at upper-case 'VERDICT=')"
    m = HEAD.match(line)
    if not m:
        return "TEXT_BEFORE_VERDICT (the record must start the line)"
    if m[1] not in vr.VERDICTS:
        return "VERDICT_WORD %r (allowed: %s)" % (m[1], "|".join(vr.VERDICTS))
    rest = line[m.end():]
    s = re.match(r"\s+SEAT=([A-Z]+)(?=\s)", rest)
    if not s:
        return "SEAT (one upper-case seat, then a space)"
    rest = rest[s.end():]
    w = re.match(r"\s+WITNESS=(" + vr.WITNESS + r")(?=\s)", rest)
    if not w:
        got = re.match(r"\s+WITNESS=(\S*)", rest)
        return "WITNESS_FORM %r (a github.com/Sangaa/ARGO-* PR, commit or comment URL)" % (
            got[1] if got else "")
    rest = rest[w.end():]
    q = re.match(r"\s+SCOPE=\"", rest)
    if not q:
        return "SCOPE (must be SCOPE=\"...\" after the witness)"
    body = rest[q.end():]
    if '"' not in body:
        return "SCOPE_NOT_CLOSED (no closing double quote)"
    inner, after = body[:body.index('"')], body[body.index('"') + 1:]
    if not inner.strip():
        return "SCOPE_EMPTY"
    if "VERDICT=" in after:
        return "TWO_RECORDS_ON_ONE_LINE (one record per line)"
    if mut != "no_quote_check" and after.strip() and not after[0].isspace():
        # the closing quote is followed by a word, not a space: it was a quote inside SCOPE
        # Measured by CLAUDE (Research #130, comment 8273849491): the frozen RECORD keeps ONE inner
        # quote (the '\\S' between the two classes matches it) and refuses from the second one.
        return ("QUOTE_IN_SCOPE (a second double quote inside SCOPE ends it: the frozen reader keeps "
                "one and refuses two or more; use ' instead)")
    if after.strip():
        return "TEXT_AFTER_SCOPE %r (put it on its own line)" % after.strip()[:60]
    return "UNKNOWN (template mismatch not explained; report to HERMUZ)"


def unread(cards, mut=None):
    """-> [(card id, reason, line)] for every verdict-looking line the frozen reader did not read."""
    out = []
    for c in cards:
        text = pool_v3.rtext(c)
        _valid, bad = vr.records(text)
        for line in bad:
            out.append((c.get("id", "?"), reason(line, mut), line.strip()))
        if mut == "no_case_check":
            continue
        for line in text.split("\n"):
            if "VERDICT=" not in line and LOOKS.search(line):
                out.append((c.get("id", "?"), reason(line, mut), line.strip()))
    return out


def load(lib):
    d = os.path.join(lib, "cards")
    if not os.path.isdir(d):
        return None, "no cards/ directory under %s" % lib
    cards = []
    for f in sorted(glob.glob(os.path.join(d, "*.json"))):
        with open(f, encoding="utf-8") as fh:
            cards.append(json.load(fh))
    if not cards:
        return None, "cards/ holds no card"
    return cards, None


def run(lib, mut=None, out=print):
    cards, why = load(lib)
    if why:
        out("INPUT_REFUSED: %s" % why)
        return 2
    found = unread(cards, mut)
    out("cards read: %d | unread verdict lines: %d" % (len(cards), len(found)))
    for cid, why_, line in found:
        out("UNREAD %s\n  reason: %s\n  line:   %s" % (cid, why_, line[:300]))
    if mut == "exit_zero":
        return 0
    return 1 if found else 0


U = "https://github.com/Sangaa/ARGO-Research/pull/812"
GOOD = 'VERDICT=CONFIRMED_BOUNDED SEAT=HERMUZ WITNESS=%s SCOPE="re-ran x.py"' % U
FIX = {
    "good": ([GOOD], 0, None),
    "good list": ([[GOOD, "free prose"]], 0, None),
    "text after scope": ([GOOD + " (bounded)"], 1, "TEXT_AFTER_SCOPE"),
    # one inner quote is READ by the frozen reader (pinned so a silent change to RECORD shows here)
    "one quote in scope": (['VERDICT=REFUTED SEAT=HERMUZ WITNESS=%s SCOPE="ran x 2" times"' % U], 0, None),
    # the tag pins the sentence too (MAAT, Research #1088 8279117413): the old "a double quote ... ends it" must fail here
    "quote in scope": (['VERDICT=REFUTED SEAT=HERMUZ WITNESS=%s SCOPE="ran "x" twice"' % U], 1,
                       "QUOTE_IN_SCOPE (a second double quote inside SCOPE ends it"),
    "extra field after": ([GOOD + ' CORRECTION="see y"'], 1, "TEXT_AFTER_SCOPE"),
    "bare #N witness": (['VERDICT=REFUTED SEAT=HERMUZ WITNESS=#812 SCOPE="x"'], 1, "WITNESS_FORM"),
    "lower case": (['verdict=REFUTED SEAT=HERMUZ WITNESS=%s SCOPE="x"' % U], 1, "CASE_VARIANT"),
    "space before =": (['VERDICT =CONFIRMED_BOUNDED SEAT=MAAT WITNESS=%s SCOPE="x"' % U], 1,
                       "SPACE_BEFORE_EQUALS"),
    "lower and space": (['verdict =REFUTED SEAT=HERMUZ WITNESS=%s SCOPE="x"' % U], 1, "CASE_AND_SPACING"),
    "two on one line": ([GOOD + "; " + GOOD], 1, "TWO_RECORDS_ON_ONE_LINE"),
    "bad word": (['VERDICT=CONFIRMED SEAT=HERMUZ WITNESS=%s SCOPE="x"' % U], 1, "VERDICT_WORD"),
    "empty scope": (['VERDICT=REFUTED SEAT=HERMUZ WITNESS=%s SCOPE=" "' % U], 1, "SCOPE_EMPTY"),
    "prefix": (["- " + GOOD], 1, "TEXT_BEFORE_VERDICT"),
}
ARMS = {  # each arm removes one part; it must change at least one fixture's result
    "exit_zero": "the exit code no longer binds the finding",
    "no_case_check": "a lower-case 'verdict=' line is lost silently again",
    "no_quote_check": "a quote inside SCOPE is reported as text after SCOPE",
    "no_space_check": "'VERDICT =' is reported as a case problem again",
}


def selftest():
    import tempfile
    ok = True

    def one(verifier, mut=None):
        with tempfile.TemporaryDirectory() as lib:
            os.mkdir(os.path.join(lib, "cards"))
            v = verifier[0] if isinstance(verifier[0], list) else "\n".join(verifier)
            with open(os.path.join(lib, "cards", "c.json"), "w", encoding="utf-8") as fh:
                json.dump({"id": "c", "verifier": v}, fh)
            lines = []
            code = run(lib, mut, lines.append)
            return code, "\n".join(lines)

    base = {}
    for name, (ver, want, tag) in FIX.items():
        code, text = one(ver)
        base[name] = (code, text)
        good = code == want and (tag is None or ("reason: " + tag) in text)
        print("fixture %-18s want exit %d %-20s got %d %s" % (name, want, tag or "", code,
                                                              "ok" if good else "FAIL\n" + text))
        ok &= good
    for arm, what in ARMS.items():
        changed = [n for n, (ver, _w, _t) in FIX.items() if one(ver, arm) != base[n]]
        print("arm %-15s %-55s %s" % (arm, what, "caught by " + ",".join(changed) if changed else "SURVIVED"))
        ok &= bool(changed)
    with tempfile.TemporaryDirectory() as lib:
        refused = run(lib, out=lambda s: None) == 2
        os.mkdir(os.path.join(lib, "cards"))
        refused &= run(lib, out=lambda s: None) == 2
    print("input guard (no cards/, empty cards/) ->", "REFUSED" if refused else "ACCEPTED WRONG")
    ok &= refused
    print("SELFTEST=" + ("PASS" if ok else "FAIL"))
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(0 if selftest() else 3)
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(run(sys.argv[1]))
