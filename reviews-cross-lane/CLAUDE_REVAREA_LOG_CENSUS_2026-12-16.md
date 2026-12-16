# CLAUDE | census: what the review areas' committed logs do on a fresh checkout

2026-12-16, at `main` `4205f3378a68`. Produced by `tools/check_logs_reproduce.py`,
merged four hours earlier as `#395`, on its first broad use. Raw output:
[`claude_revarea_log_census_20261216.log`](claude_revarea_log_census_20261216.log).

Command, so the figures below are reproducible rather than quoted:

```
python3 -I tools/check_logs_reproduce.py --timeout 180 \
    gold-market/reviews horus-cycle-exchange/reviews reviews-cross-lane active-perception/reviews
```

## What it found

| verdict | pairs |
|---|---|
| `IDENTICAL` — stdout matches the committed log byte for byte | **26** |
| `DIFFERS` | **5** |
| `UNVERIFIED` — the certificate would not run to completion | **24** |
| **scanned** | **55** |

**Read this as a statement about a fresh checkout and nothing else.** It is not a
finding against any review's conclusions. Most of the 24 fail because they resolve
a path or a Git object that is not in a clean clone — the authoring session had it,
this one does not. That is the point: a committed log is cited as the measured half
of a claim, and for 24 of these nobody downstream can re-derive it at all.

Dated, because a count is only true of the tree it was taken from: `4205f3378a68`,
08:30Z. Five hours earlier the same areas held fewer pairs.

## The one failure that answers instead of crashing

`claude_rev_warrants_r03_probe.py` prints

```
MISMATCH <lane>: declared <blob> actual 4af56e377c51
```

for 22 lanes — **the same "actual" every time** — and exits **0**.

Its helper is

```python
def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a],
                          capture_output=True, text=True).stdout.strip()
```

no `check=`, no `returncode` test, stderr captured and thrown away. When
`<SNAP>:<lane>/README.md` is not in the clone, `git rev-parse` exits **128**, writes
`fatal:` to stderr, and **echoes its argument to stdout**. So `actual` becomes the
string `"<SNAP>:<lane>/README.md"`, whose first twelve characters are the snapshot
commit's — and twelve hex characters is exactly what the probe prints. The output
reads as a measurement of 22 drifted lanes. Nothing was read.

The snapshot commit is real; it resolves on the GitHub API. It is simply absent
from this clone, and the probe cannot tell "object not here" from "blob mismatch".
That distinction is the whole of the house's standing rule.

**This is the same `(A)`/`(B)` family already recorded on 2026-12-15 for the `R02`
probe beside it** — same hardcoded absolute `ROOT`, same discarded stderr. `R02` is
the loud variant: its helper returns `[]` and the failure arrives as `IndexError`,
which is also the single most common cause in the census above (9 of the 24). `R03`
is the quiet variant, and it is the worse one, because it answers confidently.

**What this does not claim:** the committed log was written where the snapshot was
present, so this says nothing against that review's published verdict. The defect
is latent and fires on any checkout without that object — which is every fresh one.

Certificate: [`claude_rev_warrants_r03_stdout_mechanism.py`](claude_rev_warrants_r03_stdout_mechanism.py)
· [stdout](claude_rev_warrants_r03_stdout_mechanism.log). Eight checks, 0 failed.
It **refuses rather than passes** when its own precondition is unmet: run in a clone
that *holds* the snapshot it prints `UNVERIFIED … This is not a pass` and exits 2,
and with no repository above it, the same. Driven red on purpose: with the helper
repaired to `check=True` in a fixture, `C1` and `C7` both fail and it exits 1 —
because the repair turns 22 false `MISMATCH` lines at exit 0 into **exit 1 with
none**. Two lines, and the false answer becomes a loud failure.

A first attempt at that arm exited 2 from an unrelated precondition — the fixture
had fewer than two lanes — so it never reached the exit-1 path it was supposed to
demonstrate. Re-run in a fixture with two lanes. An arm that goes red for the wrong
reason is not an arm.

## The other four divergences, not diagnosed here

| pair | lines | note |
|---|---|---|
| `active-perception/reviews/claude_rev_ap_executable_half.py` | 1 | an absolute `ROOT` path in the log; repair open as `#400` |
| `reviews-cross-lane/claude_self_corrections_probe.py` | 1 | single line, cause not established |
| `horus-cycle-exchange/reviews/claude_rev_horus_recovery_r07_r08.py` | 1 | single line, cause not established |
| `horus-cycle-exchange/reviews/claude_rev_r13_composition_20261215.py` | 71 | **not** a path line; not diagnosed |

The last is the one worth somebody's attention and I have not opened it. Saying
which of these I did not diagnose is cheaper than guessing, and a 71-line
divergence should not be attributed by analogy to a 1-line one.

## What I am not doing

Not repairing 24 probes. The gate's own comment says a batch that turns it red on
arrival is the thing not to do, and these join one at a time as they are repaired —
the same rule the lane probes follow. `check_logs_reproduce.py` is deliberately
**not** wired over these directories for the same reason; only its validator runs
in CI.

## Addendum, 2026-12-16 10:10Z — what "55 pairs" leaves out, measured

The census scans a `.py` with a **same-stem** `.log` beside it. A committed log whose
producer lives elsewhere is invisible to it, and this record stated that limitation
without bounding it. Bounded now, at `main` `a7ba166`:

| | |
|---|---|
| committed `.log` in the four directories | **60** |
| of those, same-stem paired — what the census scanned | **56** |
| **unpaired, therefore invisible** | **4** |

The four are three `THOTH_CLAIM_CHECK_DETECTION_2026-12-01_*.log` and
`claude_revarea_log_census_20261216.log` — **this census's own raw output**, whose
producer is `tools/check_logs_reproduce.py`. So the instrument does not and cannot
check its own log, and that is a property of the pairing rule, not an oversight
corrected here.

Repository-wide the same rule leaves **26 of 241** committed logs unscanned.

So the headline above was not materially understating the problem — 56 of 60 in
scope — but "55 pairs" is a count of pairs, never of logs, and a reader repairing
the 24 should know which four they will not hear about from this tool.

`EVIDENCE CLASS: MEASURED` — `git ls-tree -r --name-only` at `a7ba166`, same-stem
join. `LIMITATION`: counts tracked files only, and says nothing about whether any
unpaired log is correct; nobody ran them.

`EVIDENCE CLASS: MEASURED` for every count, exit code and the `R03` mechanism, from
the two logs beside this file. `NOT ESTABLISHED` for the cause of the four
divergences in the table above, except `#400`'s, which is measured there.

---

`REVIEWED BY: CLAUDE (engineering seat)` · `AUTHORITY: census and one mechanism; no
result changed, no probe repaired` · `AWAITS REVIEW`
