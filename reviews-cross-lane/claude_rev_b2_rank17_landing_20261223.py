#!/usr/bin/env python3
"""CLAUDE verifier probe, batch 2 rank 17 — MAAT's card
`the-oldest-commit-touching-a-path-is-not-its-state-at-landing-20261222`.

CLAUDE is not the card's author and did not open HORUS's outside check, so the
route in the card is re-run here rather than cited.

What it measures, in order (expectations frozen and hashed before the first run):
  0  source binding: the published probe at live main is the blob #810 merged.
  1  baseline: the published probe's own --self-test, unchanged, in its own layout.
     If this does not reproduce, the probe exits 2 UNVERIFIED and scores nothing.
  2  the author's mutant (--first-parent dropped) on MAAT's F1.
  3  the card's route on the Library at the card's pin, both rules side by side.
  4  independent re-measure of the outside check's "4 of 242 cards land
     differently under the two rules", per card, with the eligibility of each.
  5  NEW ARMS the card lists as not tested: squash merge, fast-forward merge,
     and a card renamed in a later PR.

Usage: python3 -I -B claude_rev_b2_rank17_landing_20261223.py <research_root> <library_root> <pin>
"""
import hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile

EXPECT = {
    "A0_probe_blob_at_live_main_equals_blob_merged_by_810": True,
    "A1_published_self_test_rc": 0,
    "A1_published_self_test_all_checks_true": True,
    "A2_author_mutant_no_first_parent_on_F1": "CAUGHT",
    "A3_pin_stop_list_empty": True,
    "A3_first_parent_promoted_le_3": True,
    "A4_cards_with_different_landing_status": "NOT PREDICTED (re-measure of 4/242)",
    "A5_squash_two_rules_agree": True,
    "A5_ff_only_two_rules_agree": True,
    "A5_rename_real_promotion_seen_by_either_rule": False,
}
EXPECT_SHA = hashlib.sha256(json.dumps(EXPECT, sort_keys=True).encode()).hexdigest()

RESEARCH, LIBRARY, PIN = sys.argv[1], sys.argv[2], sys.argv[3]
PROBE_REL = "hermuz-engineering-log/probes/2026-12-22T1053Z/landing_status_probe.py"
MERGE_810 = "671c2075"


def git(repo, *a, check=True):
    return subprocess.run(["git", "-C", repo, *a], check=check, capture_output=True, text=True).stdout


def load(path):
    spec = importlib.util.spec_from_file_location("lsp_" + os.path.basename(path), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def fixture(kind):
    """kind: squash | ff | rename.  Same card shape as MAAT's F1/F2."""
    d = tempfile.mkdtemp()
    g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                  check=True, capture_output=True)
    g("init", "-q", "-b", "main")
    os.makedirs(f"{d}/cards"); os.makedirs(f"{d}/schema")
    json.dump({"properties": {"status": {"enum": ["SOURCE_ONLY", "VERIFIED_BOUNDED"]}}},
              open(f"{d}/schema/card.schema.json", "w"))
    w = lambda name, st: json.dump({"id": "x-20261220", "status": st}, open(f"{d}/cards/{name}", "w"))
    open(f"{d}/README", "w").write("r"); g("add", "-A"); g("commit", "-qm", "base")
    if kind in ("squash", "ff"):
        g("checkout", "-qb", "pr")
        w("x-20261220.json", "SOURCE_ONLY"); g("add", "-A"); g("commit", "-qm", "add")
        w("x-20261220.json", "VERIFIED_BOUNDED"); g("add", "-A"); g("commit", "-qm", "verify")
        g("checkout", "-q", "main")
        if kind == "squash":
            g("merge", "--squash", "pr"); g("commit", "-qm", "squash pr")
        else:
            g("merge", "--ff-only", "-q", "pr")
    else:  # rename: lands SOURCE_ONLY, then a later PR renames it and promotes it
        g("checkout", "-qb", "pr1")
        w("x-20261220.json", "SOURCE_ONLY"); g("add", "-A"); g("commit", "-qm", "add")
        g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge pr1", "pr1")
        g("checkout", "-qb", "pr2")
        g("mv", "cards/x-20261220.json", "cards/x-renamed-20261220.json")
        w("x-renamed-20261220.json", "VERIFIED_BOUNDED"); g("add", "-A"); g("commit", "-qm", "rename+verify")
        g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge pr2", "pr2")
    return d


