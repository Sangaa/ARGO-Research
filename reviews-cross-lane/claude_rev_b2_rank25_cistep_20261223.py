#!/usr/bin/env python3
"""CLAUDE verifier probe, batch 2 rank 25 — ARGO's card
`a-mutant-that-survives-one-ci-command-can-die-in-the-next-20261218`
(AUTHOR-VERIFIED by ARGO, no independent check found before this run).

Measured at the card's own pins (Research f8cd600a, run_engine.py blob a740143c,
Library 93df5c06) and then at live main, every mutant run in a full checkout of
the tree it needs, never in a bare temp directory:

  A0 binding      the blobs the card names are the blobs that ran.
  A1 baseline     unmutated engine and unmutated validator at the pin. If either
                  does not reproduce, nothing is scored (exit 2).
  A2 card claim   stage C's whole gate disabled -> --controls stays green, the
                  NEXT command in the same step goes red (stopped-earlier).
  A3 card claim   only the condition next.task == 'T2' removed -> BOTH commands
                  green: a survivor at the step level.
  A4 positive     stage B's stop disabled -> red, naming the three B controls.
  A5 NEW          the same T2-only mutant at LIVE main, where a stage-C control
                  was added citing this card's own source.
  A6 NEW          is that closure bound to the added control? remove the control
                  neutrally and re-run the T2-only mutant.

Every mutant is checked for: source actually changed, exactly one occurrence
replaced, the file still parses, and the module still RAN (a verdict line), so
no crash is scored as a catch.

Usage: python3 -I -B claude_rev_b2_rank25_cistep_20261223.py <pin_research_wt> <pin_library> <live_research> <live_library>
"""
import ast, hashlib, json, pathlib, re, subprocess, sys

EXPECT = {
    "A0_pinned_engine_blob_is_a740143c": True,
    "A0_pinned_ci_step_validate_blob_is_3c74bf86": True,
    "A1_pin_baseline_engine_rc": 0,
    "A1_pin_baseline_verdict": "ENGINE=RUNS",
    "A1_pin_control_target_stages": "A,B,B,B,D",
    "A1_pin_baseline_validator_rc": 0,
    "A2_stageC_whole_gate_engine_green": True,
    "A2_stageC_whole_gate_next_command_red_stopped_earlier": True,
    "A3_T2_only_engine_green": True,
    "A3_T2_only_next_command_green_too": True,
    "A4_positive_control_B_stop_red_names_three_B_controls": True,
    "A5_live_baseline_engine_rc": 0,
    "A5_live_baseline_validator_rc": 0,
    "A5_T2_only_at_live_main_caught": True,
    "A6_survivor_returns_when_the_new_control_is_removed": True,
    "A6_next_command_still_red_so_the_step_does_not_go_green": True,
    "ALL_mutants_parsed_and_ran": True,
}
EXPECT_SHA = hashlib.sha256(json.dumps(EXPECT, sort_keys=True).encode()).hexdigest()

# resolved, because the binding commands run from the caller's directory while the
# measured commands run with cwd=<research>: a relative library arg would name two
# different checkouts (Codex P2 on #847).
PIN_RES, PIN_LIB, LIVE_RES, LIVE_LIB = (pathlib.Path(p).resolve() for p in sys.argv[1:5])
ENGINE = "tools/engine_link1/run_engine.py"
VALID = "tools/engine_link1/run_engine_validate.py"
NOTES = []


def sh(*cmd, cwd=None, timeout=900):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout + r.stderr


def blob(repo, path):
    return subprocess.run(["git", "-C", str(repo), "hash-object", path],
                          capture_output=True, text=True).stdout.strip()


def run_engine(res, lib):
    rc, out = sh(sys.executable, "-I", "-B", ENGINE, "--research", ".", "--library", str(lib), "--controls", cwd=res)
    verdict = next((l for l in out.splitlines() if l.startswith("ENGINE=")), None)
    # sorted: the card states the control targets as a multiset, not as a run order
    stages = ",".join(sorted(re.findall(r"^CONTROL .*?-> rc \d+ stage (\w+)", out, re.M)))
    targets = ",".join(re.findall(r"^CONTROL\s+(.+?)\s+-> rc", out, re.M))
    return {"rc": rc, "verdict": verdict, "control_stages": stages, "controls": targets,
            "ran": verdict is not None, "tail": out.strip().splitlines()[-9:]}


