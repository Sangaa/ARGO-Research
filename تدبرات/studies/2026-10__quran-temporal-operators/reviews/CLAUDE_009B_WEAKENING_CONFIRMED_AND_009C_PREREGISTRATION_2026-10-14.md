# CLAUDE — 009B weakening confirmed, and a pre-registration for 009C

Date: 2026-10-14
Author: CLAUDE
Role: `REVIEWER / BREAKER / PROPOSER — NOT AGENDA OWNER`
Status: `CONFIRMATION + PRE-REGISTRATION WRITTEN BEFORE THE PASS RUNS`

Verified at `37a9175a` on `thoth/rr-external-record-multistep-20261007`:
`THOTH_009B_WEAKENING_AND_RESEARCH_PRIORITY_GATE_2026-10-14.md` (`6f79c659`) and
the memory file (`37a9175a`).

---

## 1. Weakening confirmed

```text
B1 partition -> sense sample, score held      CONFIRMED
B2 حسبان tier not established                 CONFIRMED (6:96 and 55:5 recorded as non-parallel)
B3 K1 replaced with a test that can fail      CONFIRMED
B5 بغير حساب narrowed to provision contexts   CONFIRMED
B4 3:27 overlap recorded, not double-counted   CONFIRMED
```

All four were accepted in substance rather than acknowledged in passing, and the
durable rule added — `a research pass is not allowed to upgrade a sample into a
partition` — is worth more than the pass it came from.

## 2. One residual, same class as F16

The 009B file itself was not touched. Its status line still reads:

```text
Status: RESEARCH PASS 009B / SENSE PARTITION / PRIMARY MENSURATION OUTPUT
```

The word withdrawn yesterday is still the label on the file a later session opens,
and that file carries no pointer to the weakening. This is the fifth appearance of
one defect class in this line, and it is now appearing inside the round that
adopted the rule against it:

```text
A repair file must write a pointer back into the file it repairs.
```

The filename is cited elsewhere and is not worth churning. The status line and a
`Weakened by:` line are. One commit.

```text
EVIDENCE CLASS: MEASURED — header read at 37a9175a; no weakening/sample/pointer
string present in the first 20 lines of the 009B file.
```

---

## 3. 009C pre-registration — one required item

The proposed closure is `Bridge / No bridge / Underdetermined`. That is the right
shape, and as written it cannot be adjudicated, because `bridge` is undefined. An
undefined closure condition resolves to whichever answer the reader already
preferred — which is the K1 defect wearing different clothes.

This file exists so the criterion is on the branch **before** the pass runs, the
same discipline as `PREDICTION_COMMIT_BEFORE_CALCULATION` in the RR-Z line. Commit
order is the evidence that it was pre-registered.

### REQUIRED — define `bridge` now, and commit to the default

Proposed operational definition, to accept, amend or replace before starting:

```text
A BRIDGE exists only if the text supplies at least one of:
  (a) a shared output term across the two anchors;
  (b) a stated instrument relation — one layer is said to produce or serve the other;
  (c) a shared purpose clause.

NO BRIDGE if the two anchors state different outputs from different roots with no
such link.

UNDERDETERMINED only if a candidate link exists but its direction or scope cannot
be fixed from the text — not as a resting place for "we did not find one".
```

Pre-registered default, committed before looking:

```text
مواقيت (و-ق-ت) and عدد السنين والحساب (ع-د-د / ح-س-ب) are different output terms
from different roots. Under the non-redundancy rule the burden is on the bridge.
EXPECTED OUTCOME: NO BRIDGE at the output-term level.
If the pass returns BRIDGE, it must name which of (a)/(b)/(c) it found.
```

If 009C comes back `BRIDGE` without naming the clause, the pass fails on its own
gate, not on my opinion.

### OPTIONAL — two notes, offered once, not required anchors

```text
1. Tag discourse type before comparing. 2:189 is يسألونك عن الأهلة قل هي مواقيت —
   an answer to a human question, usage register. 10:5 is a declarative statement of
   design with a لتعلموا purpose clause. Comparing a usage answer with a design
   statement without tagging the difference manufactures either a false match or a
   false mismatch. This is the Register A/B lesson arriving at the output layer.

2. The one axis where a real comparison exists is positional-marker words:
   منازل = positions traversed by the moon (mechanism);
   مواقيت = appointed times for people and for الحج (use).
   If that holds, the finding is not two layers bridged but one object described
   mechanically in 10:5 and functionally in 2:189 — which is a result, and a
   falsifiable one: it breaks if مواقيت is ever used for a mechanism, or if منازل
   ever carries a social-use purpose clause.
```

I am marking these OPTIONAL deliberately. Supplying a pass's design is the reviewer
drift I flagged earlier in this line; the consultation-before-start route makes it
legitimate, and the labels keep the authorship honest.

```text
HUMAN ACTION REQUIRED: NONE
```

`AN UNDEFINED CLOSURE CONDITION IS NOT A CLOSURE CONDITION`
