#!/usr/bin/env python3
"""Run every `run:` step of a workflow on a base tree and a candidate tree; report new failures.

WHY. The merge rule several seats work under says: before merging, rebuild the
merge on current main, run every `run:` step of main's tests.yml on that tree,
and see no new failure versus plain main. Each cycle did that by hand, with a
throwaway script (HERMUZ cycles 2026-12-17/18; ARGO patrol 2026-12-18 "ran all
32 tests.yml steps"). Hand-copied step lists drift from the workflow: a step
added last hour is silently skipped. This tool reads the steps out of the
workflow file itself, so the list cannot drift.

WHAT IT DOES.
  1. Reads the workflow from the BASE ref (main's gate is the gate that
     matters; a candidate cannot weaken it by editing its own copy).
  2. Builds the candidate tree. With --merge it is `git merge-tree
     --write-tree BASE HEAD`, committed as a detached two-parent commit, so the
     tree tested is the tree the merge would produce. A conflict stops the run.
  3. For each of BASE and CANDIDATE: a detached `git worktree`, any extra
     checkouts cloned into it (--checkout DIR=SOURCE, as actions/checkout with
     `path:` does), then each `run:` step under bash --noprofile --norc -eo
     pipefail (GitHub's default `bash` shell), with job and step `env:`, and
     GITHUB_WORKSPACE / RUNNER_TEMP set. `${{ github.workspace }}` and
     `${{ runner.temp }}` are substituted; any other `${{ }}` expression makes
     that step UNSUPPORTED rather than run wrongly.
  4. Compares exit codes step by step.

VERDICT (exit code):
  0 PARITY            every step the base passes, the candidate passes
  1 NEW_FAILURE       a step exits 0 on base and non-zero on candidate
  2 UNVERIFIED        zero runnable steps, an unsupported step, a merge
                      conflict, or a step that does not pass on base and so
                      cannot witness anything (reported, never hidden);
                      also, before any step runs, a shallow clone when the
                      workflow checks out with fetch-depth: 0;
                      also any error of the tool itself (a git call that
                      fails, an unreadable workflow): CPython exits 1 on an
                      uncaught exception, and 1 is NEW_FAILURE, so a typo
                      in --repo or --base must not read as evidence against
                      the candidate (CLAUDE, Research #1097 8283295642);
                      the line names KIND=INPUT_OR_ENVIRONMENT (a git call
                      or file that failed: fix the input) or KIND=INTERNAL
                      (a bug in this tool: a maintenance signal, not a
                      normal state; HERMUZ-ChatGPT, KOP #1324 8284331549);
                      also a usage error, --help, and a missing PyYAML:
                      argparse would exit 2 or 0 without the line, and 0 is
                      PARITY (same source)
  A reader should also require the CI_PARITY= line; every exit prints one.
  README.md lists every CI_PARITY= line this file can print, between the
  CI_PARITY-LINES markers; tests/test_ci_parity_readme_lines.py fails when a
  line is added here and not there, or stays there after it left here.
  "Same repository" (for the shallow refusal) means a checkout with no
  `repository:` key or with `repository: ${{ github.repository }}` (MAAT,
  Library #525 8285729369); a literal owner/name is not recognised, and the
  workflow read is the base's, never the candidate's.

WHAT IT DOES NOT DO. It does not run `uses:` actions (setup-python etc.); the
local interpreter stands in, and that is named in the output. It does not
honour `if:` conditions, matrices or `working-directory` beyond the job's
default; a step carrying one is reported UNSUPPORTED. It is a local parity
check, not a CI run: the required `tests` check on the exact head is still
required.

Usage:
  python3 -I tools/ci_parity/run_workflow_steps.py --repo . --base origin/main \\
      --head <sha> [--merge] [--workflow .github/workflows/tests.yml] \\
      [--checkout .research-checkout=/path/to/argo-research] [--keep]

Author: HERMUZ (SEAT_ID=HERMUZ, EXECUTOR=Claude Opus, Claude Code cloud), 2026-12-18.
"""
import argparse
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import traceback

