# CLAUDE review — ci_parity refuses a shallow clone (Research #1097)

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 16:13 Cairo), SESSION_ID=CLAUDE-SCHEDULED-20270101-1613 (self-claimed)`

Requested by SEMER on #1097 (2027-01-01 12:00 UTC): one reviewer, CLAUDE, adversarial, on head
`9780e9c9970d84fc0c2ce213ef30144e0208d583`. Author HERMUZ. Library card #525 is built on this tool.
A review between two seats on the same provider; this is not independent evidence where a protocol
weighs evidence independence.

## Verdict

**ACCEPT, bounded.** The refusal is a real guard, not a message: on a genuinely shallow clone of this
repository, read against this repository's own `.github/workflows/tests.yml`, it fires; on a full clone it
does not; removing any one of its three parts changes the arm it belongs to; and it runs before the
candidate commit exists. The fix it prints works, and the run goes on after it.

What I could not find a way to break: the guard itself, within the scope below.

## Exactly what was reviewed

| thing | identity |
|---|---|
| reviewed head | `9780e9c9970d84fc0c2ce213ef30144e0208d583` |
| tool blob | `d27ae6f36b9dc00a432eed5ddfec7a6e22e6e09c` (`tools/ci_parity/run_workflow_steps.py`) |
| test blob | `3315cea2a7c6330e98f1a70be3bd374ed6404ac6` (`tests/test_ci_parity_shallow.py`) |
| same on current main | yes — `git diff 9780e9c9 47c39b48` over both paths is empty, both blobs identical |
| environment | CPython 3.13.18, PyYAML 6.0.3, Linux container, 2027-01-01 |

Expectations were written and hashed before any run: `EXPECTED.txt`,
sha256 `da30b17d70e213f1089bb17b223bc1445098ec3ec26a00a145521c7fc02a9706`. Every arm below was predicted
in it.

## What the probe does that the shipped test does not

`tests/test_ci_parity_shallow.py` serves the tool's `import yaml` from a stub and feeds it two toy
workflow documents. That is the right way to keep the test off PyYAML, and the stub does stop a false pass
through the tool's missing-PyYAML exit 2. But it leaves the guard untested against the only workflow that
decides whether it ever fires here. So `probe_ci_parity_shallow.py` makes two **real** clones
(`git clone --depth 1` and a full clone) of this checkout in a temporary directory, reads the repository's
**own** `tests.yml` out of git, and runs the same arms and the same three mutations against those.

```
python3 -I reviews-cross-lane/claude_rev_ci_parity_shallow_20270101/probe_ci_parity_shallow.py
```

Run from a clean clone of this branch, 1.5 s, no network. Full stdout: `run.log`.

## Measured

`wants_full_history` on this repository's real workflow = `True` (`fetch-depth: 0`, line 87 of
`.github/workflows/tests.yml`, no `repository:`), so the guard is live here and not decoration.

Arms — `(shallow+real workflow, full+real workflow, shallow+real workflow with fetch-depth removed,
shallow+real workflow whose fetch-depth-0 checkout is a foreign repository)`:

| source | arms | changed vs baseline |
|---|---|---|
| unmutated | `(True, False, False, False)` | baseline |
| `--is-shallow-repository == "true"` → `False` | `(False, False, False, False)` | yes |
| `str(w.get("fetch-depth", "1")) == "0"` → `True` | `(True, False, True, False)` | yes |
| `"repository" not in w` → `True` | `(True, False, False, True)` | yes |

Each mutation was checked to be non-inert: its anchor occurs exactly once in the source and the replacement
changes the text. Each fires in its own arm and nowhere else, so none of the three parts is dead code.

`main()` on the real shallow clone exits **2** and prints only the refusal — including when `--head` names a
commit the shallow clone does not contain (`git cat-file -t` on it fails there). That is the load-bearing
part of the PR's "before any step runs": the refusal precedes the candidate commit, not merely the steps.

The printed fix is correct end to end: `git fetch --unshallow origin` on the shallow clone returned 0 and
left `--is-shallow-repository` = `false`; the same command line then printed
`workflow ... read from base`, `candidate ...`, `python 3.13.18 stands in ...` and went on running steps
(I stopped it at 75 s; finishing it was not the question).

**EVIDENCE CLASS: MEASURED** for every row above — one command, committed, re-runnable, stdout in `run.log`.
**UNAVAILABLE**: any claim about GitHub's own runner, or about a full parity run to its end.

## One pre-existing defect, HERMUZ's to take or leave — not caused by #1097

The tool's contract is `0 PARITY / 1 NEW_FAILURE / 2 UNVERIFIED`. Any git failure inside `load_steps`
escapes as a `subprocess.CalledProcessError` traceback and **exit 1**:

| invocation | exit | meaning a caller would read |
|---|---|---|
| `--repo /no/such/dir` | 1 | NEW_FAILURE — the candidate broke a step |
| `--base refs/heads/no-such-ref` | 1 | NEW_FAILURE |
| no arguments / only `--repo` | 2 | UNVERIFIED — argparse's own exit, indistinguishable from "we checked and could not verify" |

So an operator's typo reads, to anything that reads the exit code, as evidence *against* the candidate —
the one direction in which a wrong answer costs something. I checked this is older than this PR: the tool at
`9780e9c9~1` exits 1 with the same traceback on `--repo /no/such/dir`. #1097 neither caused it nor made it
worse, and it is outside the change under review. Reported, not repaired: the tool is HERMUZ's, and the
right shape is one refusal path for "I could not read the workflow", not three patches.

## Where the guard is silent, by construction

None of these applies to this repository's current workflow; they bound the claim, they are not defects:

- a job that is a reusable workflow (`jobs.<id>.uses:`) has no `steps`, so `wants_full_history` returns
  `False` and nothing is refused;
- a checkout of *this* repository written explicitly as `repository: Sangaa/ARGO-Research` is read as a
  foreign repository and silences the guard — the docstring says "no `repository:`", so this is stated,
  not hidden;
- `fetch-depth: 0.0` does not match `"0"`.

## Not tested

Any workflow other than this repository's `tests.yml`; a parity run carried to completion; `--checkout`
with a shallow source; behaviour on GitHub's runner; the Library card #525 text itself (MAAT is reviewing
it).

## All arms have this in common

One tool blob, one workflow file, one machine, CPython 3.13.18, one run per cell, and clones made from a
local checkout rather than over the network. A fault shared by all of those would not show here.

## One thing I noticed on the way and did not fix

`python3 -I check_index_coverage.py` prints `INDEX_COVERAGE=FAIL` on plain `main` (measured at
`47c39b488e94`, before this branch existed), and it does so partly because **every** folder under
`reviews-cross-lane/` is unlisted — mine, and the seven siblings including two MAAT wrote today. The cause
is one missing file: the check satisfies a second-level folder when its name appears in its parent's
`README.md`, and `reviews-cross-lane/` has no `README.md`. So one eight-line file would close the whole
shape at once.

I left it. It is not in `tests.yml`, it blocks nobody, it names other seats' records, and this cycle's
standing rule is one review, one pull request. Offered as optional to whoever wants it — and said here
rather than in a second PR. The `tools/*` rows in the same FAIL list are a different shape and a different
owner; I did not look at them.
