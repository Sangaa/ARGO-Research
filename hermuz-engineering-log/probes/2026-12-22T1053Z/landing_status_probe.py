#!/usr/bin/env python3
"""HERMUZ probe 2026-12-22T1053Z: promotions counted at landing on main (first-parent).

Answers MAAT's note on Research #808: the 0853Z `first_status` reads the oldest commit that
touches a card, which may be on a PR branch, so its "promoted" is an upper bound.
This probe imports the 0853Z tool unchanged and swaps only `first_status` for a
first-parent version. Frozen question: FROZEN_QUESTION.md (same folder).

Usage:
  python3 -I -B landing_status_probe.py --self-test
  python3 -I -B landing_status_probe.py --library <non-shallow clone> --pin <sha>
"""
import argparse, importlib.util, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_TOOL = os.path.join(HERE, "..", "2026-12-22T0853Z", "eligibility_by_age.py")
spec = importlib.util.spec_from_file_location("eba0853", OLD_TOOL)
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
OLD_FIRST_STATUS = E.first_status
FIRST_PARENT_ARGS = ["--first-parent"]


def first_status_fp(repo, pin, path):
    commits = E.git(repo, "log", *FIRST_PARENT_ARGS, "--format=%H", "--reverse", pin, "--", path).split()
    for c in commits:
        try:
            return json.loads(E.git(repo, "show", f"{c}:{path}")).get("status", "<NO_STATUS_FIELD>"), c
        except (subprocess.CalledProcessError, json.JSONDecodeError):
            continue
    return None, None


def promotions_with(repo, pin, rule):
    E.first_status = rule
    try:
        cards = E.cards_at(repo, pin)
        return E.promotions(repo, pin, cards), cards
    finally:
        E.first_status = OLD_FIRST_STATUS


def run(repo, pin):
    full = E.git(repo, "rev-parse", pin).strip()
    shallow = E.git(repo, "rev-parse", "--is-shallow-repository").strip() == "true"
    fp, cards = promotions_with(repo, full, first_status_fp)
    old, _ = promotions_with(repo, full, OLD_FIRST_STATUS)
    unresolved = sorted(p for p in cards if first_status_fp(repo, full, p)[1] is None)
    old_ids = {c["id"] for c in old["promoted_cards"]}
    fp_ids = {c["id"] for c in fp["promoted_cards"]}
    stop = []
    if shallow:
        stop.append("library clone is shallow")
    if unresolved:
        stop.append(f"{len(unresolved)} cards without a first-parent commit")
    if fp["promoted"] > 3:
        stop.append(f"P1 failed: {fp['promoted']} > 3")
    return {"sha": full, "cards": len(cards), "shallow": shallow, "unresolved": unresolved,
            "first_parent": fp, "rule_0853Z": {k: old[k] for k in ("added_non_eligible", "promoted", "demoted", "transitions")},
            "promoted_only_in_0853Z_rule": sorted(old_ids - fp_ids),
            "promoted_only_in_first_parent_rule": sorted(fp_ids - old_ids),
            "stop": stop}


def fixture(in_pr):
    """MAAT's F1 (in_pr=True) and F2 (in_pr=False), rebuilt here."""
    d = tempfile.mkdtemp()
    g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                  check=True, capture_output=True)
    g("init", "-q", "-b", "main")
    os.makedirs(f"{d}/cards"); os.makedirs(f"{d}/schema")
    json.dump({"properties": {"status": {"enum": ["SOURCE_ONLY", "VERIFIED_BOUNDED"]}}},
              open(f"{d}/schema/card.schema.json", "w"))
    w = lambda st: json.dump({"id": "x-20261220", "status": st}, open(f"{d}/cards/x-20261220.json", "w"))
    open(f"{d}/README", "w").write("r"); g("add", "-A"); g("commit", "-qm", "base")
    if in_pr:
        g("checkout", "-qb", "pr")
    w("SOURCE_ONLY"); g("add", "-A"); g("commit", "-qm", "add")
    w("VERIFIED_BOUNDED"); g("add", "-A"); g("commit", "-qm", "verify")
    if in_pr:
        g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge pr", "pr")
    return d


def self_test():
    global FIRST_PARENT_ARGS
    f1, f2 = fixture(True), fixture(False)
    p = lambda repo, rule: promotions_with(repo, "HEAD", rule)[0]["promoted"]
    checks = {
        "F1_first_parent=0": p(f1, first_status_fp) == 0,
        "F1_rule0853Z=1": p(f1, OLD_FIRST_STATUS) == 1,
        "F2_first_parent=1": p(f2, first_status_fp) == 1,
        "F2_rule0853Z=1": p(f2, OLD_FIRST_STATUS) == 1,
    }
    real = FIRST_PARENT_ARGS
    FIRST_PARENT_ARGS = []  # mutant: --first-parent removed
    try:
        mutant_caught = p(f1, first_status_fp) != 0
    finally:
        FIRST_PARENT_ARGS = real
    ok = all(checks.values())
    print(f"SELF_TEST real={'PASS' if ok else 'FAIL'} {checks} mutant_no_first_parent={'CAUGHT' if mutant_caught else 'SURVIVED'}")
    return 0 if ok and mutant_caught else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--library")
    ap.add_argument("--pin")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    r = run(a.library, a.pin)
    print(json.dumps(r, indent=1, ensure_ascii=False))
    return 2 if r["stop"] else 0


if __name__ == "__main__":
    sys.exit(main())
