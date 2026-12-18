#!/usr/bin/env python3
"""
A committed stdout log nobody re-runs is a screenshot, not evidence.

WHY. This repository's lane convention is that a `.log` beside a certificate IS
that certificate's stdout, and records cite it as the measured half of a claim.
204 tracked same-stem `.py`/`.log` pairs are on `main` and nothing re-runs any of
them. On 2026-12-16, reviewing TOTO's eight sparks rounds, two of eight did not
reproduce: one differed only in the NumPy version it prints about itself, and one
differed on five "best design" lines because the quantity it prints is an argmax
over an EXACT tie, decided by the last bits of an SVD. Neither was detectable by
reading the file; both needed the probe run. The record warned that ties can
switch, so the divergence was declared -- but nothing in the repository would have
noticed if it had not been.

WHAT IT ASKS. For each certificate with a sibling log: re-run it and compare
stdout to the committed log, byte for byte.

WHAT IT IS NOT. It cannot say WHY a log diverged -- a version line, a tie, a clock,
a path, or a real regression all arrive here as "DIFFERS", and telling them apart
is the reviewer's job, not a parser's. It does not read the record that cites the
log, so it cannot tell a declared divergence from an undeclared one. And it
EXECUTES repository code: a probe with side effects runs them, so the worktree is
re-checked afterwards and a perturbed tree is reported rather than ignored.

A verdict needs something to have been read. Nothing scanned, a probe that will
not run, one that exits non-zero, one that prints nothing, or a perturbed tree is
UNVERIFIED with exit 2 -- never a pass. Precedence is UNVERIFIED > DIFFERS >
IDENTICAL, because a 2 means this run is not a complete measurement and a 1 would
imply it was.

THE ARGUMENT CHANNEL, AND WHY IT IS NOT A GUESS. Some certificates in this
repository REQUIRE a repository root in argv and refuse with a non-zero exit when
given none -- deliberately, because a verdict over nothing read is not a pass.
Until 2026-12-16 this tool ran every subject with no argument at all, so those
refusals arrived as "exited 2" and its tally printed a correct refusal next to a
dead probe, indistinguishable. That gap was reported against this tool by the TOTO
lane census (ARGO-Research #426) and is what `--probe-arg` repairs.

It repairs it WITHOUT sniffing: no text is matched against "usage" or any other
word. Every subject is still run first with NO argument, exactly as before, so a
probe that needs none is unaffected. Only if that first invocation exits non-zero
AND `--probe-arg` was supplied is the subject run a second time with those
arguments appended; if the second invocation succeeds, then the subject REQUIRED
an argument -- measured by the retry, not inferred from its output. Every verdict
says which of the two invocations produced the stdout it compared, because a
verdict that does not name its own invocation is a claim about a run nobody can
identify. With no `--probe-arg`, a non-zero exit says so in as many words: this
tool supplied nothing, so a lawful refusal and a defect are not told apart here.

Each subject runs with its OWN directory as the working directory, so a path given
to `--probe-arg` is resolved there and not from where this tool was started. Pass
absolute paths. Measured, not assumed: relative-from-the-repository-root values
leave all three of the certificates this was written for still refusing.

    python3 -I tools/check_logs_reproduce.py [--timeout N] [--no-tree-check]
        [--probe-arg VALUE]... PATH...
"""
import argparse, pathlib, subprocess, sys

SKIP_DIRS = {"__pycache__", ".git", ".github", "node_modules"}
IDENTICAL, DIFFERS, UNVERIFIED = "IDENTICAL", "DIFFERS", "UNVERIFIED"


def pairs_under(root):
    """Certificate/log pairs: a `.py` with a same-stem `.log` beside it."""
    root = pathlib.Path(root)
    cands = [root] if root.is_file() and root.suffix == ".py" else sorted(root.rglob("*.py"))
    out = []
    for p in cands:
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        lg = p.with_suffix(".log")
        if lg.is_file():
            out.append((p, lg))
    return out


def compare(new, old):
    """Return (verdict, detail). Byte equality first; line numbers only to explain."""
    if new == old:
        return IDENTICAL, ""
    a, b = new.split("\n"), old.split("\n")
    diff = [i + 1 for i in range(max(len(a), len(b)))
            if (a[i] if i < len(a) else "") != (b[i] if i < len(b) else "")]
    first = diff[0] if diff else "-"
    return DIFFERS, f"{len(diff)} line(s), first at {first}"


def invoke(py, timeout, extra):
    """One invocation. Returns (completed_process, None) or (None, reason it did not run)."""
    try:
        return subprocess.run([sys.executable, "-I", py.name] + list(extra), cwd=py.parent,
                              capture_output=True, text=True, timeout=timeout), None
    except subprocess.TimeoutExpired:
        return None, f"did not finish within {timeout}s"
    except OSError as exc:
        return None, f"could not start: {type(exc).__name__}"