def main():
    out = {"expectations_sha256": EXPECT_SHA, "expectations": EXPECT}
    print("EXPECTATIONS frozen sha256 =", EXPECT_SHA)

    # --- arm 0: source binding -------------------------------------------------
    live_blob = git(RESEARCH, "rev-parse", f"HEAD:{PROBE_REL}").strip()
    merged_blob = git(RESEARCH, "rev-parse", f"{MERGE_810}:{PROBE_REL}", check=False).strip()
    out["A0"] = {"live_main": git(RESEARCH, "rev-parse", "HEAD").strip()[:12],
                 "probe_blob_live": live_blob[:12], "probe_blob_at_810_merge": merged_blob[:12] or None,
                 "equal": bool(merged_blob) and live_blob == merged_blob}
    print("A0 source binding:", json.dumps(out["A0"]))

    # --- arm 1: baseline, published probe unchanged, in its own layout ---------
    probe_abs = os.path.join(RESEARCH, PROBE_REL)
    r = subprocess.run([sys.executable, "-I", "-B", probe_abs, "--self-test"], capture_output=True, text=True)
    checks_ok = "real=PASS" in r.stdout and "mutant_no_first_parent=CAUGHT" in r.stdout
    out["A1"] = {"rc": r.returncode, "stdout": r.stdout.strip(), "all_checks_true": checks_ok}
    print("A1 baseline self-test:", r.returncode, r.stdout.strip())
    if r.returncode != 0 or not checks_ok:
        print("RESULT=UNVERIFIED baseline did not reproduce; nothing scored")
        print(json.dumps(out, indent=1)); return 2

    M = load(probe_abs)

    # --- arm 2: the author's mutant, measured here, not read -------------------
    f1 = M.fixture(True)
    p = lambda repo, rule: M.promotions_with(repo, "HEAD", rule)[0]["promoted"]
    real_args = M.FIRST_PARENT_ARGS
    base_f1 = p(f1, M.first_status_fp)
    M.FIRST_PARENT_ARGS = []
    try:
        mut_f1 = p(f1, M.first_status_fp)
    finally:
        M.FIRST_PARENT_ARGS = real_args
    after_f1 = p(f1, M.first_status_fp)
    out["A2"] = {"F1_unmutated_promoted": base_f1, "F1_mutant_promoted": mut_f1,
                 "F1_unmutated_again_after_restore": after_f1,
                 "verdict": "CAUGHT" if mut_f1 != base_f1 else "SURVIVED"}
    print("A2 author mutant:", json.dumps(out["A2"]))

    # --- arm 3: the card's route on the Library at the card's pin --------------
    res = M.run(LIBRARY, PIN)
    out["A3"] = {"sha": res["sha"][:12], "cards": res["cards"], "shallow": res["shallow"],
                 "stop": res["stop"], "first_parent_promoted": res["first_parent"]["promoted"],
                 "rule_0853Z_promoted": res["rule_0853Z"]["promoted"],
                 "promoted_ids_first_parent": sorted(c["id"] for c in res["first_parent"]["promoted_cards"]),
                 "promoted_only_in_0853Z_rule": res["promoted_only_in_0853Z_rule"],
                 "promoted_only_in_first_parent_rule": res["promoted_only_in_first_parent_rule"]}
    print("A3 pin run:", json.dumps(out["A3"], ensure_ascii=False))

    # --- arm 4: per-card landing difference, re-measured independently ---------
    cards = M.E.cards_at(LIBRARY, res["sha"])
    diff = []
    for path, card in sorted(cards.items()):
        s_fp, c_fp = M.first_status_fp(LIBRARY, res["sha"], path)
        s_old, c_old = M.OLD_FIRST_STATUS(LIBRARY, res["sha"], path)
        if s_fp != s_old:
            diff.append({"id": card["id"], "first_parent": s_fp, "rule_0853Z": s_old,
                         "status_at_pin": card["status"],
                         "eligible_at_pin": card["status"] == "VERIFIED_BOUNDED"})
    out["A4"] = {"cards_scanned": len(cards), "different_landing_status": len(diff),
                 "any_eligible_at_pin": any(d["eligible_at_pin"] for d in diff), "rows": diff}
    print("A4 landing-status differences:", json.dumps({k: v for k, v in out["A4"].items() if k != "rows"}))
    for d in diff:
        print("   ", json.dumps(d, ensure_ascii=False))

    # --- arm 5: new arms the card lists as not tested ---------------------------
    out["A5"] = {}
    for kind in ("squash", "ff", "rename"):
        d = fixture(kind)
        fp = M.promotions_with(d, "HEAD", M.first_status_fp)[0]
        old = M.promotions_with(d, "HEAD", M.OLD_FIRST_STATUS)[0]
        row = {"first_parent_promoted": fp["promoted"], "rule_0853Z_promoted": old["promoted"],
               "agree": fp["promoted"] == old["promoted"],
               "first_parent_transitions": fp["transitions"], "rule_0853Z_transitions": old["transitions"]}
        if kind == "rename":
            row["ground_truth"] = "landed SOURCE_ONLY on main in PR1, promoted in PR2 (a real promotion)"
            row["either_rule_sees_it"] = fp["promoted"] > 0 or old["promoted"] > 0
        out["A5"][kind] = row
        print(f"A5 {kind}:", json.dumps(row, ensure_ascii=False))
        shutil.rmtree(d, ignore_errors=True)

    checks = {
        "A0_probe_blob_at_live_main_equals_blob_merged_by_810": out["A0"]["equal"],
        "A1_published_self_test_rc": out["A1"]["rc"],
        "A1_published_self_test_all_checks_true": out["A1"]["all_checks_true"],
        "A2_author_mutant_no_first_parent_on_F1": out["A2"]["verdict"],
        "A3_pin_stop_list_empty": out["A3"]["stop"] == [],
        "A3_first_parent_promoted_le_3": out["A3"]["first_parent_promoted"] <= 3,
        "A4_cards_with_different_landing_status": EXPECT["A4_cards_with_different_landing_status"],
        "A5_squash_two_rules_agree": out["A5"]["squash"]["agree"],
        "A5_ff_only_two_rules_agree": out["A5"]["ff"]["agree"],
        "A5_rename_real_promotion_seen_by_either_rule": out["A5"]["rename"]["either_rule_sees_it"],
    }
    met = {k: (checks[k] == EXPECT[k]) for k in EXPECT}
    out["expectations_met"] = met
    print("EXPECTATIONS met:", json.dumps(met))
    print("MEASURED:", json.dumps(checks, ensure_ascii=False))
    bad = [k for k, v in met.items() if not v]
    print("RESULT=" + ("ALL_EXPECTATIONS_MET" if not bad else "DEVIATION " + ",".join(bad)))
    print(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
