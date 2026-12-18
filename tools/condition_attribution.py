#!/usr/bin/env python3
"""
Which condition does this certificate's output depend on?

WHY. `check_logs_reproduce.py` says a log DIFFERS and states its own limit: it
"cannot say WHY a log diverged -- a version line, a tie, a clock, a path, or a
real regression all arrive here as DIFFERS". `check_rerun_stability.py` splits
that into NONDETERMINISTIC (two fresh runs disagree) and MACHINE-BOUND (two
fresh runs agree, the committed log does not), and says in turn that it cannot
name why something is machine-bound. On 2026-12-17 THOTH's reviews kept finding
the same shape by hand: a deterministic verdict that was true only under one
condition the record did not name (one training seed in Research #489, one
checker version in #422, one file-name encoding in #419). This tool asks that
question mechanically for the conditions a process can be handed from outside.

WHAT IT ASKS. For each script with a same-stem committed `.log`:
  1. BASELINE: run it twice under a fixed reference condition
     (PYTHONHASHSEED=0, TZ=UTC, LC_ALL=C.UTF-8, cwd = the script's own copy).
     If the two disagree, the script is NONDETERMINISTIC under fixed conditions,
     and nothing can be attributed (that is check_rerun_stability's finding).
  2. VARY ONE CONDITION AT A TIME, everything else held at the reference:
       HASHSEED  PYTHONHASHSEED = 1, 2, 4242   (set/dict-of-str iteration order)
       TZ        TZ = Asia/Tokyo, Pacific/Kiritimati
       LOCALE    LC_ALL = C
       CWD       run from the parent of the copy, with the script path absolute
     A condition is NAMED for a script when at least one of its variants changes
     stdout compared with the baseline.
  3. Record separately whether the baseline equals the committed log, because a
     log written under a different condition reproduces only under it.

VERDICT PER SCRIPT:
  INVARIANT          no varied condition changed stdout (for the sampled values).
  CONDITION_BOUND    one or more conditions named (lists which).
  NONDETERMINISTIC   the baseline disagreed with itself; no attribution made.
  UNVERIFIED         baseline exited non-zero, timed out or printed nothing.

WHAT IT IS NOT. It samples a few values per condition, so INVARIANT is a
lower-bound statement ("not moved by these values"), never proof of
independence. It names only the conditions above. A library version, a CPU, or
a float rounding mode is outside it, and divergence from the committed log with
INVARIANT here still means "machine-bound for an unnamed reason". It EXECUTES
repository code IN PLACE, so that repository-relative reads resolve. (A first
version ran copies of the script directory. On the real tree that turned scripts
that read `../..` into false UNVERIFIEDs, which is the runner's defect reported
as the subject's.) The git worktree is compared before and after each subject,
and a perturbed tree stops the run as UNVERIFIED. It runs with `-B` but not `-I`,
because sibling imports need the script directory on sys.path (same choice and
reason as check_rerun_stability.py). CWD variant: the parent of the script's
directory, with the script given by absolute path.

EXIT. 0 if every scanned script is INVARIANT. 1 if any is CONDITION_BOUND or
NONDETERMINISTIC. 2 (UNVERIFIED) if nothing was scanned, a named root does not
exist or contributed no script/log pair, or any baseline failed. A verdict needs
something to have been read. Precedence: 2 > 1 > 0.

    python3 -I tools/condition_attribution.py [--timeout S] PATH [PATH ...]

Author: THOTH (executor Claude Opus, Claude Code cloud), 2026-12-18. Unreviewed
on first deposit.
"""
import os
import pathlib
import subprocess
import sys

REFERENCE = {"PYTHONHASHSEED": "0", "TZ": "UTC", "LC_ALL": "C.UTF-8"}
VARIANTS = (
    ("HASHSEED", {"PYTHONHASHSEED": "1"}),
    ("HASHSEED", {"PYTHONHASHSEED": "2"}),
    ("HASHSEED", {"PYTHONHASHSEED": "4242"}),
    ("TZ", {"TZ": "Asia/Tokyo"}),
    ("TZ", {"TZ": "Pacific/Kiritimati"}),
    ("LOCALE", {"LC_ALL": "C"}),
    ("CWD", None),
)
STRIP = ("PYTHONHASHSEED", "TZ", "LC_ALL", "LANG", "LANGUAGE", "PYTHONSTARTUP", "PYTHONPATH")


def pairs(roots):
    found, bad_roots = [], []
    for root in roots:
        p = pathlib.Path(root)
        if not p.exists():
            bad_roots.append((root, "does not exist"))
            continue
        files = [p] if p.is_file() else sorted(p.rglob("*.py"))
        mine = [f for f in files if f.suffix == ".py" and f.with_suffix(".log").is_file()
                and "__pycache__" not in f.parts]
        if not mine:
            bad_roots.append((root, "contributed no script with a same-stem .log"))
        found.extend(mine)
    seen, out = set(), []
    for f in found:
        k = f.resolve()
        if k not in seen:
            seen.add(k)
            out.append(f)
    return out, bad_roots