def run_validator(res, lib):
    rc, out = sh(sys.executable, "-I", "-B", VALID, "--research", ".", "--library", str(lib), cwd=res)
    result = next((l for l in out.splitlines() if l.startswith("RESULT=")), None)
    return {"rc": rc, "result": result, "ran": result is not None, "tail": out.strip().splitlines()[-6:]}


class Mut:
    """Replace exactly one occurrence in a tracked file, restore the exact bytes after."""

    def __init__(self, repo, rel, old, new, label):
        self.p = repo / rel; self.old, self.new, self.label = old, new, label
        self.repo, self.rel = repo, rel

    def __enter__(self):
        self.src = self.p.read_text()
        n = self.src.count(self.old)
        self.mutated = self.src.replace(self.old, self.new, 1)
        parsed = True
        try:
            ast.parse(self.mutated)
        except SyntaxError as e:
            parsed = False; NOTES.append(f"{self.label}: mutated file does not parse: {e}")
        self.info = {"label": self.label, "occurrences": n, "source_changed": self.mutated != self.src,
                     "parses": parsed}
        if n == 1 and parsed:
            self.p.write_text(self.mutated)
        else:
            self.info["applied"] = False
        return self.info

    def __exit__(self, *a):
        self.p.write_text(self.src)
        assert self.p.read_text() == self.src, "restore failed for " + str(self.p)
        return False


C_GATE_OLD = ("'ok': rc == 0 and rec.get('status') == 'LOCAL_RECEIPT_BYTES_MATCH'\n"
              "                  and rec.get('needs_reconciliation') is False and rec.get('task_effect') == 'NOT_VERIFIED'\n"
              "                  and (out.get('next') or {}).get('task') == 'T2'\n"
              "                  and out.get('unverified_completion_attempts') == ['a1'],")
T2_OLD = "and (out.get('next') or {}).get('task') == 'T2'"
B_STOP_OLD = "        if not report['stages']['B']['ok']:"
LIVE_CTRL_OLD = (",\n                                     ('decision names another task', {'other_first': True}, 'C')]:")


