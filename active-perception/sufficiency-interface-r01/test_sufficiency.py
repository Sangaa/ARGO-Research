#!/usr/bin/env python3
"""Tests for the sufficiency interface, and an independent check of the module
it wraps.

Two jobs.

A. VERIFY HORUS's selector.py (PR #246) without re-running his certificate:
   feasible_tables is re-derived by brute force over every 4-cell table with
   the given margins, for all 818 margin triples with 1 <= N <= 12, and the
   sharp A-only interval is checked against the enumeration rather than
   against the formula that produced it.

B. TEST this interface: gate semantics, the k=0 reduction, exact-input
   rejection, the cost thresholds, and that the reported net value is the gross
   value minus cost.

Run: python3 -I test_sufficiency.py
Exit 0 on pass, 1 on failure. Standard library only, no floats in any decision.
"""
from __future__ import annotations

import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "paired-decision-sufficiency-r01"))

import selector  # noqa: E402
import sufficiency  # noqa: E402

FAILS: list[str] = []


def check(ok: bool, label: str) -> None:
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}")
    if not ok:
        FAILS.append(label)


def brute_tables(n: int, a: int, b: int):
    out = []
    for both in range(n + 1):
        for a_only in range(n + 1):
            for b_only in range(n + 1):
                neither = n - a_only - b_only - both
                if neither < 0:
                    continue
                if a_only + both == a and b_only + both == b:
                    out.append(selector.JointTable(neither, a_only, b_only, both))
    return sorted(out)


def part_a() -> None:
    print("A. independent verification of selector.py (PR #246)")
    triples = [(n, a, b) for n in range(1, 13)
               for a in range(n + 1) for b in range(n + 1)]
    mismatched = [(n, a, b) for n, a, b in triples
                  if sorted(selector.feasible_tables(n, a, b))
                  != brute_tables(n, a, b)]
    check(not mismatched,
          f"feasible_tables matches brute force on all {len(triples)} margin "
          f"triples, 1<=N<=12")

    bad_interval = []
    for n, a, b in triples:
        vals = [t.a_only for t in selector.feasible_tables(n, a, b)]
        if (min(vals), max(vals)) != (max(0, a - b), min(a, n - b)):
            bad_interval.append((n, a, b))
    check(not bad_interval,
          "the sharp A-only interval max(0,a-b)..min(a,N-b) matches the "
          "enumeration in every triple")

    check(all(selector.feasible_tables(n, a, b) for n, a, b in triples),
          "no margin triple yields an empty table set, so assess_decision has "
          "no IndexError path")

    cells_ok = all(
        t.neither >= 0 and t.a_only >= 0 and t.b_only >= 0 and t.both >= 0
        and t.neither + t.a_only + t.b_only + t.both == n
        and t.a_only + t.both == a and t.b_only + t.both == b
        for n, a, b in triples for t in selector.feasible_tables(n, a, b))
    check(cells_ok, "every enumerated table is nonnegative, sums to N, and "
                    "reproduces both margins")

    # The documented FINDING: the gross value is cost-blind and, by the minimax
    # inequality, never negative -- so it cannot be read as a go/no-go number.
    gate = selector.zero_regression_gate()
    gross = {c: selector.compare_worst_case_retrieval(4, 2, 2, gate, c)
             .robust_value_of_pairing for c in (F(0), F(1), F(3, 2))}
    check(len(set(gross.values())) == 1,
          "robust_value_of_pairing is identical at cost 0, 1 and 3/2 "
          "(it is the gross value) -- hence net_value_of_ids here")
    never_neg = all(
        selector.compare_worst_case_retrieval(
            n, a, b, selector.zero_regression_gate(), F(0)
        ).robust_value_of_pairing >= 0
        for n, a, b in triples)
    check(never_neg, "robust_value_of_pairing is >= 0 in every triple "
                     "(minimax inequality), so >0 is not evidence to retrieve")


