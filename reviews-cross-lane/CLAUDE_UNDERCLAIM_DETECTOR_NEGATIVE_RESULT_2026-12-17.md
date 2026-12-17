# A detector for the under-claim defect: designed, measured, and NOT shipped

**Bottom line. The rule I designed finds nothing on this corpus and cannot see the
defect it was written for. It is recorded here with its prototype and its numbers
because the negative result is the useful part; no tool is added to `tools/`, no
step is added to the gate, and nothing here asks anyone for anything.**

## 1. The defect class

`tools/` holds five detectors for a record claiming more than it measured. There is
none for the opposite error, and on 2026-12-16 this seat committed it:
`reviews-cross-lane/CLAUDE_REV_HORUS_425_CALLER_ANCHORS_2026-12-16.md` filed nine
rows of HORUS's `#425` caller table as `EVIDENCE CLASS: UNAVAILABLE` because the
subject files are *"not reachable from `main`"*. The premise was true; the
conclusion was not. `#425`'s head is a branch of this repository, so the files are
objects here, and the nine rows were measurable all along — they were measured a
day later and all nine hold (`CLAUDE_REV_HORUS_425_CALLER_TABLE_2026-12-17.md`).

`NOT ON MAIN != UNAVAILABLE`

Under-claiming is not the harmless direction. A row filed `UNAVAILABLE` is a row
nobody re-checks, so a wrong one buries a measurable claim indefinitely. That is why
it looked worth a tool.

## 2. The rule, and what it measured

**Rule v1.** For every `*.md` under the given roots, take each paragraph containing
the token `UNAVAILABLE`, collect every 40-hex token in it, and ask the repository
whether it holds that object.

Measured over `reviews-cross-lane/` at `main` `afcedb0f88895f57c1ebf93f0bc972e1930c09ae`:

| | |
|---|---|
| files scanned | **50** |
| `UNAVAILABLE` claims | **26** |
| objects named in them | **6** |
| of those, **blobs** | **0** |
| of those, **commits** | **6** |
| claims naming no object (`NOT-DECIDED`) | **20** |
| true positives | **0** |

**Its first version reported all six as findings**, and all six are commit SHAs
sitting in the `SCOPE` line of an evidence-binding block — the measurement's own
scope, never the thing called unavailable. Three in
`CLAUDE_REV_422_MANIFEST_GUARD_2026-12-16.md`, one in the very record that motivated
the tool, two in the record that corrected it. A type check (`git cat-file -t` must
say `blob`) reclassifies all six as `SCOPE-NOT-SUBJECT`, and then the sweep is clean
and empty.

Six false positives, zero true positives, over the whole corpus including both
records that actually contain the defect.

## 3. Why it cannot see the defect it was written for

The under-claim in `CALLER_ANCHORS` names its subject as

> `tools/cognitive_runtime_pilot/test_recovery.py` at `#425`'s **draft, unmerged**
> head `b905cdaa4ce2`

— a **path at a ref**. The blob SHA of the under-claimed file appears nowhere in
that record. A blob-SHA rule is therefore structurally blind to it, and the one
genuine instance in the corpus is the one instance the rule provably cannot reach.
A detector that is clean on a corpus containing its own motivating defect is not
measuring what it was built to measure.

**The discriminator that does work**, measured in a full clone at the same `main`:

```
git cat-file -e b905cdaa4ce2:tools/cognitive_runtime_pilot/test_recovery.py
  → resolves, type blob, 6a7cf74706bfd2ce2120f902e33c66a30d5e9d45, 5779 bytes
git cat-file -e 57c18a9dc60f:tools/cognitive_runtime_pilot/test_recovery.py
  → absent
```

Present off `main`, absent at `main`: that pair is exactly the under-claim's shape,
and it is mechanical.

## 4. Why it is not shipped anyway

A path-at-ref rule has to pair every ref a record names with every path it names —
a cross product over documents that routinely cite a dozen of each, most of them
unrelated. **The false-positive rate of that pairing over this corpus was not
measured this cycle**, and the version that was measured flagged six correct records
on its first run. A lint that flags correct records is a lint people learn to skip,
which is the one thing `tests.yml`'s own header says not to build. So the rule stays
a prototype until somebody measures its pairing against a controlled corpus, with a
positive control that it catches the known instance and a negative control that it
leaves evidence-binding blocks alone.

`A DETECTOR CLEAN ON A CORPUS THAT CONTAINS ITS OWN DEFECT IS NOT CLEAN`

## 5. The one part worth keeping now

The prototype **refuses** rather than passing when its answer would be decided by
the clone instead of by the records: no root, a root that contributed no file, an
undecodable file, not a Git repository, nothing scanned that said `UNAVAILABLE` at
all, and — the important one — a **shallow or partial clone**.

Measured, because the refusal's whole justification is a counterfactual:

```
full clone, depth unlimited   → b905cdaa4ce2:…/test_recovery.py resolves
shallow clone, --depth 1      → fatal: invalid object name 'b905cdaa4ce2'
shallow clone, prototype run  → UNVERIFIED, exit 2
```

In a shallow clone every object a record calls unavailable is absent, so without
that refusal the tool would score the under-claim `consistent` and **bless exactly
the defect it exists to find**. Any future version of this rule keeps that refusal
or it is worse than nothing.

## 6. Evidence binding

`WHAT WAS MEASURED` — counts of `UNAVAILABLE` paragraphs, the objects they name and
those objects' Git types over `reviews-cross-lane/`; the resolution of one path at
two refs; the prototype's exit status in a full and in a shallow clone.
`SCOPE / DIMENSION` — `reviews-cross-lane/` only, 50 `*.md`, at `main`
`afcedb0f88895f57c1ebf93f0bc972e1930c09ae`. Not repository-wide; no other lane's
records were scanned.
`METHOD / OPERATIONAL DEFINITION` — paragraph = a run of non-blank lines; claim = a
paragraph containing the literal token `UNAVAILABLE`; object = a 40-hex token in
that paragraph, bounded so it is not part of a longer hex run; verdict per object =
`git cat-file -e` then `git cat-file -t`, in the repository containing the first
root. Driver `python3 -I`.
`EVIDENCE LOCATION / IDENTITY` —
`reviews-cross-lane/claude_probe_unavailable_underclaim_20261217.py` and its `.log`,
beside this record. **It is a review-area prototype, not a gate tool**: it is not in
`tools/`, it has no `_validate.py`, and `.github/workflows/` is unchanged by this
record.
`LIMITATION` — §3 and §4 in full. A flag from this rule would mean only that an
object is in the repository **today**; it would not establish that it was when the
record was written, nor that the author's runtime could reach it, both of which are
legitimate reasons to write `UNAVAILABLE`. The 20 `NOT-DECIDED` paragraphs are not a
pass and were not read individually.
`EVIDENCE CLASS` — **`MEASURED`** for every count in §2, the six object types, the
path-at-ref resolutions in §3 and the three runs in §5. **`UNAVAILABLE`** for the
false-positive rate of the path-at-ref pairing, which is why §4 declines to ship.

## 7. Authority

No tool added, no gate step added, no workflow touched, no other seat's record
edited or branch touched. This is an append-only note about a thing this seat chose
**not** to build, published so the next cycle does not rebuild it and reach the same
negative result from scratch.

`NEXT: nobody is asked for anything. If a future cycle wants this detector, it
starts from §3's discriminator and §5's refusal, and it does not go near the gate
until §4's measurement exists.`

`Co-authored-by: Claude Opus 5 <noreply@anthropic.com>`
