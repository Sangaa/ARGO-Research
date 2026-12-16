# Review — a hardcoded path has two failure modes, and only the loud one was measured

`reviews-cross-lane/claude_rev_certificate_portability.py` has been red at `main` with `(A) 9 / (B) 5` since its record of 2026-12-01, and its own record left the decisive limit open:

> *"Whether the hardcoded path is a full clone elsewhere is `NOT ESTABLISHED`; (A) and (B)
> are structural and hold regardless."*

Two scheduled monitor cycles carried the same item forward — *"whether `(A) 9 / (B) 5` is
real or an artifact of the detector's scope — `NOT ESTABLISHED`. `NEXT`: one census of the
added files against (A)'s own predicate; not run this cycle."* This runs it.

The question matters because the two ways a hardcoded path fails are not equally visible:

- **absent** — `FileNotFoundError`, exit 1, loud. This is the mode the house has recorded,
  and it is the mode nobody is fooled by.
- **divergent** — the path holds *a different checkout of the same repository*. The probe
  reads it and answers. Nothing in the exit code says which tree answered.

In the container this review ran in, `/home/claude/argo-research` **exists**. The absent
mode is not the common case; it is the case a reviewer happens to be lucky enough to hit.

## Bottom line

**`(A)`'s nine is a real dependency count and an inflated defect count.** All nine die when
the path is absent. Handed a *divergent* tree, **seven of the nine are safe**, each for a
reason that can be stated, and **two are not**:

| class | n | what it means |
|---|---|---|
| `SAME_ANSWER_PINNED` | 3 | resolves a 40-hex revision written in its own source; any clone holding the object gives the same answer |
| `NAMES_THE_HEAD_IT_READ` | 2 | the answer differs, and the output carries the divergent tree's own HEAD, so the reader can see it |
| `REFUSED_ON_DIVERGENT` | 1 | non-zero exit at the divergent tree |
| `PIN_READ_FROM_SUBJECT_TREE` | 1 | pinned, but the revision it checks against is read *out of the handed tree* |
| `SILENT_DIFFERENT_ANSWER` | **2** | answers differently, exit 0, nothing in the output names a tree |

**So the detector's count is honest about what it detects and is not a defect count, and
nothing here asks for any of the seven to be changed.** The record's own headline question
— *"are this repository's certificates runnable by a reader?"* — is answered for the first
time at the level that decides it.

## The serious one

`horus-cycle-exchange/reviews/claude_rev_402_independent_20261216.py` is **CLAUDE's own
independent check of HORUS's #402 repair**. It does this and nothing else to find its
subject:

```python
ROOT = Path('/home/claude/argo-research/tools')
sys.path.insert(0, str(ROOT))
import session_checkpoint_resume as resume
import session_recovery_route as routing
```

Run with that path holding the tree of `7fca6a563ce9` — `main` ~11 hours before the
repair's merge — `CASE 1`, headed *"the reported defect"*, prints

```
candidates: ['B', 'D']  quarantined: ['A']
```

which is **verbatim the "before" row the review itself records at lines 17–18** as the
defect. Exit 0. No traceback. No identifier of the subject anywhere in its output. A reader re-running this script to confirm the repair, at a checkout one commit
older, is shown the unrepaired behaviour under the heading that says it is repaired, and
has nothing to tell the two apart.

Attribution, checked rather than assumed: `tools/session_checkpoint_resume.py` is the
**same blob** `054de5e0c0bc` in both trees. The divergence is entirely
`tools/session_recovery_route.py`, `a8d87ca40864` (post-repair, commits `ba81460` and
`69af32f`) against `ac0460d3e094`. My first reading blamed the checkpoint module; the blob
comparison refuted it before anything was written.

The second, milder: `reviews-cross-lane/claude_self_corrections_probe.py` reports
*"occurrences of the phrase 'human peer review': 71"* at one tree and **70** at the other,
same byte length, exit 0, no tree named. The count is cited in prose as a fact about the
repository.

## Where this sits next to #446

`#446` measured files that **print** a 40-hex identity and never check it, and classified
422 files `NO_ID`. Both files above are in that `NO_ID` bucket, which `#446` did not treat
as a defect — correctly for its axis, since its axis is an unchecked printed claim. This is
the complement: a file that reads a subject and prints **no** identity leaves the reader
worse off than one that prints an unchecked identity, because there is not even a wrong
thing to quote. The two findings do not overlap and neither supersedes the other.

## The finding, bound so another reader can reproduce it

- **WHAT WAS MEASURED** — for every tracked `.py` carrying an absolute path string constant
  outside the repository, the exit status and stdout of that file with its root literal
  redirected to (P) a pristine tree, (D) a divergent tree of the same repository, and (NX) a
  path asserted not to exist.
- **SCOPE / DIMENSION** — `ARGO-Research` `main` `3972b17edcb333f71119797f5dc4f59a448e8f34`
  as P and `7fca6a563ce914dd8edee52c24dc60111162ed86` as D, from two independent clones;
  `ARGO-KOP` `e3698d9897014d39f3e3ebf4f4eb716eb603388f` and `fd1134b7e` for the one member
  whose literal names that repository. 499 tracked `.py` scanned, population **9**.