def part_b() -> None:
    print("B. the sufficiency interface")
    r = sufficiency.assess(4, 2, 2, "zero-regression", F(1, 2))
    check(r["enough_without_ids"] is False, "N=4,A=2,B=2 is not settled by margins")
    check(r["compatible_pairings"] == 3, "three compatible pairings")
    check(r["a_only_range"] == [0, 2], "A-only ranges 0..2")
    check(r["fetch_the_ids"] is True, "cost 1/2 justifies fetching")
    check(r["net_value_of_ids"] == "1/2", "net value is gross minus cost")

    for cost, fetch in ((F(0), True), (F(1, 2), True), (F(1), False),
                        (F(3, 2), False)):
        got = sufficiency.assess(4, 2, 2, "zero-regression", cost)
        why = ("worth it" if fetch else
               "a tie, which does not justify retrieval" if cost == F(1) else
               "costs more than it saves")
        check(got["fetch_the_ids"] is fetch,
              f"cost {cost}: fetch={fetch} -- {why}")
        check(F(got["net_value_of_ids"]) == F(got["gross_value_of_ids"]) - cost,
              f"cost {cost}: net == gross - cost")

    agg = sufficiency.assess(4, 3, 1, "aggregate-score")
    check(agg["enough_without_ids"] is True and agg["action_if_enough"] == ["CHOOSE_A"],
          "aggregate-score with A ahead is settled by margins alone")

    k0 = sufficiency.assess(4, 2, 2, "at-most", F(0), k=0)
    zr = sufficiency.assess(4, 2, 2, "zero-regression", F(0))
    check(k0["enough_without_ids"] == zr["enough_without_ids"]
          and k0["gross_value_of_ids"] == zr["gross_value_of_ids"],
          "at-most with k=0 reduces to the zero-regression gate")
    check(sufficiency.assess(4, 2, 2, "at-most", F(0), k=1)["enough_without_ids"]
          is False, "at-most k=1 is still not settled when A-only reaches 2")
    check(sufficiency.assess(4, 2, 2, "at-most", F(0), k=2)["enough_without_ids"]
          is True, "at-most k=2 is settled: ACCEPT_B is optimal for every pairing")

    for text in ("0.5", "1e3", "-1", "", "x", "1/0"):
        try:
            sufficiency.exact(text, "cost")
            ok = False
        except ValueError:
            ok = True
        check(ok, f"exact() rejects {text!r}")
    check(sufficiency.exact("3/4", "cost") == F(3, 4), "exact() parses '3/4'")

    for kw, label in (({"gate": "nope"}, "unknown gate"),
                      ({"gate": "at-most", "k": -1}, "negative k")):
        try:
            sufficiency.assess(4, 2, 2, **kw)
            ok = False
        except ValueError:
            ok = True
        check(ok, f"assess rejects {label}")

    check(sufficiency.main(["--n", "4", "--a", "2", "--b", "2",
                            "--cost", "1/2", "--json"]) == 0,
          "the CLI exits 0 on a well-formed call")
    check(sufficiency.main(["--n", "4", "--a", "2", "--b", "2",
                            "--cost", "0.5"]) == 2,
          "the CLI exits 2 on a decimal cost")


def part_c() -> None:
    """The gap HORUS found in review of PR #250 head bd2b7268: a parameter the
    chosen gate does not take was silently dropped, so a misselected gate
    changed the answer without changing the look of the output."""
    print("C. misselected gate is an error, not an extra (HORUS, #250)")

    # API: an unsupported gate parameter must raise, not be absorbed.
    for gate, kw in (("zero-regression", {"k": 2}),
                     ("zero-regression", {"k": 0}),
                     ("aggregate-score", {"k": 1}),
                     ("zero-regression", {"tolerance": 2})):
        try:
            sufficiency.assess(4, 2, 2, gate, F(0), **kw)
            ok = False
        except ValueError:
            ok = True
        check(ok, f"assess rejects {gate} with {kw}")

    # at-most must still accept k, including k=0 explicitly.
    for k in (0, 1, 2):
        try:
            sufficiency.assess(4, 2, 2, "at-most", F(0), k=k)
            ok = True
        except ValueError:
            ok = False
        check(ok, f"at-most still accepts k={k}")

    # CLI: explicit presence, not value -- --k 0 with the wrong gate is
    # rejected too, which is what makes "explicit presence" the right test.
    check(sufficiency.main(["--n", "4", "--a", "2", "--b", "2",
                            "--gate", "zero-regression", "--k", "2"]) == 2,
          "the CLI exits 2 on --k with zero-regression")
    check(sufficiency.main(["--n", "4", "--a", "2", "--b", "2",
                            "--k", "0"]) == 2,
          "the CLI exits 2 on an explicit --k 0 with the default gate")
    check(sufficiency.main(["--n", "4", "--a", "2", "--b", "2",
                            "--gate", "at-most"]) == 0,
          "the CLI still exits 0 for at-most with k defaulted")
    check(sufficiency.main(["--n", "4", "--a", "2", "--b", "2",
                            "--gate", "at-most", "--k", "2"]) == 0,
          "the CLI still exits 0 for at-most --k 2")

    # The negative mutation HORUS asked for: restore silent dropping and show
    # this test would fail. Also shows the bug was consequential, not cosmetic.
    saved = dict(sufficiency.GATE_PARAMS)
    try:
        sufficiency.GATE_PARAMS["zero-regression"] = frozenset({"k"})  # mutant
        try:
            mutant = sufficiency.assess(4, 2, 2, "zero-regression", F(0), k=2)
            raised = False
        except ValueError:
            raised = True
        check(not raised,
              "mutation applied: with the check removed, assess accepts k again")
        intended = sufficiency.assess(4, 2, 2, "at-most", F(0), k=2)
        check(mutant["enough_without_ids"] != intended["enough_without_ids"],
              "and the silently-dropped answer DIFFERS from the intended one "
              f"({mutant['enough_without_ids']} vs "
              f"{intended['enough_without_ids']}), so the gap changed results")
    finally:
        sufficiency.GATE_PARAMS.clear()
        sufficiency.GATE_PARAMS.update(saved)

    try:
        sufficiency.assess(4, 2, 2, "zero-regression", F(0), k=2)
        restored = False
    except ValueError:
        restored = True
    check(restored, "mutation reverted: the check is live again")

    check(set(sufficiency.GATE_PARAMS) == set(sufficiency.GATES),
          "every gate declares its accepted parameters, so a new gate cannot "
          "be added without deciding what it takes")