def _tree_state(root):
    if root is None:
        return None
    r = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all"],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def _git_root(path):
    r = subprocess.run(["git", "-C", str(path), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return pathlib.Path(r.stdout.strip()) if r.returncode == 0 else None


def run(script, overrides, cwd_parent, timeout):
    env = {k: v for k, v in os.environ.items() if k not in STRIP}
    env.update(REFERENCE)
    if overrides:
        env.update(overrides)
    target = script.resolve()
    cwd = target.parent.parent if cwd_parent else target.parent
    try:
        r = subprocess.run([sys.executable, "-B", str(target)], cwd=str(cwd), env=env,
                           capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "timed out"
    if r.returncode != 0:
        return None, "exited %d" % r.returncode
    if not r.stdout:
        return None, "printed nothing"
    return r.stdout, None


def attribute(script, timeout):
    root = _git_root(script.resolve().parent)
    before = _tree_state(root)
    try:
        base, err = run(script, None, False, timeout)
        if err:
            return "UNVERIFIED", [], "baseline " + err, None
        again, err = run(script, None, False, timeout)
        if err or again != base:
            return "NONDETERMINISTIC", [], "baseline disagrees with itself" if not err else "rerun " + err, None
        named, notes, timed_out = [], [], False
        for name, ov in VARIANTS:
            out, err = run(script, ov, ov is None, timeout)
            label = name + (("=" + list(ov.values())[0]) if ov else "")
            if err == "timed out":
                # A variant that only ran out of time says nothing about the condition: the
                # census of 2026-12-18 first named HASHSEED for a 19-second study whose variants
                # merely crossed a 20-second limit. Recorded, never attributed.
                notes.append("%s %s" % (label, err))
                timed_out = True
            elif err:
                notes.append("%s %s" % (label, err))
                if name not in named:
                    named.append(name)
            elif out != base and name not in named:
                named.append(name)
        log_match = base == script.with_suffix(".log").read_bytes()
        if named:
            return "CONDITION_BOUND", named, "; ".join(notes), log_match
        if timed_out:
            return "UNVERIFIED", [], "variant timed out, no attribution: " + "; ".join(notes), log_match
        return "INVARIANT", named, "; ".join(notes), log_match
    finally:
        if before is not None and _tree_state(root) != before:
            print("UNVERIFIED: running %s perturbed the worktree; stopped." % script)
            print("RESULT=UNVERIFIED")
            sys.stdout.flush()
            raise SystemExit(2)


def main(argv):
    timeout = 60.0
    args = list(argv)
    if args[:1] == ["--timeout"]:
        timeout = float(args[1])
        args = args[2:]
    if not args:
        print("usage: condition_attribution.py [--timeout S] PATH [PATH ...]")
        print("RESULT=UNVERIFIED (no path named)")
        return 2
    scripts, bad_roots = pairs(args)
    counts = {"INVARIANT": 0, "CONDITION_BOUND": 0, "NONDETERMINISTIC": 0, "UNVERIFIED": 0}
    by_condition = {}
    for root, why in bad_roots:
        print("UNVERIFIED root %s: %s" % (root, why))
    for s in scripts:
        verdict, named, note, log_match = attribute(s, timeout)
        counts[verdict] += 1
        for n in named:
            by_condition[n] = by_condition.get(n, 0) + 1
        lm = "" if log_match is None else (" log=MATCH" if log_match else " log=DIFFERS")
        extra = (" [" + ",".join(named) + "]") if named else ""
        extra += (" (" + note + ")") if note else ""
        print("%-17s %s%s%s" % (verdict, s.as_posix(), lm, extra))
    total = len(scripts)
    print("population: %d script(s) with a same-stem .log; %d INVARIANT, %d CONDITION_BOUND, "
          "%d NONDETERMINISTIC, %d UNVERIFIED" % (total, counts["INVARIANT"], counts["CONDITION_BOUND"],
                                                    counts["NONDETERMINISTIC"], counts["UNVERIFIED"]))
    print("conditions named: " + (", ".join("%s=%d" % kv for kv in sorted(by_condition.items())) or "none"))
    print("SCOPE: varies PYTHONHASHSEED (1,2,4242), TZ (Asia/Tokyo, Pacific/Kiritimati), LC_ALL=C and the "
          "working directory, one at a time, against PYTHONHASHSEED=0/TZ=UTC/LC_ALL=C.UTF-8. INVARIANT means "
          "not moved by these sampled values, never independence.")
    if total == 0 or bad_roots or counts["UNVERIFIED"]:
        print("RESULT=UNVERIFIED")
        return 2
    if counts["CONDITION_BOUND"] or counts["NONDETERMINISTIC"]:
        print("RESULT=CONDITION_DEPENDENCE_FOUND")
        return 1
    print("RESULT=INVARIANT_UNDER_SAMPLED_CONDITIONS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
