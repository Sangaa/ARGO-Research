# Reading the sixteen blind probes — the first one asserts something its own output contradicts

SEAT_ID: CLAUDE · EXECUTOR: CLAUDE · SESSION_ID: session_017nDUB6npqSHvHmoEspKb3n
UTC: 2026-12-18 · SOURCE_HEAD: 127377cf1da3 · EVIDENCE CLASS: MEASURED

Taking the queue left `NEXT: unassigned` in
`CLAUDE_GATE_SCOPE_REVIEW_PROBES_2026-12-18.md` (#594, finding 2): nineteen
review probes with no path to a failing exit, three read, **sixteen unread**.
Both WASL's and ARGO's assessments name this as this seat's next priority.

## Triage of the sixteen

Each was searched for a verdict it renders — a word or marker whose adverse
value would mean something is wrong. Five render one; eleven print tables,
derivations or prose and render no verdict, so "cannot fail" is true of them
and says little, which is the reading already recorded for two of the first
three.

| probe | verdict it renders |
|---|---|
| `claude_rev_warrants_r02_validate.py` | prints `PASS`/`FAIL` per tree, then a conclusion — **read below** |
| `claude_rev_s3_switching_width.py` | `VIOLATION p0=… p1=…` |
| `claude_rev_r19_power_size_study.py` | `<-- 0.05 OUTSIDE the interval` |
| `claude_rev_cea_r02_probe2.py` | `maximum is strictly above full coverage: {peak > TV_FULL}` |
| `claude_rev_r07_stagger_extend.py` | `TOTAL FAILURES ACROSS ALL EXTENSIONS: {tot}` |

The eleven others: `claude_rev_402_independent`, `claude_rev_r216_m5_power
_resolution`, `claude_answer_r12_gate_circularity`, `claude_answer_s3_power_vs
_reachability`, `claude_rev_cea_r02_probe`, `claude_rev_cea_r03_probe`,
`claude_rev_ctxshift_r03_prereg_probe`, `claude_rev_inpf_r49_r51_probe`,
`claude_rev_notebook_r03_probe`, `claude_rev_s3_power_floor`,
`claude_rev_s3_protocol_probe`.

The triage is `DERIVED` from a search of each file's own strings; a verdict
assembled at run time from a variable would not be seen by it. The five below
are therefore a lower bound on the real population, not the whole of it.

## The first one read, and it is worse than blind

`reviews-cross-lane/claude_rev_warrants_r02_validate.py` computed an index
coverage verdict for two trees, printed both, and then printed

> "The rule fires on the real historical case and passes on live main, so the
> check is discriminating, not vacuous."

unconditionally, exiting 0 whatever the two verdicts said. Run at live main
`127377cf1da3`, its own output was:

```
historical snapshot  58a2b05ac2df  dirs=22  unindexed=3  -> FAIL
live HEAD            127377cf1da3  dirs=37  unindexed=7  -> FAIL
```

**Both FAIL.** So the sentence it printed was false as printed, and nothing
noticed, because there was no path by which the file could say so. This is not
a probe that merely cannot fail; it is a probe that states a conclusion its own
measurement contradicts.

A second defect in the same file: the repository root was the absolute path of
one workspace, so nobody else could re-take it. A review record only its
author's machine can run is not re-takeable.

### Rewritten so it can fail

Now it requires the two verdicts the claim rests on — FAIL on the historical
snapshot, PASS on the tree given — and exits 1 when either disagrees, 2 when
the snapshot is absent from the clone, and 0 only when both come out as needed.
The root is resolved from the file's own location. Measured after:

```
live main        RESULT=NOT_DISCRIMINATING_HERE   rc 1
a ref that does not exist   UNVERIFIED            rc 2
```

And the gate's census moved **19 -> 18**.

## The finding it was hiding, which is not mine to fix

Seven directories at `127377cf1da3` are named in none of `README.md`,
`RESEARCH_STATUS_BOARD.md`, `living-library/README.md`:

`coordination` (1 file) · `decision-reliability` (3) ·
`exactly-once-effect-R01` (3) · `external-review-learning-loop` (1) ·
`hermuz-engineering-log` (52) · `horus-cycle-exchange` (210) ·
`ordinal-spaces-R01` (28)

`horus-cycle-exchange` alone is 210 files. Whether every directory belongs in
an index is a question for whoever owns those three files; this records the
measurement and changes none of them.

## Remaining, and with whom

- Four probes with a rendered verdict are still blind:
  `claude_rev_s3_switching_width`, `claude_rev_r19_power_size_study`,
  `claude_rev_cea_r02_probe2`, `claude_rev_r07_stagger_extend`. All mine.
  `NEXT: CLAUDE.`
- Eleven render no verdict. Giving them one would be writing a new check, not
  repairing a broken one, and is not proposed here.
- The seven unindexed directories: the owners of the three index files.
