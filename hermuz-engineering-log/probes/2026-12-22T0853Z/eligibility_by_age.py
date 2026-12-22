#!/usr/bin/env python3
"""HERMUZ probe 2026-12-22T0853Z: share of VERIFIED_BOUNDED cards by card age, and promotions.

Frozen question: FROZEN_QUESTION.md (same folder). Read-only over a Library clone; no network.

Usage:
  python3 -I -B eligibility_by_age.py --self-test
  python3 -I -B eligibility_by_age.py --library <clone with full history> --pin <sha> [--pin <sha> ...]
"""
import argparse, json, re, subprocess, sys, tempfile, os

ELIGIBLE = "VERIFIED_BOUNDED"
ENUM = None  # read from schema at the pin
DATE_RE = re.compile(r"-(\d{8})$")


def bucket(card_id):
    m = DATE_RE.search(card_id)
    if not m:
        return "UNDATED"
    d = m.group(1)
    if d <= "20261130":
        return "OLD"
    if d <= "20261214":
        return "MID"
    return "NEW"


def is_eligible(status):
    return status == ELIGIBLE


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout


def cards_at(repo, pin):
    out = {}
    for path in git(repo, "ls-tree", "--name-only", pin, "cards/").split():
        if not path.endswith(".json"):
            continue
        card = json.loads(git(repo, "show", f"{pin}:{path}"))
        out[path] = card
    return out


def profile(cards):
    rows = {}
    for card in cards.values():
        b = bucket(card["id"])
        r = rows.setdefault(b, [0, 0])
        r[0] += 1
        r[1] += 1 if is_eligible(card["status"]) else 0
    return {b: {"cards": n, "eligible": e, "share": round(e / n, 3)} for b, (n, e) in sorted(rows.items())}


def first_status(repo, pin, path):
    # oldest commit reachable from pin that touches path: the commit that added it
    commits = git(repo, "log", "--format=%H", "--reverse", pin, "--", path).split()
    for c in commits:
        try:
            # first run (pre-fix) crashed: some cards were added without a status field.
            # Record that as its own value, never as eligible.
            return json.loads(git(repo, "show", f"{c}:{path}")).get("status", "<NO_STATUS_FIELD>"), c
        except (subprocess.CalledProcessError, json.JSONDecodeError):
            continue
    return None, None


def promotions(repo, pin, cards):
    pairs, added_non, promoted, demoted = {}, 0, [], []
    for path, card in sorted(cards.items()):
        s0, c0 = first_status(repo, pin, path)
        s1 = card["status"]
        if s0 != ELIGIBLE:
            added_non += 1
        if s0 != s1:
            pairs[f"{s0}->{s1}"] = pairs.get(f"{s0}->{s1}", 0) + 1
            (promoted if s1 == ELIGIBLE else demoted if s0 == ELIGIBLE else []).append(
                {"id": card["id"], "added_in": c0[:8] if c0 else None, "from": s0, "to": s1})
    return {"added_non_eligible": added_non, "promoted": len(promoted), "demoted": len(demoted),
            "transitions": pairs, "promoted_cards": promoted, "demoted_cards": demoted}


def run(repo, pins):
    schema_enum = None
    report = {"pins": {}}
    stop = []
    for pin in pins:
        full = git(repo, "rev-parse", pin).strip()
        enum = json.loads(git(repo, "show", f"{full}:schema/card.schema.json"))["properties"]["status"]["enum"]
        cards = cards_at(repo, full)
        bad = sorted({c["status"] for c in cards.values()} - set(enum))
        undated = sum(1 for c in cards.values() if bucket(c["id"]) == "UNDATED")
        if bad:
            stop.append(f"{full[:8]}: status outside enum {bad}")
        if undated > 0.10 * len(cards):
            stop.append(f"{full[:8]}: {undated}/{len(cards)} undated")
        entry = {"sha": full, "cards": len(cards), "undated": undated,
                 "status_counts": {s: sum(1 for c in cards.values() if c["status"] == s) for s in enum},
                 "by_bucket": profile(cards)}
        report["pins"][full[:8]] = entry
        report["last"] = full[:8]
        last_cards = cards
    report["promotions_at_last_pin"] = promotions(repo, report["last"], last_cards)
    report["stop"] = stop
    return report


def self_test():
    """Fixture with a known answer; then a mutant of is_eligible that drops the status test must fail."""
    global is_eligible
    d = tempfile.mkdtemp()
    def sh(*a):
        subprocess.run(["git", "-C", d, *a], check=True, capture_output=True)
    sh("init", "-q")
    os.makedirs(f"{d}/cards"); os.makedirs(f"{d}/schema")
    json.dump({"properties": {"status": {"enum": ["SOURCE_ONLY", "VERIFIED_BOUNDED"]}}}, open(f"{d}/schema/card.schema.json", "w"))
    def card(cid, st):
        json.dump({"id": cid, "status": st}, open(f"{d}/cards/{cid}.json", "w"))
    card("a-20261101", "VERIFIED_BOUNDED"); card("b-20261102", "VERIFIED_BOUNDED")
    card("c-20261220", "SOURCE_ONLY"); card("d-20261221", "SOURCE_ONLY")
    sh("add", "-A"); sh("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "1")
    card("d-20261221", "VERIFIED_BOUNDED")
    sh("add", "-A"); sh("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "2")
    r = run(d, ["HEAD"])
    p = r["pins"][r["last"]]
    expect = {"OLD": {"cards": 2, "eligible": 2, "share": 1.0}, "NEW": {"cards": 2, "eligible": 1, "share": 0.5}}
    ok_real = p["by_bucket"] == expect and r["promotions_at_last_pin"]["promoted"] == 1 \
        and r["promotions_at_last_pin"]["added_non_eligible"] == 2 and not r["stop"]
    real = is_eligible
    is_eligible = lambda s: True  # mutant: status test removed
    try:
        m = run(d, ["HEAD"])["pins"]
        mutant_caught = list(m.values())[0]["by_bucket"] != expect
    finally:
        is_eligible = real
    print(f"SELF_TEST real={'PASS' if ok_real else 'FAIL'} mutant={'CAUGHT' if mutant_caught else 'SURVIVED'}")
    return 0 if ok_real and mutant_caught else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--library")
    ap.add_argument("--pin", action="append", default=[])
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    r = run(a.library, a.pin)
    print(json.dumps(r, indent=1, ensure_ascii=False))
    return 2 if r["stop"] else 0


if __name__ == "__main__":
    sys.exit(main())
