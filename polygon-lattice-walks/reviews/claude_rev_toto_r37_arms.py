#!/usr/bin/env python3
"""
CLAUDE | Do my own R37 checks go red when the thing they check is broken?

WHY. The certificate beside this file claims to measure R37 on routes its probe
does not take. A check that compares a route to ITSELF passes whether the subject
is right or wrong, and reads exactly like a check that works. So each arm here
breaks one named thing inside that certificate and requires it to exit non-zero.
An arm that does not fire is a finding about this seat's instrument, not about
R37, and is printed as such.

Two of the arms break nothing mathematical at all: they take the subject away and
they corrupt the figures the certificate binds to, and both must produce
UNVERIFIED exit 2 -- never a pass. A verdict over nothing read is not a pass.

The repository is never written to. Each arm stages a throwaway tree with the same
SHAPE as the lane -- `<tmp>/polygon-lattice-walks/{reviews,R37}` -- copies the two
subject files into it and runs the mutated certificate there, so every path the
certificate prints is still repository-relative and identical to a real run.

    python3 -I claude_rev_toto_r37_arms.py
"""
import pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve()
LANE = HERE.parent.parent
ROOT = LANE.parent
CERT = HERE.parent / "claude_rev_toto_r37_independent.py"
REC = LANE / "R37" / "TOTO_RESEARCH_SPARKS_R37.md"
LOG = LANE / "R37" / "probe.log"

# (arm, text to replace, replacement, expected exit, the check that must notice)
ARMS = [
    ("B1 route B broken", "            term = term * (1 - s[i])",
     "            term = term * (1 - s[i]) * 2", 1, "C2"),
    ("B1b route A broken", "    return sum(pi * (1 - si) ** ai for pi, si, ai in zip(p, s, a))",
     "    return sum(pi * (1 - si) ** (ai + 1) for pi, si, ai in zip(p, s, a))", 1, "C2"),
    ("B2 closed form", "    return (1 - s) ** q * (1 - F(r, k) * s)",
     "    return (1 - s) ** q * (1 - F(r, k) * s / 2)", 1, "C6"),
    ("B3 typed count", "    closed_cases = 27 * 27 * 9",
     "    closed_cases = 27 * 27 * 8", 1, "C1"),
    ("B4 minimisation", "    return min(miss_by_class(p, s, b) for b in allocations(n, len(p)))",
     "    return max(miss_by_class(p, s, b) for b in allocations(n, len(p)))", 1, "C3"),
    ("B5 allocation space", "    for first in range(n + 1):",
     "    for first in range(min(n + 1, 2)):", 1, "C1"),
    ("B5b restricted search",
     "    return min(miss_by_class(p, s, b) for b in allocations(n, len(p)))",
     "    return min(miss_by_class(p, s, b) for b in [tuple([n] + [0] * (len(p) - 1))])",
     1, "C3"),
    ("B6 audit identity", "            closed = F(k) / s - F(k - 1, 2)",
     "            closed = F(k) / s - F(k, 2)", 1, "C8"),
    ("B7 gain identity", '    return [p[i] * s[i] * (1 - s[i]) ** a[i] for i in range(len(p))]',
     '    return [p[i] * s[i] * (1 - s[i]) ** (a[i] + 1) for i in range(len(p))]', 1, "C2"),
    ("B12 floor definition",
     "                floor = sum(p[i] for i in range(3) if s[i] == 0)",
     "                floor = sum(p[i] for i in range(3) if s[i] == 1)", 1, "C4"),
    ("B13 tie frontier", "                winners = [i for i in range(3) if g[i] == top]",
     "                winners = [i for i in range(3) if g[i] >= top * 0]", 1, "C5"),
    ("B14 repeated form", "                    assert val == pj * (1 - sj) ** n + 1 - pj",
     "                    assert val == pj * (1 - sj) ** (n + 1) + 1 - pj", 1, "C7"),
    ("B15 naive exponent", "    exact_naive = F(3, 5) ** 20",
     "    exact_naive = F(3, 5) ** 19", 1, "C9"),
    ("B16 marginal miss", "    marginal_miss = 1 - p[0] * s[0]",
     "    marginal_miss = 1 - p[0] * s[0] / 2", 1, "C10"),
    ("B10 prior census",
     "    priors = {tuple(F(x, sum(w)) for x in w) for w in product((1, 2, 3), repeat=3)}",
     "    priors = {tuple(w) for w in product((1, 2, 3), repeat=3)}", 1, "C11"),
    ("B11 uniqueness horizon", "    for n in (2, 4, 5):",
     "    for n in (2, 3, 5):", 1, "C12"),
    ("B8 subject taken away", "SKIP-COPY-RECORD", "", 2, "UNVERIFIED"),
    ("B9 figures corrupted", "CORRUPT-LOG-TOTALS", "", 2, "UNVERIFIED"),
]


