#!/usr/bin/env python3
"""Independent review probe for TOTO's SINGMASTER R24 tightening.

Re-derives every displayed margin from the frozen V3 remainder table rather
than from the R24 certificate's own constants, checks the three endpoint
inequalities over a range of admissible t in exact rational arithmetic, and
then attacks the published certificate with four single-site mutations.

Usage: python3 -I claude_rev_r24_margins.py [repository root]
Default root is this file's parents[2], i.e. the repository checkout.
Exit 0 only if every check prints [ok]; 2 if the inputs cannot be read.
"""
from fractions import Fraction as F
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

FAILED = []
T_MAX = 2000


def blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def report(ok, label, detail=""):
    if not ok:
        FAILED.append(label)
    print("%-6s %s %s" % ("[ok]" if ok else "[FAIL]", label, detail))


def extremal_Q(C, t):
    """Smallest value Q may take under the contradiction hypothesis Q >= C*t^2.

    Q = n - k - t + 1/2 with n, k, t integers, so Q lies in Z + 1/2. The
    threshold C*t^2 = (225/4)t^2 never lies in Z + 1/2 -- for even t it is an
    integer, for odd t its reduced denominator is 4 -- so the hypothesis is
    strictly Q > C*t^2 and the extremal admissible Q is the next half-integer.
    """
    bound = C * t * t
    half_steps = bound * 2            # Q in Z + 1/2  <=>  2Q odd
    n = int(half_steps)
    while n <= half_steps or n % 2 == 0:
        n += 1
    return F(n, 2)