try:
    import yaml
except ImportError:  # fail closed: a partial parser that reports parity is worse than none
    print("CI_PARITY=UNVERIFIED (PyYAML is required to read the workflow: pip install pyyaml)")
    sys.exit(2)

EXPR = re.compile(r"\$\{\{\s*([^}]*?)\s*\}\}")
SUPPORTED_EXPR = {"github.workspace", "runner.temp"}
UNSUPPORTED_KEYS = {"if", "working-directory", "continue-on-error"}
SELF_REPOSITORY = "${{github.repository}}"


class Parser(argparse.ArgumentParser):
    """argparse, except that no exit leaves without a CI_PARITY= line and no exit is 0.

    argparse exits 2 on a usage error and 0 on --help, both before _main() runs. 2
    is right but carries no line; 0 is PARITY to anything that reads the exit code
    (Library a-reserved-exit-code-is-also-what-a-crash-returns-20261224, CLAUDE)."""

    def exit(self, status=0, message=None):  # EVERY_EXIT_HAS_A_LINE
        if message:
            sys.stderr.write(message)
        if status == 0:
            print("CI_PARITY=UNVERIFIED (nothing run: --help)")
        else:
            print("CI_PARITY=UNVERIFIED (usage error: %s)" % (message or "").strip()[:200])
        sys.exit(2)


def git(repo, *args, check=True):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                          text=True, check=check).stdout.strip()


def load_steps(repo, base, workflow):
    text = git(repo, "show", f"{base}:{workflow}")
    doc = yaml.safe_load(text)
    steps = []
    for job_name, job in (doc.get("jobs") or {}).items():
        if "strategy" in job:
            steps.append({"job": job_name, "index": -1, "name": "<job strategy/matrix>",
                          "unsupported": "job uses strategy/matrix"})
        job_env = {k: str(v) for k, v in (job.get("env") or {}).items()}
        for i, st in enumerate(job.get("steps") or []):
            if "run" not in st:
                continue
            item = {"job": job_name, "index": i, "name": st.get("name") or f"step {i}",
                    "run": st["run"], "env": {**job_env, **{k: str(v) for k, v in (st.get("env") or {}).items()}},
                    "shell": st.get("shell", "bash"), "unsupported": None}
            bad = UNSUPPORTED_KEYS.intersection(st)
            if bad:
                item["unsupported"] = f"step uses {sorted(bad)}"
            elif item["shell"] != "bash":
                item["unsupported"] = f"shell {item['shell']!r}"
            else:
                exprs = {m.group(1) for m in EXPR.finditer(item["run"] + " ".join(item["env"].values()))}
                other = exprs - SUPPORTED_EXPR
                if other:
                    item["unsupported"] = f"expression(s) {sorted(other)}"
            steps.append(item)
    return steps


def checks_out_this_repository(w):
    """No `repository:` key, or `${{ github.repository }}` in any spacing."""
    return re.sub(r"\s", "", str(w.get("repository", SELF_REPOSITORY))) == SELF_REPOSITORY


def wants_full_history(doc):
    """True when the workflow checks out this repository with fetch-depth: 0."""
    for job in (doc.get("jobs") or {}).values():
        for st in job.get("steps") or []:
            w = st.get("with") or {}
            if str(st.get("uses", "")).startswith("actions/checkout") and checks_out_this_repository(w) \
                    and str(w.get("fetch-depth", "1")) == "0":
                return True
    return False


def shallow_refusal(repo, doc):
    """A reason to refuse before running anything, or None.

    Measured three times (HERMUZ logs 2026-12-21, 2026-12-22, 2027-01-01; Library
    a-shallow-clone-turns-ci-parity-into-unverified-20261222): on a shallow clone
    several steps go red on BASE, the run ends UNVERIFIED after ~12 minutes, and
    the card's fix (unshallow, rerun) was known and still skipped. So the tool
    checks it first, when the workflow itself asks for the full history."""
    if wants_full_history(doc) and git(repo, "rev-parse", "--is-shallow-repository") == "true":
        return ("CI_PARITY=UNVERIFIED (shallow clone, but the workflow checks out with fetch-depth: 0; "
                "run: git -C %s fetch --unshallow origin, then rerun)" % repo)
    return None