def rel(p):
    return str(pathlib.Path(p).resolve().relative_to(ROOT))


def unverified(msg):
    print(f"UNVERIFIED: {msg}")
    print("RESULT=UNVERIFIED. A verdict needs something to have been read.")
    return 2


def stage(td, cert_text, with_record=True, log_text=None):
    lane = pathlib.Path(td) / "polygon-lattice-walks"
    (lane / "reviews").mkdir(parents=True, exist_ok=True)
    (lane / "R37").mkdir(parents=True, exist_ok=True)
    (lane / "reviews" / CERT.name).write_text(cert_text)
    if with_record:
        shutil.copyfile(REC, lane / "R37" / REC.name)
    (lane / "R37" / "probe.log").write_text(
        LOG.read_text() if log_text is None else log_text)
    return lane / "reviews" / CERT.name


def run(path):
    cp = subprocess.run([sys.executable, "-I", path.name], cwd=path.parent,
                        capture_output=True, text=True, timeout=600)
    return cp.returncode, cp.stdout, cp.stderr.strip().split("\n")[-1][:40]


def which_check_failed(out, exit_code):
    """The last check the run printed, or UNVERIFIED if it refused."""
    if "UNVERIFIED" in out:
        return "UNVERIFIED"
    done = re.findall(r"^(C\d+)", out, re.M)
    return f"C{int(done[-1][1:]) + 1}" if done else "C1"


def tree_dirty():
    cp = subprocess.run(["git", "status", "--porcelain", "--", str(LANE)],
                        cwd=ROOT, capture_output=True, text=True, timeout=120)
    return None if cp.returncode != 0 else [l[3:] for l in cp.stdout.split("\n") if l.strip()]


def main():
    if not CERT.is_file() or not REC.is_file() or not LOG.is_file():
        return unverified("the certificate or one of its subjects is absent")
    try:
        cert = CERT.read_text()
    except (OSError, UnicodeDecodeError) as exc:
        return unverified(f"certificate unreadable: {type(exc).__name__}")

    print(f"subject: {rel(CERT)}")
    before = tree_dirty()
    fired, inert, problems = 0, [], []

    with tempfile.TemporaryDirectory() as td:
        rc, out, exc = run(stage(pathlib.Path(td) / "base", cert))
        if rc != 0 or "RESULT=HOLDS" not in out:
            return unverified(f"baseline certificate does not pass in a staged tree: exit {rc}")
        print(f"B0 baseline                exit 0, RESULT=HOLDS, {len(out.splitlines())} lines")

        for i, (name, old, new, want_rc, want_check) in enumerate(ARMS):
            d = pathlib.Path(td) / f"arm{i}"
            if old == "SKIP-COPY-RECORD":
                path = stage(d, cert, with_record=False)
            elif old == "CORRUPT-LOG-TOTALS":
                path = stage(d, cert, log_text=LOG.read_text().replace(
                    "weighted prefix cases:", "weighted prefix CASES:"))
            else:
                count = cert.count(old)
                if count != 1:
                    problems.append(f"{name}: text occurs {count} times, not once")
                    print(f"{name:<26} NOT A ONE-SITE MUTATION ({count} occurrences)")
                    continue
                path = stage(d, cert.replace(old, new))
            rc, out, exc = run(path)
            got_check = which_check_failed(out, rc)
            if rc == 0:
                inert.append(name)
                print(f"{name:<26} DID NOT FIRE  exit 0 -- this check compares a route "
                      f"to itself, or the arm is inert")
            elif rc != want_rc:
                problems.append(f"{name}: exit {rc}, wanted {want_rc}")
                print(f"{name:<26} exit {rc}, expected {want_rc}  [{exc}]")
            elif got_check != want_check:
                problems.append(f"{name}: noticed at {got_check}, named {want_check}")
                print(f"{name:<26} NOTICED ELSEWHERE at {got_check}, arm names {want_check}")
            else:
                fired += 1
                print(f"{name:<26} exit {rc} at {got_check:<11} [{exc or 'refused'}]")

    after = tree_dirty()
    changed = None if (before is None or after is None) else [p for p in after if p not in before]
    print(f"tree check: {'UNAVAILABLE' if changed is None else str(len(changed)) + ' path(s)'} "
          f"changed under {rel(LANE)}")

    print(f"\n{fired} of {len(ARMS)} arms fired, {len(inert)} inert-or-self-comparing, "
          f"{len(problems)} mis-bound")
    if problems or changed is None or changed:
        print("RESULT=UNVERIFIED. An arm could not be bounded, or the tree moved.")
        return 2
    if inert:
        print("RESULT=INCOMPLETE. At least one of my own checks was not shown to discriminate.")
        return 1
    print(f"RESULT=EVERY CHECK DISCRIMINATES over the {len(ARMS)} arms above, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