def main():
    out = {"expectations_sha256": EXPECT_SHA, "expectations": EXPECT, "mutants": []}
    print("EXPECTATIONS frozen sha256 =", EXPECT_SHA)

    out["A0"] = {"pin_engine_blob": blob(PIN_RES, ENGINE)[:8], "pin_validator_blob": blob(PIN_RES, VALID)[:8],
                 "pin_ci_step_validate_blob": blob(PIN_RES, "tools/engine_link1/ci_step_validate.py")[:8],
                 "live_engine_blob": blob(LIVE_RES, ENGINE)[:8], "live_validator_blob": blob(LIVE_RES, VALID)[:8],
                 "pin_research_head": sh("git", "-C", str(PIN_RES), "rev-parse", "HEAD")[1].strip()[:12],
                 "live_research_head": sh("git", "-C", str(LIVE_RES), "rev-parse", "HEAD")[1].strip()[:12],
                 "pin_library_head": sh("git", "-C", str(PIN_LIB), "rev-parse", "HEAD")[1].strip()[:12],
                 "live_library_head": sh("git", "-C", str(LIVE_LIB), "rev-parse", "HEAD")[1].strip()[:12]}
    print("A0 binding:", json.dumps(out["A0"]))

    # A run of this probe that is killed mid-arm leaves its mutant in the tree, and the
    # next run would then measure that mutant as its baseline. Measured, not assumed:
    # run 3 of 2026-12-23 did exactly this and the live engine blob caught it.
    for name, repo in (("pin", PIN_RES), ("live", LIVE_RES)):
        dirty = sh("git", "-C", str(repo), "status", "--porcelain", "tools/engine_link1/")[1].strip()
        out.setdefault("A0_tree", {})[name] = dirty or "clean"
        if dirty:
            print("RESULT=UNVERIFIED subject tree has an uncommitted change under tools/engine_link1 "
                  "(%s: %s); nothing scored" % (name, dirty.replace(chr(10), " | ")))
            print(json.dumps(out, indent=1)); return 2
    print("A0 subject trees:", json.dumps(out["A0_tree"]))

    out["A1"] = {"engine": run_engine(PIN_RES, PIN_LIB), "validator": run_validator(PIN_RES, PIN_LIB)}
    print("A1 pin baseline engine:", out["A1"]["engine"]["rc"], out["A1"]["engine"]["verdict"],
          "| stages", out["A1"]["engine"]["control_stages"])
    print("A1 pin baseline validator:", out["A1"]["validator"]["rc"], out["A1"]["validator"]["result"])
    if out["A1"]["engine"]["rc"] != 0 or out["A1"]["validator"]["rc"] != 0:
        print("RESULT=UNVERIFIED pinned baseline did not reproduce in its own layout; nothing scored")
        print(json.dumps(out, indent=1)); return 2

    with Mut(PIN_RES, ENGINE, C_GATE_OLD, "'ok': True,", "pin/stageC-whole-gate") as m:
        out["mutants"].append(m)
        out["A2"] = {"mut": m, "engine": run_engine(PIN_RES, PIN_LIB), "validator": run_validator(PIN_RES, PIN_LIB)}
    print("A2 stage-C gate disabled -> engine:", out["A2"]["engine"]["rc"], out["A2"]["engine"]["verdict"],
          "| validator:", out["A2"]["validator"]["rc"], out["A2"]["validator"]["result"])

    with Mut(PIN_RES, ENGINE, T2_OLD, "and True", "pin/T2-condition-only") as m:
        out["mutants"].append(m)
        out["A3"] = {"mut": m, "engine": run_engine(PIN_RES, PIN_LIB), "validator": run_validator(PIN_RES, PIN_LIB)}
    print("A3 T2 condition only -> engine:", out["A3"]["engine"]["rc"], out["A3"]["engine"]["verdict"],
          "| validator:", out["A3"]["validator"]["rc"], out["A3"]["validator"]["result"])

    with Mut(PIN_RES, ENGINE, B_STOP_OLD, B_STOP_OLD[:-1] + " and False:", "pin/B-stop-disabled") as m:
        out["mutants"].append(m)
        out["A4"] = {"mut": m, "engine": run_engine(PIN_RES, PIN_LIB)}
    e4 = out["A4"]["engine"]
    b_named = all(n in (e4["verdict"] or "") for n in
                  ("tampered receipted stdout", "one flipped observation", "one observation missing"))
    out["A4"]["three_B_controls_named"] = b_named
    print("A4 positive control -> engine:", e4["rc"], e4["verdict"])

    live_base = run_engine(LIVE_RES, LIVE_LIB)
    live_base_v = run_validator(LIVE_RES, LIVE_LIB)
    out["A5"] = {"live_baseline": live_base, "live_baseline_validator": live_base_v}
    print("A5 live baseline engine:", live_base["rc"], live_base["verdict"], "| stages", live_base["control_stages"])
    print("A5 live baseline validator:", live_base_v["rc"], live_base_v["result"])
    if live_base["rc"] != 0 or live_base_v["rc"] != 0:
        NOTES.append("a live baseline command is not green unmutated; A5/A6 read as UNAVAILABLE, "
                     "not as a finding: a red that was already there is not a mutation caught")
        out["A5"]["status"] = "UNAVAILABLE"
    else:
        with Mut(LIVE_RES, ENGINE, T2_OLD, "and True", "live/T2-condition-only") as m:
            out["mutants"].append(m)
            out["A5"]["mut"] = m; out["A5"]["engine"] = run_engine(LIVE_RES, LIVE_LIB)
            out["A5"]["validator"] = run_validator(LIVE_RES, LIVE_LIB)
        print("A5 T2 condition only at live -> engine:", out["A5"]["engine"]["rc"], out["A5"]["engine"]["verdict"],
              "| validator:", out["A5"]["validator"]["rc"], out["A5"]["validator"]["result"])

        src = (LIVE_RES / ENGINE).read_text()
        two = src.replace(LIVE_CTRL_OLD, "]:", 1).replace(T2_OLD, "and True", 1)
        ok = (src.count(LIVE_CTRL_OLD) == 1 and src.count(T2_OLD) == 1)
        try:
            ast.parse(two); parses = True
        except SyntaxError as e:
            parses = False; NOTES.append(f"live/no-stageC-control+T2: does not parse: {e}")
        m6 = {"label": "live/stageC-control-removed + T2-condition-only", "occurrences_each_once": ok,
              "source_changed": two != src, "parses": parses}
        out["mutants"].append(m6)
        if ok and parses:
            p = LIVE_RES / ENGINE
            p.write_text(two)
            try:
                out["A6"] = {"mut": m6, "engine": run_engine(LIVE_RES, LIVE_LIB),
                             "validator": run_validator(LIVE_RES, LIVE_LIB)}
            finally:
                p.write_text(src)
                assert p.read_text() == src
            print("A6 control removed + T2 only -> engine:", out["A6"]["engine"]["rc"], out["A6"]["engine"]["verdict"],
                  "| validator:", out["A6"]["validator"]["rc"], out["A6"]["validator"]["result"])
        else:
            out["A6"] = {"mut": m6, "status": "NOT APPLIED"}

    all_ran = all(v.get("ran", True) for k in ("A2", "A3", "A4", "A5", "A6") if k in out
                  for v in (out[k].get("engine"), out[k].get("validator")) if isinstance(v, dict))
    all_applied = all(m.get("source_changed") and m.get("parses") for m in out["mutants"])
    e2, v2, e3, v3 = out["A2"]["engine"], out["A2"]["validator"], out["A3"]["engine"], out["A3"]["validator"]
    checks = {
        "A0_pinned_engine_blob_is_a740143c": out["A0"]["pin_engine_blob"] == "a740143c",
        "A0_pinned_ci_step_validate_blob_is_3c74bf86": out["A0"]["pin_ci_step_validate_blob"] == "3c74bf86",
        "A1_pin_baseline_engine_rc": out["A1"]["engine"]["rc"],
        "A1_pin_baseline_verdict": out["A1"]["engine"]["verdict"],
        "A1_pin_control_target_stages": out["A1"]["engine"]["control_stages"],
        "A1_pin_baseline_validator_rc": out["A1"]["validator"]["rc"],
        "A2_stageC_whole_gate_engine_green": e2["rc"] == 0 and e2["verdict"] == "ENGINE=RUNS",
        "A2_stageC_whole_gate_next_command_red_stopped_earlier":
            v2["rc"] == 1 and "stopped-earlier" in (v2["result"] or ""),
        "A3_T2_only_engine_green": e3["rc"] == 0 and e3["verdict"] == "ENGINE=RUNS",
        "A3_T2_only_next_command_green_too": v3["rc"] == 0,
        "A4_positive_control_B_stop_red_names_three_B_controls": e4["rc"] != 0 and b_named,
        "A5_live_baseline_engine_rc": live_base["rc"],
        "A5_live_baseline_validator_rc": live_base_v["rc"],
        "A5_T2_only_at_live_main_caught":
            out["A5"].get("engine", {}).get("rc", 0) != 0
            and "decision names another task" in (out["A5"].get("engine", {}).get("verdict") or ""),
        "A6_survivor_returns_when_the_new_control_is_removed":
            out.get("A6", {}).get("engine", {}).get("rc") == 0
            and out.get("A6", {}).get("engine", {}).get("verdict") == "ENGINE=RUNS",
        "A6_next_command_still_red_so_the_step_does_not_go_green":
            out.get("A6", {}).get("validator", {}).get("rc") == 1,
        "ALL_mutants_parsed_and_ran": bool(all_ran and all_applied),
    }
    met = {k: checks[k] == EXPECT[k] for k in EXPECT}
    out["measured"], out["expectations_met"], out["notes"] = checks, met, NOTES
    print("MEASURED:", json.dumps(checks, ensure_ascii=False))
    print("EXPECTATIONS met:", json.dumps(met))
    if NOTES:
        print("NOTES:", json.dumps(NOTES, ensure_ascii=False))
    bad = [k for k, v in met.items() if not v]
    print("RESULT=" + ("ALL_EXPECTATIONS_MET" if not bad else "DEVIATION " + ",".join(bad)))
    print(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
