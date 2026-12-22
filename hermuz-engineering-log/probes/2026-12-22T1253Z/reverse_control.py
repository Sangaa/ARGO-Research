#!/usr/bin/env python3
"""HERMUZ probe 2026-12-22 (14:53 Cairo cycle): reverse control for WASL's note on Research #810.

WASL (KOP #959, comment 7948064153) showed that P1 of the 1053Z frozen question
("the 0853Z count is a deterministic upper bound; any excess means a probe is wrong")
is not a theorem: in the history VB -> SO -> VB (verified on a PR branch, downgraded
before merge, re-verified later on main) the first-parent rule counts a promotion and
the 0853Z rule does not. This probe:
  1. builds that history as fixture F3 and shows first-parent=1 > rule0853Z=0;
  2. adds a control independent of `git log --first-parent -- path`: it walks the
     first-parent chain itself with `rev-parse <c>^1` and reads the tree at each commit;
  3. checks that the independent walker agrees with the 1053Z first-parent rule on
     F1, F2, F3 and on the real Library at a pin;
  4. a mutant walker that follows the last parent instead of the first must be caught.

Usage:
  python3 -I -B reverse_control.py --self-test
  python3 -I -B reverse_control.py --library <non-shallow clone> --pin <sha>
"""
import argparse, importlib.util, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
P1053 = os.path.join(HERE, "..", "2026-12-22T1053Z", "landing_status_probe.py")
spec = importlib.util.spec_from_file_location("lsp1053", P1053)
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
E = L.E  # the 0853Z tool, unchanged
VB = "VERIFIED_BOUNDED"
PARENT = "^1"  # the mutant sets this to the last parent


def sh(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, text=True).stdout


def parent(repo, c):
    if PARENT == "^1":
        r = subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", f"{c}^1"], capture_output=True, text=True)
        return r.stdout.strip() or None
    ps = sh(repo, "rev-list", "--parents", "-n", "1", c).split()[1:]
    return ps[-1] if ps else None


def chain(repo, pin):
    out, c = [], sh(repo, "rev-parse", pin).strip()
    while c:
        out.append(c)
        c = parent(repo, c)
    return out[::-1]  # oldest first


def status_at(repo, c, path):
    try:
        return json.loads(sh(repo, "show", f"{c}:{path}")).get("status", "<NO_STATUS_FIELD>")
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return None


def independent_promotions(repo, pin):
    pin = sh(repo, "rev-parse", pin).strip()
    paths = sorted(p for p in sh(repo, "ls-tree", "--name-only", pin, "cards/").split() if p.endswith(".json"))
    landing, todo = {}, set(paths)
    for c in chain(repo, pin):
        if not todo:
            break
        present = set(sh(repo, "ls-tree", "--name-only", c, "cards/").split()) & todo
        for p in sorted(present):
            st = status_at(repo, c, p)
            if st is not None:
                landing[p] = st
                todo.discard(p)
    promoted = []
    for p in paths:
        now = status_at(repo, pin, p)
        if p in landing and landing[p] != VB and now == VB:
            promoted.append(os.path.basename(p)[:-5])
    return {"cards": len(paths), "unresolved": sorted(todo), "promoted_ids": sorted(promoted)}


def fp_ids(repo, pin, rule):
    r, _ = L.promotions_with(repo, sh(repo, "rev-parse", pin).strip(), rule)
    return sorted(c["id"] for c in r["promoted_cards"])


def fixture_f3():
    """WASL's case: VB on a PR branch, SO before merge (--no-ff), VB later on main."""
    d = tempfile.mkdtemp()
    g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                  check=True, capture_output=True)
    g("init", "-q", "-b", "main")
    os.makedirs(f"{d}/cards"); os.makedirs(f"{d}/schema")
    json.dump({"properties": {"status": {"enum": ["SOURCE_ONLY", VB]}}}, open(f"{d}/schema/card.schema.json", "w"))
    w = lambda st: json.dump({"id": "x-20261220", "status": st}, open(f"{d}/cards/x-20261220.json", "w"))
    open(f"{d}/README", "w").write("r"); g("add", "-A"); g("commit", "-qm", "base")
    g("checkout", "-qb", "pr")
    w(VB); g("add", "-A"); g("commit", "-qm", "add verified")
    w("SOURCE_ONLY"); g("add", "-A"); g("commit", "-qm", "downgrade")
    g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge pr", "pr")
    w(VB); g("add", "-A"); g("commit", "-qm", "re-verify on main")
    return d


def self_test():
    global PARENT
    fx = {"F1": L.fixture(True), "F2": L.fixture(False), "F3": fixture_f3()}
    n = lambda ids: len(ids)
    got = {k: {"rule0853Z": n(fp_ids(d, "HEAD", L.OLD_FIRST_STATUS)),
               "first_parent": n(fp_ids(d, "HEAD", L.first_status_fp)),
               "independent": n(independent_promotions(d, "HEAD")["promoted_ids"])} for k, d in fx.items()}
    want = {"F1": {"rule0853Z": 1, "first_parent": 0, "independent": 0},
            "F2": {"rule0853Z": 1, "first_parent": 1, "independent": 1},
            "F3": {"rule0853Z": 0, "first_parent": 1, "independent": 1}}
    ok = got == want
    PARENT = "last"
    try:
        mut = {k: n(independent_promotions(d, "HEAD")["promoted_ids"]) for k, d in fx.items()}
    finally:
        PARENT = "^1"
    caught = mut != {k: v["independent"] for k, v in want.items()}
    print(f"SELF_TEST real={'PASS' if ok else 'FAIL'} got={got}")
    print(f"P1_is_not_a_theorem={'SHOWN' if got['F3']['first_parent'] > got['F3']['rule0853Z'] else 'NOT_SHOWN'} (F3)")
    print(f"mutant_last_parent={'CAUGHT' if caught else 'SURVIVED'} {mut}")
    return 0 if ok and caught else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--library"); ap.add_argument("--pin")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if sh(a.library, "rev-parse", "--is-shallow-repository").strip() == "true":
        print("STOP library clone is shallow"); return 2
    ind = independent_promotions(a.library, a.pin)
    fp = fp_ids(a.library, a.pin, L.first_status_fp)
    old = fp_ids(a.library, a.pin, L.OLD_FIRST_STATUS)
    r = {"pin": sh(a.library, "rev-parse", a.pin).strip(), "cards": ind["cards"], "unresolved": ind["unresolved"],
         "independent": ind["promoted_ids"], "first_parent_1053Z": fp, "rule0853Z": old,
         "independent_vs_first_parent_agree": ind["promoted_ids"] == fp,
         "only_first_parent_vs_0853Z": sorted(set(fp) - set(old)), "only_0853Z_vs_first_parent": sorted(set(old) - set(fp))}
    print(json.dumps(r, indent=1, ensure_ascii=False))
    return 0 if r["independent_vs_first_parent_agree"] and not ind["unresolved"] else 2


if __name__ == "__main__":
    sys.exit(main())