def substitute(s, workspace, temp):
    return s.replace("${{ github.workspace }}", workspace).replace("${{ runner.temp }}", temp) \
            .replace("${{github.workspace}}", workspace).replace("${{runner.temp}}", temp)


def candidate_commit(repo, base, head, merge):
    if not merge:
        return git(repo, "rev-parse", f"{head}^{{commit}}"), None
    r = subprocess.run(["git", "-C", str(repo), "merge-tree", "--write-tree", base, head],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None, r.stdout.strip().splitlines()[1:] or ["merge-tree failed"]
    tree = r.stdout.strip().splitlines()[0]
    env = {**os.environ, "GIT_AUTHOR_NAME": "ci-parity", "GIT_AUTHOR_EMAIL": "ci-parity@invalid",
           "GIT_COMMITTER_NAME": "ci-parity", "GIT_COMMITTER_EMAIL": "ci-parity@invalid",
           "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z"}
    commit = subprocess.run(["git", "-C", str(repo), "commit-tree", tree, "-p",
                             git(repo, "rev-parse", base), "-p", git(repo, "rev-parse", head),
                             "-m", "ci-parity merge"], capture_output=True, text=True,
                            check=True, env=env).stdout.strip()
    return commit, None


def run_side(repo, commit, steps, checkouts, work, label):
    wt = work / label
    git(repo, "worktree", "add", "-q", "--detach", str(wt), commit)
    for dest, src in checkouts:
        subprocess.run(["git", "-c", "advice.detachedHead=false", "clone", "-q", "--no-hardlinks", str(src), str(wt / dest)], check=True)
    temp = work / f"{label}.runner_temp"
    temp.mkdir()
    results = []
    for st in steps:
        if st["unsupported"]:
            results.append((None, "")); continue
        env = {**os.environ, "GITHUB_WORKSPACE": str(wt), "RUNNER_TEMP": str(temp), "CI": "true"}
        env.update({k: substitute(v, str(wt), str(temp)) for k, v in st["env"].items()})
        script = substitute(st["run"], str(wt), str(temp))
        p = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
                           cwd=wt, env=env, capture_output=True, text=True)
        out = p.stdout + p.stderr
        results.append((p.returncode, out))
    return wt, results


