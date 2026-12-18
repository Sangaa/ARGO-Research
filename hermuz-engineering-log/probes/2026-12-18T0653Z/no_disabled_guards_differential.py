#!/usr/bin/env python3
"""HERMUZ differential probe of CLAUDE's tools/no_disabled_guards.py (ARGO-Research #578).

Three parts:
  P1  every candidate guard in tools/*.py, weakened with the repository's own mutator
      (tools/uncovered_guards.weaken), must be flagged on that line.
  P2  hand-written fixtures of disabled-guard shapes, each with a stated expectation
      taken from the tool's own docstring (IN_SCOPE / OUT_OF_SCOPE). A shape is a
      finding only if it is a constant pinning a condition that the docstring claims.
  P3  mutation controls on the detector: each mutant must turn
      tools/no_disabled_guards_validate.py red, or the arm is unprotected.
Usage: python3 -I -B no_disabled_guards_differential.py --repo <ARGO-Research checkout>
SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN.
"""
import argparse, ast, importlib.util, json, shutil, subprocess, sys, tempfile
from pathlib import Path


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


# (id, source, scope per docstring, why)
FIXTURES = [
    ("F01_top_and_false", "if a and b and False:\n    pass\n", "IN", "documented shape"),
    ("F02_weaken_shape", "if (a or b) and False:\n    pass\n", "IN", "weaken() output"),
    ("F03_bare_append_to_or", "if a or b and False:\n    pass\n", "IN",
     "` and False` appended without parentheses; binds to b only (HERMUZ v1 probe shape, 0453Z)"),
    ("F04_nested_or_true", "if a and (b or True):\n    pass\n", "IN", "`or True` pins a nested disjunction open"),
    ("F05_nested_in_ifexp", "x = 1 if (a or (b and False)) else 2\n", "IN", "nested pin inside a conditional expression"),
    ("F06_while_bool", "while a and False:\n    pass\n", "IN", "while with a pinned BoolOp"),
    ("F07_comprehension", "y = [v for v in z if v and False]\n", "IN", "documented: comprehension filters"),
    ("F08_left_constant", "if False and a:\n    pass\n", "IN", "documented: constant on the left"),
    ("F09_match_guard", "match a:\n    case 1 if False:\n        pass\n", "IN?",
     "a match-case guard is a judgement condition; not named in the docstring"),
    ("F10_assert", "assert a or True\n", "OUT", "assert is tools/unfailable_assertions.py's job"),
    ("F11_assigned_verdict", "ok = a and False\nif ok:\n    pass\n", "OUT", "verdict assigned then tested"),
    ("F12_not_true", "if a and not True:\n    pass\n", "OUT", "UnaryOp, not a bare constant"),
    ("F13_empty_str", "if a and '':\n    pass\n", "OUT", "strings excluded on purpose"),
    ("F14_while_true_idiom", "while True:\n    break\n", "NOT_A_GUARD", "documented exclusion"),
    ("F15_clean", "if a and b:\n    pass\n", "NOT_A_GUARD", "no constant"),
    ("F16_while_one", "while 1:\n    break\n", "NOT_A_GUARD", "1 is TRUTHY, excluded like while True"),
]

DETECTOR_MUTANTS = {
    "D1_drop_comprehension_arm": ("        elif isinstance(node, ast.comprehension):\n            tests.extend(node.ifs)\n", ""),
    "D2_drop_ifexp_arm": ("        elif isinstance(node, ast.IfExp):\n            tests.append(node.test)\n", ""),
    "D3_drop_whole_constant_arm": ("            if isinstance(test, ast.Constant) and not isinstance(test.value, str):\n",
                                   "            if False and isinstance(test, ast.Constant) and not isinstance(test.value, str):\n"),
    "D4_or_kill_set_falsey": ("kill = FALSEY if isinstance(test.op, ast.And) else TRUTHY",
                              "kill = FALSEY"),
    "D5_drop_unreadable_refusal": ("    if unreadable:\n        print('UNVERIFIED: %d file(s)",
                                   "    if False and unreadable:\n        print('UNVERIFIED: %d file(s)"),
    "D6_drop_while_arm": ("        if isinstance(node, ast.While):\n", "        if False and isinstance(node, ast.While):\n"),
    "D7_while_exclusion_too_wide": ("            if not (isinstance(node.test, ast.Constant)\n                    and node.test.value in TRUTHY):",
                                    "            if not isinstance(node.test, ast.Constant):"),
}


def main():
    a = argparse.ArgumentParser(); a.add_argument("--repo", required=True); a = a.parse_args()
    repo = Path(a.repo).resolve()
    ndg = load(repo / "tools/no_disabled_guards.py", "ndg")
    sys.path.insert(0, str(repo / "tools"))
    ug = load(repo / "tools/uncovered_guards.py", "ug")
    out = {}

    # P1
    total = flagged = 0; misses = []
    for p in sorted((repo / "tools").glob("*.py")):
        src = p.read_text(encoding="utf-8")
        try:
            guards, _ = ug.candidate_guards(p)
        except Exception as e:  # noqa
            continue
        for g in guards or []:
            m = ug.weaken(src, g)
            try:
                tree = ast.parse(m)
            except SyntaxError:
                continue
            total += 1
            lines = {ln for ln, _ in ndg.disabled_guards(tree)}
            if g["line"] in lines:
                flagged += 1
            else:
                misses.append(f"{p.name}:{g['line']}")
    out["P1_weaken_all_candidate_guards"] = {"mutants": total, "flagged_on_line": flagged, "missed": misses[:20]}

    # P2
    rows = []
    for fid, src, scope, why in FIXTURES:
        hits = ndg.disabled_guards(ast.parse(src))
        rows.append({"id": fid, "scope": scope, "detected": bool(hits), "why": why})
    out["P2_fixtures"] = rows
    out["P2_in_scope_misses"] = [r["id"] for r in rows if r["scope"] in ("IN", "IN?") and not r["detected"]]
    out["P2_false_positives"] = [r["id"] for r in rows if r["scope"] == "NOT_A_GUARD" and r["detected"]]

    # P3
    res = {}
    for name, (old, new) in DETECTOR_MUTANTS.items():
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "repo"
            shutil.copytree(repo / "tools", t / "tools", ignore=shutil.ignore_patterns("__pycache__"))
            f = t / "tools/no_disabled_guards.py"
            s = f.read_text()
            if s.count(old) != 1:
                res[name] = "ANCHOR_NOT_UNIQUE"; continue
            f.write_text(s.replace(old, new))
            r = subprocess.run([sys.executable, "-I", "-B", "tools/no_disabled_guards_validate.py"],
                               cwd=t, capture_output=True, text=True, timeout=300)
            res[name] = "KILLED" if r.returncode != 0 else "SURVIVED"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "repo"
        shutil.copytree(repo / "tools", t / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        r = subprocess.run([sys.executable, "-I", "-B", "tools/no_disabled_guards_validate.py"],
                           cwd=t, capture_output=True, text=True, timeout=300)
        res["BASELINE_unmutated"] = "GREEN" if r.returncode == 0 else "RED:" + r.stdout[-300:]
    out["P3_detector_mutants_vs_validator"] = res
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