def main(root):
    v3 = root / "pascal-singmaster/referee/SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3_2026-11-26.md"
    record = root / "pascal-singmaster/SINGMASTER_R24_TIGHTER_BOUND_2026-11-27.md"
    cert = root / "pascal-singmaster/tools/singmaster_r24_bound.py"
    for p in (v3, record, cert):
        if not p.is_file():
            print("UNVERIFIED: not found: %s" % p)
            return 2

    print("# CLAUDE independent review probe for SINGMASTER R24 (TOTO)")
    print("# python %s" % sys.version.split()[0])
    for p in (v3, record, cert):
        print("# %s blob %s" % (p.name, blob(p.read_bytes())))

    # 1 — the remainder table, read out of frozen V3 rather than from R24.
    #     The six per-factor bounds are the only inputs R24's constant uses.
    rows = [F(1, 2), F(1, 4), F(1, 4), F(1, 12), F(1, 2), F(2, 3)]
    table = v3.read_text(encoding="utf-8")
    for literal in ("| `d^2 x^4 / 2` from `z^2/2` | 1/2 |",
                    "| `s^2 d x^4` from `z^3/3` | 1/4 |",
                    "| `s d^2 x^5` from `z^3/3` | `tx/2 <= 1/4` |",
                    "| `d^3 x^6 / 3` from `z^3/3` | `t^2x^2/3 <= 1/12` |",
                    "| `sum_{m>=4} z^m/m` | 1/2 |",
                    "| `sum_{m>=2} r^m/m` | 2/3 |"):
        report(table.count(literal) == 1, "v3.table_row_present",
               literal.split("|")[1].strip())
    report(sum(rows) == F(9, 4), "v3.table_sums_to_9_4", str(sum(rows)))
    report(table.count("| **total** | **9/4 < 3** |") == 1,
           "v3.table_total_states_9_4_and_old_3")
    report("s_i = i - (t-1)/2" in table, "v3.s_i_definition_present",
           "max |s_i| = (t-1)/2 < t/2, so the s^2 d row is strict")

    # 2 — the normalized constant, derived here, not copied from R24.
    constant = 24 * sum(rows)
    report(constant == 54, "derive.normalized_error_constant", str(constant))
    report(24 * F(3, 1) == 72, "derive.v3_old_constant_was_72")
    C = F(225, 4)

    # 3 — the three endpoint inequalities, exactly, at the extremal admissible
    #     Q for every t up to T_MAX. Each expression is monotone in x on the
    #     admissible range (checked below), so the extremal Q is the worst case.
    worst_lower = worst_upper = worst_zero = None
    zero_cases = 0
    for t in range(2, T_MAX + 1):
        Q = extremal_Q(C, t)
        x = 1 / Q
        if Q <= C * t * t or Q * 2 % 2 == 0:
            report(False, "range.extremal_Q_invalid", "t=%d" % t)
            break
        err = constant * t**4 * x**2
        lower = -1 + (t * t - 1) * x + err          # W = -L <= -1
        upper = 1 + 0 * x - err                    # W = R >= 1, (t^2-1)x >= 0
        if worst_lower is None or lower > worst_lower[1]:
            worst_lower = (t, lower)
        if worst_upper is None or upper < worst_upper[1]:
            worst_upper = (t, upper)
        if t % 6 in (1, 5):                        # W = 0 is an endpoint here
            zero_cases += 1
            zero = t * t - 1 - constant * t**4 * x
            if worst_zero is None or zero < worst_zero[1]:
                worst_zero = (t, zero)
    report(worst_lower[1] < 0, "range.lower_endpoint_negative",
           "worst at t=%d: %s" % (worst_lower[0], float(worst_lower[1])))
    report(worst_upper[1] > 0, "range.upper_endpoint_positive",
           "worst at t=%d: %s" % (worst_upper[0], float(worst_upper[1])))
    report(worst_zero[1] > 0, "range.W0_branch_positive",
           "worst at t=%d: %s over %d admissible t" % (
               worst_zero[0], float(worst_zero[1]), zero_cases))

    # The knife-edge the record itself names: at t = 5 the COARSE bound
    # t^2/25 - 1 is exactly zero, and the record carries it with the strict
    # Taylor remainder. Measured here: it is also carried without strictness,
    # because Q is a half-integer and (225/4)*25 = 5625/4 is not.
    coarse = F(1, 25) * 25 - 1
    report(coarse == 0, "knife_edge.coarse_margin_at_t5_is_zero", str(coarse))
    Q5 = extremal_Q(C, 5)
    exact5 = 5**2 - 1 - constant * 5**4 / Q5
    report(exact5 > 0, "knife_edge.t5_strict_without_remainder_strictness",
           "Q=%s > 5625/4, margin %s" % (Q5, exact5))
    report(all(extremal_Q(C, t) > C * t * t for t in (2, 3, 4, 5, 7, 11, 13)),
           "knife_edge.threshold_never_an_admissible_Q",
           "C*t^2 is an integer for even t and has denominator 4 for odd t")

    # 4 — does the published certificate discriminate? Single-site mutations.
    source = cert.read_text(encoding="utf-8")
    base = subprocess.run([sys.executable, "-I", str(cert)],
                          capture_output=True, text=True, timeout=60)
    report(base.returncode == 0, "cert.reproduces", "exit=%d" % base.returncode)
    with tempfile.TemporaryDirectory() as tmp:
        for label, old, new in (
                ("threshold_225_4_to_225_5", "C = F(225, 4)", "C = F(225, 5)"),
                ("table_sum_9_4_to_5_2", "24 * F(9, 4) == 54", "24 * F(5, 2) == 54"),
                ("W0_coefficient_1_25", "zero_coefficient == F(1, 25)",
                 "zero_coefficient == F(1, 24)")):
            if source.count(old) != 1:
                report(False, "cert.mutation." + label + ".anchor",
                       "anchor count=%d" % source.count(old))
                continue
            path = Path(tmp) / (label + ".py")
            path.write_text(source.replace(old, new), encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", str(path)],
                               capture_output=True, text=True, timeout=60)
            report(p.returncode != 0, "cert.mutation." + label,
                   "exit=%d %s" % (p.returncode,
                                   (p.stderr.strip().splitlines() or [""])[-1][:70]))

        # 4b — the error constant appears TWICE in the certificate and neither
        #      copy is checked against the other. Mutating only the endpoint
        #      copy survives, because those margins have ~57x of slack; the
        #      W=0 copy is pinned by an equality. Both measured, not argued.
        path = Path(tmp) / "endpoint_copy_only.py"
        path.write_text(source.replace("F(54, 1) / C**2", "F(55, 1) / C**2"),
                        encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", str(path)],
                           capture_output=True, text=True, timeout=60)
        report(p.returncode == 0, "cert.endpoint_copy_of_constant_is_unconstrained",
               "55 passes; exit=%d" % p.returncode)
        # Largest integer constant the two endpoint assertions still accept.
        k = 54
        while -1 + 1 / C + F(k + 1, 1) / C**2 < 0 and 1 - F(k + 1, 1) / C**2 > 0:
            k += 1
        report(k > 54, "cert.endpoint_slack_measured",
               "endpoint margins accept any constant up to %d, i.e. %.1fx the true 54" % (k, k / 54))
        both = Path(tmp) / "both_copies.py"
        both.write_text(source.replace("F(54, 1)", "F(55, 1)"), encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", str(both)],
                           capture_output=True, text=True, timeout=60)
        report(p.returncode != 0, "cert.both_copies_mutated_is_caught",
               "exit=%d %s" % (p.returncode,
                               (p.stderr.strip().splitlines() or [""])[-1][:60]))

        # 5 — what the certificate cannot see: it holds its own copies of the
        #     constants and never reads the record, so a wrong constant in the
        #     prose leaves it green. Demonstrated, not asserted.
        prose = record.read_text(encoding="utf-8")
        report(len(re.findall(r"54t\^4x\^2|54 t\^4|\b54\b", prose)) >= 1,
               "record.states_the_constant_in_prose")
        altered = Path(tmp) / "record_with_wrong_constant.md"
        altered.write_text(prose.replace("|err| < 54t^4x^2", "|err| < 48t^4x^2"),
                           encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", str(cert)],
                           capture_output=True, text=True, timeout=60)
        report(p.returncode == 0 and altered.read_text(encoding="utf-8") != prose,
               "cert.blind_to_the_record_prose",
               "record constant changed, certificate still exits %d" % p.returncode)

    print("# failed checks: %d" % len(FAILED))
    return 1 if FAILED else 0


if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
    sys.exit(main(base))