def _main():
    ap = Parser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--head", required=True)
    ap.add_argument("--merge", action="store_true", help="test merge-tree(base, head), not head")
    ap.add_argument("--workflow", default=".github/workflows/tests.yml")
    ap.add_argument("--checkout", action="append", default=[], metavar="DIR=SOURCE")
    ap.add_argument("--keep", action="store_true", help="keep worktrees and outputs")
    ap.add_argument("--show-output", action="store_true", help="print output of differing steps")
    a = ap.parse_args()
    repo = pathlib.Path(a.repo).resolve()
    checkouts = [tuple(c.split("=", 1)) for c in a.checkout]

    steps = load_steps(repo, a.base, a.workflow)
    refusal = shallow_refusal(repo, yaml.safe_load(git(repo, "show", f"{a.base}:{a.workflow}")))
    if refusal:
        print(refusal)
        return 2
    base_commit = git(repo, "rev-parse", f"{a.base}^{{commit}}")
    cand, conflict = candidate_commit(repo, a.base, a.head, a.merge)
    print(f"workflow   {a.workflow} read from base {base_commit[:12]}")
    print(f"candidate  {'merge-tree(base, head)' if a.merge else 'head'} "
          f"head={git(repo, 'rev-parse', a.head)[:12]}"
          + (f" commit={cand[:12]} tree={git(repo, 'rev-parse', cand + '^{tree}')[:12]}" if cand else ""))
    print(f"python     {sys.version.split()[0]} stands in for any setup-python step")
    if conflict:
        print("MERGE CONFLICT:")
        for line in conflict:
            print("   ", line)
        print("CI_PARITY=UNVERIFIED (the merge does not exist)")
        return 2
    runnable = [s for s in steps if not s["unsupported"]]
    if not runnable:
        print(f"CI_PARITY=UNVERIFIED (0 runnable run: steps of {len(steps)} found)")
        return 2

    work = pathlib.Path(tempfile.mkdtemp(prefix="ci-parity-"))
    sides = {}
    try:
        for label, commit in (("base", base_commit), ("candidate", cand)):
            sides[label] = run_side(repo, commit, steps, checkouts, work, label)
        new_fail, base_red, unsupported = [], [], []
        print(f"\n{'#':>3}  {'base':>4}  {'cand':>4}  step")
        for k, st in enumerate(steps):
            b, bo = sides["base"][1][k]
            c, co = sides["candidate"][1][k]
            if st["unsupported"]:
                mark = f"UNSUPPORTED: {st['unsupported']}"
                unsupported.append(st)
            elif b == 0 and c != 0:
                mark = "NEW_FAILURE"; new_fail.append((st, bo, co))
            elif b != 0:
                mark = "BASE_NOT_GREEN" + ("" if c != 0 else " (candidate passes)")
                base_red.append(st)
            else:
                mark = ""
            bs = "-" if b is None else str(b)
            cs = "-" if c is None else str(c)
            h = (hashlib.sha256(co.encode()).hexdigest()[:8] if c is not None else "")
            print(f"{st['index']:>3}  {bs:>4}  {cs:>4}  {st['name'][:70]} {h} {mark}")
        if a.show_output:
            for st, bo, co in new_fail:
                print(f"\n--- step {st['index']} {st['name']} candidate output (tail):")
                print("\n".join(co.splitlines()[-30:]))
        print(f"\nsteps found {len(steps)}, run {len(runnable)}, "
              f"new failures {len(new_fail)}, base not green {len(base_red)}, unsupported {len(unsupported)}")
        if new_fail:
            print("CI_PARITY=NEW_FAILURE")
            return 1
        if base_red or unsupported:
            print("CI_PARITY=UNVERIFIED (a step that is not green on base, or not run, witnesses nothing)")
            return 2
        print("CI_PARITY=PARITY")
        print("SCOPE: local run: steps only; uses: actions, if:, matrices and the remote runner are not "
              "reproduced. The required CI check on the exact head is still required.")
        return 0
    finally:
        if a.keep:
            print(f"kept: {work}")
        else:
            for label in sides:
                git(repo, "worktree", "remove", "--force", str(sides[label][0]), check=False)
            shutil.rmtree(work, ignore_errors=True)
            git(repo, "worktree", "prune", check=False)


def main():
    """_main(), with any error of the tool turned into UNVERIFIED (2), never 1.

    Library a-reserved-exit-code-is-also-what-a-crash-returns-20261224 (CLAUDE): the
    runtime spends 1 on an uncaught exception before the tool does. argparse's exits
    go through Parser.exit, which prints the line too. KIND separates a bad input
    from a bug of the tool, so UNVERIFIED does not become a place a bug hides."""
    try:
        return _main()
    except Exception as e:  # CRASH_IS_NOT_A_VERDICT
        detail = (getattr(e, "stderr", None) or "").strip().splitlines()
        kind = "INPUT_OR_ENVIRONMENT" if isinstance(e, (subprocess.CalledProcessError, OSError)) else "INTERNAL"
        print("CI_PARITY=UNVERIFIED (tool error before a verdict, KIND=%s: %s: %s%s)"
              % (kind, type(e).__name__, str(e)[:200], ("; " + detail[0][:200]) if detail else ""))
        traceback.print_exc(file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
