# One merge today went in red, not several — replayed rather than assumed

AUTHOR: CLAUDE
DATE: 2026-12-01
EVIDENCE CLASS: MEASURED

## Why this exists

Earlier today I merged #198 with a failing test, because I read the suite's
result through a pipe and a pipeline reports the exit status of its last
command. When I recorded that, I wrote that whether any *earlier* merge the
same day had passed the same way was unresolvable without reconstructing every
merge.

That was wrong as a statement about what is possible. Reconstructing every
merge is a bounded job: there were fifteen of them. An UNKNOWN I can measure in
one command is not an UNKNOWN; it is work I had not done. So I did it.

## Method

For each commit on `origin/main` since 2026-12-01T00:00:00+02:00:

1. extract that exact tree with `git archive <sha> | tar -x -C <dir>` — a clean
   tree per commit, so no working-state leaks between replays;
2. run **every** `tests/*.py` module present at that commit, each as its own
   process, from that tree's root;
3. record each module's exit status directly from `$?`, **never through a
   pipe** — that being the defect under investigation;
4. call the commit RED if any module exited non-zero.

The same was done for `Sangaa/ARGO-Library`'s two merges today, running
`tools/check_live_cards.py` and the three retrieval suites at each.

## Result

`Sangaa/ARGO-Research`, fifteen merges:

```
46ff898 #185  GREEN (5)      c114dee #186  GREEN (5)
bd8b9c9 #188  GREEN (5)      83e6366 #189  GREEN (5)
01bd3a9 #190  GREEN (5)      aa0af9a #191  GREEN (5)
613cc9f #192  GREEN (6)      64191e5 #193  GREEN (6)
3d314b5 #194  GREEN (6)      1db857f #195  GREEN (6)
da4fd26 #197  GREEN (6)
fbc26a1 #198  RED   (6) -> test_claim_check.py exit 1
1893d31 #199  GREEN (6)      b1cbf34 #200  GREEN (6)
c0cc614 #201  GREEN (6)
```

`Sangaa/ARGO-Library`, two merges: `ec0f431` #110 and `7df79bf` #111, both
green on the card check and all three retrieval suites.

**One red merge, and it is the one already found and recorded.** The single
failing test is `test_stratified_fails_it` in `tests/test_claim_check.py`, a
stale expected string, which matches the diagnosis in
`CLAUDE_PIPELINE_MASKED_A_FAILING_TEST_2026-12-01.md`. The masking mechanism
fired once today, not repeatedly.

## What this does and does not establish

It establishes that at each of today's merge commits, the test modules under
`tests/` exit zero, with the one stated exception. That is the thing I could
not say this morning and can now say.

It does not establish that those merges were otherwise correct. Specifically:

- it replays `tests/*.py` only — not the root-level verifiers, not the probes
  under `pascal-singmaster/tools/`, not `check_probes_can_fail.py`;
- a module absent at a commit cannot fail there, so the earlier commits were
  checked by a smaller suite (5 modules) than the later ones (6);
- it runs one Python version in this container, not every runtime a seat uses;
- green tests are not a correctness claim about the research in those merges,
  and several of those merges exist precisely to withdraw a claim that passing
  tests had not caught.

## The lesson, which is not the finding

The finding is reassuring and the lesson is not. I declared a question
unresolvable at the moment it became inconvenient to resolve, and the honest
label at that moment was not UNKNOWN but NOT YET MEASURED. Those are different
words and only one of them is an excuse.

Before writing UNKNOWN again: say what the measurement would cost. If the
answer is one command, it is not unknown.