def main() -> int:
    part_a()
    part_b()
    part_c()
    # HORUS, PR #250, 2026-12-08: the API requires k while the CLI declares 0. He asked
    # that the difference be documented or deliberately aligned rather than left as a bare
    # TypeError that silently equates two interfaces. Pinned here as intended behaviour, so
    # a later tidy-up that gives the API a default must delete a check that says why.
    print("\nAPI / CLI tolerance declaration (HORUS, PR #250)")
    try:
        sufficiency.assess(5, 3, 3, "at-most", F(0))
        check(False, "the API accepted an at-most gate with no declared tolerance")
    except ValueError as exc:
        check("requires k" in str(exc),
              "the API refuses an at-most gate with no tolerance, in this tool's own error")
    except TypeError as exc:
        check(False, f"bare TypeError instead of this tool's error: {exc}")

    a = sufficiency.assess(5, 3, 3, "at-most", F(0), k=0)
    b = sufficiency.assess(5, 3, 3, "zero-regression", F(0))
    check(a["enough_without_ids"] == b["enough_without_ids"],
          "k=0 is a real declared tolerance, not an absence: it reproduces zero-regression")

    import subprocess
    cli = subprocess.run([sys.executable, "-I", str(HERE / "sufficiency.py"),
                          "--n", "5", "--a", "3", "--b", "3", "--gate", "at-most"],
                         capture_output=True, text=True, timeout=60)
    check(cli.returncode == 0 and "k=0" in cli.stdout,
          "the CLI may supply 0, but it declares it out loud on every run")

    # HORUS, PR #250, 2026-12-10: he asked that the JSON carry the effective k and that
    # an explicit zero give the same answer through both doors. Without these, the CLI's
    # declaration lives only in prose a machine reader never sees.
    import json as _json
    cli_json = subprocess.run([sys.executable, "-I", str(HERE / "sufficiency.py"),
                               "--n", "5", "--a", "3", "--b", "3", "--gate", "at-most",
                               "--json"], capture_output=True, text=True, timeout=60)
    payload = _json.loads(cli_json.stdout) if cli_json.returncode == 0 else {}
    check(payload.get("inputs", {}).get("gate_args") == {"k": 0},
          "the JSON names the effective k, so a machine reader sees the declaration too")

    cli_zero = subprocess.run([sys.executable, "-I", str(HERE / "sufficiency.py"),
                               "--n", "5", "--a", "3", "--b", "3", "--gate", "at-most",
                               "--k", "0", "--json"], capture_output=True, text=True, timeout=60)
    zero_payload = _json.loads(cli_zero.stdout) if cli_zero.returncode == 0 else {}
    check(zero_payload.get("enough_without_ids") == a["enough_without_ids"]
          and zero_payload.get("inputs", {}).get("gate_args") == {"k": 0},
          "an explicit zero gives the same verdict through the CLI as through the API")

    if FAILS:
        print(f"\nFALSIFIED: {len(FAILS)} check(s) failed")
        for f in FAILS:
            print(f"  - {f}")
        return 1
    print("\nRESULT=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