def run_pair(py, log, timeout, probe_args=()):
    """Verdict for one pair, plus whether the subject required an argument.

    Returns (verdict, detail, needed_arg) where needed_arg is True only when the
    no-argument invocation failed and the one WITH arguments succeeded -- measured,
    never inferred from the subject's output.
    """
    try:
        committed = log.read_text()
    except (OSError, UnicodeDecodeError) as exc:
        return UNVERIFIED, f"log unreadable: {type(exc).__name__}", False

    cp, why = invoke(py, timeout, ())
    if cp is None:
        return UNVERIFIED, why, False

    used, needed = "", False
    if cp.returncode != 0:
        if not probe_args:
            tail = (cp.stderr.strip().split("\n") or [""])[-1][:60]
            return (UNVERIFIED,
                    f"exited {cp.returncode} with no argument supplied, and none was offered: "
                    f"a probe that requires one is not told apart from a defect here "
                    f"(--probe-arg) -- {tail}", False)
        retry, why = invoke(py, timeout, probe_args)
        if retry is None:
            return UNVERIFIED, f"{why} (with {len(probe_args)} argument(s))", False
        if retry.returncode != 0:
            tail = (retry.stderr.strip().split("\n") or [""])[-1][:60]
            return (UNVERIFIED,
                    f"exited {cp.returncode} with no argument and {retry.returncode} with "
                    f"{len(probe_args)} -- not an argument refusal: {tail}", False)
        cp, used, needed = retry, f" [measured with {len(probe_args)} argument(s)]", True

    if cp.stdout == "":
        return (UNVERIFIED, "produced no stdout, so the log records nothing re-runnable" + used,
                needed)
    verdict, detail = compare(cp.stdout, committed)
    return verdict, (detail + used).strip(), needed


def tree_dirty(paths):
    """Paths git reports as changed under the scanned roots, or None if git cannot say."""
    try:
        cp = subprocess.run(["git", "status", "--porcelain", "--"] + [str(p) for p in paths],
                            capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if cp.returncode != 0:
        return None
    return [l[3:] for l in cp.stdout.split("\n") if l.strip()]


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--no-tree-check", action="store_true")
    ap.add_argument("--probe-arg", action="append", default=[], metavar="VALUE",
                    help="appended to a subject's argv ONLY after it has already failed "
                         "with no argument at all; never to a subject that ran")
    args = ap.parse_args(argv)

    if not args.paths:
        print("UNVERIFIED: no path given. This tool never defaults to a scope of its own.")
        return 2

    found, absent = [], []
    for root in args.paths:
        if not pathlib.Path(root).exists():
            absent.append(root)
            continue
        got = pairs_under(root)
        if not got:
            absent.append(root)
        found.extend(got)

    if absent:
        for root in absent:
            print(f"UNVERIFIED: {root} contributed no certificate/log pair")
    if not found:
        print("UNVERIFIED: nothing scanned. A verdict needs something to have been read.")
        return 2

    if args.probe_arg:
        print(f"argument channel: {len(args.probe_arg)} value(s), offered only to a subject "
              f"that has already failed with none")

    before = None if args.no_tree_check else tree_dirty(args.paths)
    results = []
    for py, log in found:
        verdict, detail, needed = run_pair(py, log, args.timeout, tuple(args.probe_arg))
        results.append((verdict, py, detail, needed))
        print(f"{verdict:<10} {py}  {detail}")

    tally = {v: sum(1 for r in results if r[0] == v) for v in (IDENTICAL, DIFFERS, UNVERIFIED)}
    needed_n = sum(1 for r in results if r[3])
    blind = sum(1 for r in results if r[0] == UNVERIFIED and "none was offered" in r[2])
    print(f"\nscanned {len(found)} pair(s): "
          f"{tally[IDENTICAL]} identical, {tally[DIFFERS]} differing, {tally[UNVERIFIED]} unverified")
    if needed_n:
        print(f"  {needed_n} of them required an argument and were measured only because one "
              f"was supplied")
    if blind:
        print(f"  {blind} exited non-zero with no argument offered: this run cannot say whether "
              f"those are refusals or defects")

    perturbed = []
    if not args.no_tree_check:
        after = tree_dirty(args.paths)
        if before is None or after is None:
            print("tree check: UNAVAILABLE (git did not answer); side effects were not bounded")
        else:
            perturbed = [p for p in after if p not in before]
            if perturbed:
                print(f"tree check: {len(perturbed)} path(s) changed by running these probes: {perturbed}")
            else:
                print("tree check: no scanned path changed")

    if absent or tally[UNVERIFIED] or perturbed or (not args.no_tree_check and (before is None or after is None)):
        print("RESULT=UNVERIFIED. Not a pass and not a failure: this run is not a complete measurement.")
        return 2
    if tally[DIFFERS]:
        print("RESULT=DIFFERS. A committed log no longer matches its certificate's stdout.")
        print("  WHY is not decided here: a version line, a tie, a clock or a real regression")
        print("  all look the same from outside. Read the record that cites the log.")
        return 1
    print(f"RESULT=REPRODUCES over the {len(found)} pair(s) scanned, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
