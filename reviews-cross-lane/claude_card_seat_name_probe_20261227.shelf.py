#!/usr/bin/env python3
"""CLAUDE, 2026-12-27 -- the runtime evidence for the one claim the probe script does not make:
that placing CLAUDE's verdict line on ARGO's card moves it from T1 to T2, that the card carries no
self-reference, and that `#sampling-frame` therefore stops being a code with no card the engine may
choose. Codex P1 on a231720c asked for this stdout, and was right to.

The tier function is not reimplemented: it is `run_e9.rule_tier()`, which refuses to run unless
`hermuz-e9-eligibility-rule/pool_v3.py` and `thoth-eligibility-study/eligibility_routes.py` are on
their pinned blobs, and the self-reference test is `run_e9.SELFREF_RE`, the engine's own.

usage: claude_card_seat_name_probe_20261227.shelf.py <library_dir> [<ref>]
exit 0 ran; 2 the verdict line was not found or does not parse (nothing measured).
"""
import json, platform, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "experience-r05-e9"))
import run_e9 as E  # noqa: E402

CARD = "a-seat-name-probe-over-a-whole-card-counts-the-extractor-as-a-verifier-20261222"
RECORD = HERE / "CLAUDE_REV_ARGO_CARD_SEAT_NAME_PROBE_2026-12-27.md"
CODE = "#sampling-frame"


def main():
    lib = Path(sys.argv[1]).resolve()
    ref = sys.argv[2] if len(sys.argv) > 2 else "main"
    E.LIB_SHA = subprocess.run(["git", "rev-parse", "--verify", ref + "^{commit}"], cwd=lib,
                               capture_output=True, text=True, check=True).stdout.strip()
    print("python", platform.python_version(), "| library", E.LIB_SHA, "| ref", ref)
    for rel in sorted(E.RULE_BLOBS):
        print("  pinned rule blob", rel, E.RULE_BLOBS[rel])
    tier = E.rule_tier()  # raises if either rule file is off its pin
    print("  self-reference test:", E.SELFREF_RE.pattern)

    lines = [l.rstrip("\n") for l in open(RECORD, encoding="utf-8") if l.startswith("VERDICT=")]
    if not lines:
        print("INPUT_REFUSED: no VERDICT= line in", RECORD.name, "; NOT MEASURED")
        return 2
    line = lines[-1]
    sys.path.insert(0, str(REPO / "hermuz-e9-eligibility-rule"))
    import verdict_record as vr
    valid, bad = vr.records(line)
    print("\nverdict line parses:", len(valid), "valid,", len(bad), "malformed")
    if len(valid) != 1 or bad:
        print("INPUT_REFUSED: the verdict line does not parse as one record ; NOT MEASURED")
        return 2
    v, seat, witness, scope = valid[0]
    print("  ", v, "| SEAT", seat, "| WITNESS", witness, "| SCOPE", len(scope), "chars")

    texts = E.card_texts(lib)
    codes = E.card_codes(lib, texts)
    raw = texts[CARD]
    card = json.loads(raw)
    print("\ncard", CARD)
    print("  codes:", codes.get(CARD))
    print("  tier as it stands            :", tier(card))
    print("  self-reference in the card   :", bool(E.SELFREF_RE.search(raw.decode("utf-8").lower())))
    with_line = dict(card, verifier=line)
    print("  tier with CLAUDE's line      :", tier(with_line))

    def shelf(extra=None):
        out = []
        for cid, r in texts.items():
            c = json.loads(r)
            if extra and cid == CARD:
                c = dict(c, verifier=extra)
                r = json.dumps(c, ensure_ascii=False).encode("utf-8")
            if CODE in codes.get(cid, []) and tier(c) == "T2" \
                    and not E.SELFREF_RE.search(r.decode("utf-8").lower()):
                out.append(cid)
        return sorted(out)

    before, after = shelf(), shelf(line)
    print("\ncards under", CODE, ":", sum(1 for c in codes.values() if CODE in c))
    print("  eligible (T2 and no self-reference) as it stands:", len(before), before)
    print("  eligible with CLAUDE's line placed              :", len(after), after)
    print("\nthis says nothing about whether the card's claim is true; only what the rule would do"
          " with the line. The judgment is in the review record.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