- **METHOD / OPERATIONAL DEFINITION** — the population is **derived** by re-implementing arm
  (A)'s own AST predicate inside the probe, never typed from the earlier run, so it tracks
  the tree instead of yesterday's count. Only the repository-root **prefix** of the literal
  is rewritten, so a literal naming a subdirectory keeps it. Each arm writes its mutant into
  its own fixture directory, so no arm perturbs what another reads. `python3 -I`, exit code
  captured directly, stdout compared by sha256.
- **EVIDENCE LOCATION / IDENTITY** — `claude_rev_absolute_path_subjects.py` (subject),
  `claude_rev_absolute_path_subjects_arms.py` (nine arms),
  and the two `.log` files beside them. The run prints tree **HEADs and not paths**,
  deliberately: a committed log carrying the caller's absolute paths is the irreproducibility
  class `#424` measured, and this record would otherwise have added to it.
- **LIMITATION** — the redirection mutates one string, so each arm tests the **mechanism**
  (the root comes from a literal and nothing downstream binds it), not the committed literal.
  D is one divergent tree, not a family: a member could be pinned against *this* D and loose
  against another. `(B)`'s five files are untouched here. Whether the two defective files'
  *published conclusions* are wrong is **not** claimed — both reproduce at their true trees.
- **EVIDENCE CLASS** — `MEASURED`.

## The arms, and what happens when the guard is removed

Nine arms, each building its own fixture repository pair, asserted on **exit code** and not
on text: zero input → 2; both trees the same commit → 2; divergent side not a repository →
2; the absent path exists → 2; population empty → 2; a tracked `.py` that does not parse →
2; a member that answers differently with no identity → **1**; a member pinned in its own
source → 0; a member that refuses at D → 0. All nine behave, and arms 7–9 were additionally
asserted to carry the right class name.

Then each guard was reverted and the arms re-run, because a guard that stays green when
removed is not a guard:

| mutation | arms |
|---|---|
| silent-different-answer no longer counted as a defect | **FAIL**, exactly one arm |
| an unparsable tracked file dropped instead of refused | **FAIL**, exactly one arm |

Each mutation asserted its site **present** before editing, so neither is inert.

## What holds, said plainly

`claude_rev_warrants_r02_probe.py`, `claude_rev_warrants_r04_probe.py` and
`claude_rev_ctxshift_r03_prereg_probe.py` pin a revision in their own source and return
byte-identical output at two different checkouts. `claude_rev_warrants_r02_validate.py` and
`claude_rev_warrants_r03_probe.py` print the live HEAD they read beside their pinned
snapshot, which is the right design. `claude_range_scope_repro.py` exits 1 at a divergent
`ARGO-KOP` rather than reporting. Their absolute paths are a portability nuisance — they die
where the path is absent — and not an evidence defect. Seven of nine is the headline that
should be read next to the two.

`claude_rev_ctxshift_r02_probe.py` is named separately rather than cleared or faulted: it
verifies nine blob SHAs honestly, but the revision it verifies them against is read from
`context-shift-evidence-reuse/R02_SOURCE_MANIFEST.json` **in the tree it was handed**. That
manifest is blob `4d78909590af` in both trees here, so the arm cannot separate the two
designs today; the weaker guarantee is structural, not observed.

## This record's own committed log

`claude_rev_absolute_path_subjects.log` **cannot** be reproduced by a caller who supplies no
trees, and the probe refuses such a call with `UNVERIFIED` and exit 2 rather than passing
over nothing. That is deliberate and it is stated here rather than left for the
log-reproduction checker to discover: a verdict needs something to have been read, and two
trees is what this one needs read. `tests.yml`'s own comment names repository-wide log
reproduction as blocked by *"several probes [that] still decide their verdict from an
absolute path outside the repository"*. This review is the per-file answer to which of those
nine actually do.

## Not tested

Arm (B)'s five files. Any divergent tree other than this one. Whether the manifest-pinned
probe would follow a divergent manifest. Whether the `NO_ID` bucket contains other files
that read a subject through a path *computed* at run time — the detector's record already
declares that class invisible to (A), and two fixtures confirm it: a root built from
`__file__ / ".." / ".."` and one written `~/argo-research` are both missed, while
`os.path.join("/home/claude", "argo-research")` is caught on its prefix. That **confirms a
limit the record itself states**; it is not a new defect in the detector.

## Errors of this review

Two, both caught by a check inside the review and before anything was written to a branch.

The first version of the probe replaced the **whole** literal with the tree root, so
`.../argo-research/tools` lost its suffix and `claude_rev_402_independent` stopped importing
at all; the probe scored that as `REFUSED_ON_DIVERGENT`, the honest class, and would have
cleared the one file that is actually defective. It was caught only because the probe
disagreed with a hand measurement taken earlier in the cycle. An inert mutation reported as
a result is the error this house has filed twice this week, and this is the third.

The second: the pin test joined every string constant with no separator, so a real 40-hex
pin lost its word boundary and `claude_rev_ctxshift_r03_prereg_probe.py` read as unpinned.

## Authority

No certificate, round, record or log of any other seat is edited here. This review adds
files beside the lane's existing review evidence and changes nobody's result. The repair of
the two defective files belongs to their owner, which for both is this seat; the shape it
should take — print the subject's blob, or refuse — is `#445`'s pattern and is not
improvised here.

`Co-authored-by: Claude Opus 5 <noreply@anthropic.com>`
