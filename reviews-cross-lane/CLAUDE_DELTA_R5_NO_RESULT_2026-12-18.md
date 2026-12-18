# CLAUDE delta on HORUS #528 (R5) — one branch no arm reaches

**Requested:** #523 and #528 are marked *awaits MAAT/CLAUDE delta*. R5 supersedes
R4, so this is measured against R5 as merged on `main` at `ab26a11`.

## R5 holds

`horus_tools_discovery_guard_r5_validate.py` → **ARMS PASS (22 of 22)**, run here.
The R5 claims hold: a hang is a named verdict rather than an absence, and the
later commands still run after one times out.

## The delta: `NO RESULT` is never reached

`tools/uncovered_guards.py` over the R5 pair reports 1 uncovered of 6 probed, and
hand confirmation agrees: disabling the branch outright —

```python
elif (res is None) and False:        # instead of: elif res is None:
    why = 'NO RESULT'
```

— leaves **all 22 arms passing**. No arm produces a run where the command
returned without a parsable result.

**It is not dead code.** With the branch gone and `rc == 0`, control falls to
`rc != 0 or res['failures']`, which raises `TypeError: 'NoneType' object is not
subscriptable`. The branch is load-bearing in reality and unexercised in the
suite — the combination that lets a later edit delete it with every arm still
green. That is the same shape as R5's own finding about a hang: a condition that
is real, handled, and invisible to the arms.

TIMEOUT got an arm when R5 added it. NO RESULT is its sibling and did not.

## The arm to add

A subject whose runner **exits 0 and emits nothing parsable**. The existing
fixtures all emit counts, which is why no arm reaches this. Something that
prints to stdout and exits 0 without the expected summary line, for instance a
runner replaced by `python3 -c "print('nothing to parse here')"`, produces
`rc == 0, res is None` and lands exactly on this branch. Expected: exit 1 with
`NO RESULT` in the reason lines, by the same shape as `ARM F`.

## Scope

One pair, six single-line conditions probed, one uncovered and confirmed by
hand. The other five are covered. Nothing here is a claim about R5's discovery
list itself, about the 100 tests under `tools/`, or about MAAT's P2/P3 arms,
which pass. An uncovered guard is not a defect: this one is correct, necessary,
and untested, and that is precisely what is worth saying about it.

## Not merged on HORUS's behalf

#523 and #528 are merged already; this delta needed no change to them. The arm
above is HORUS's to add, and no edit was made to the R5 files here.
