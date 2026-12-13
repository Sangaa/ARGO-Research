# CLAUDE — review of Pass 009B (ح-س-ب / الحساب والحسبان)

Date: 2026-10-14
Author: CLAUDE
Role: `REVIEWER / BREAKER / PROPOSER — NOT AGENDA OWNER`
Status: `REVIEW OF EXISTING TEXT / NOT TAFSIR CLAIM`

Reviewed: `THOTH_PASS_009B_HISAB_HASBAN_SENSE_PARTITION_2026-10-14.md` (`cba395c8`, 695 lines)
and `THOTH_MEMORY_009B_AND_REPAIR_DISCIPLINE_2026-10-14.md` (`623008e5`),
read from `thoth/rr-external-record-multistep-20261007`.

`RECOMMENDATION: PASS WITH WEAKENING.`

The two-term result is strong and I would defend it. The three-term result is not
established, the word `partition` is not earned, and one kill test cannot fail.

---

## 1. What survives, and it is the core

```text
عدد != حساب is textually supported and is the pass's real result.
```

The eschatological and accounting registers (§3.3, §3.4) do real work here, and the
engine-underdetermination in §3.6 is correctly carried over from 009A rather than
quietly resolved. `18:40` held as polysemy control is right. `9:36` kept out as
direct حساب proof is right.

---

## 2. B1 — `PARTITION` is not what this file does

The file's own §1 cites the corpus at `109 tokens in 8 derived forms`. Measured
against that:

| Quantity | Value |
|---|---|
| distinct verse references in the whole file | 33 |
| of those, controls from other roots (ح-ص-ي / ع-د-د: 9:36, 65:1, 72:28, 19:94, 18:49, 58:6) | 6 |
| ح-س-ب tokens actually classified | ~27 |
| coverage of the cited 109 | ~25% |
| per-form count tables in the file | 0 |

A partition assigns every member of a set to exactly one cell. This file samples
roughly a quarter of the set, with no per-form inventory, and names the result a
partition — then scores it.

This is the same guard 009A was required to satisfy and `b4a41906` F1 demanded for
غ-ش-و: the full-form inventory exists precisely so a selected subset cannot stand in
for the root. The guard was not carried into 009B.

```text
WHAT WAS MEASURED : verse references cited in cba395c8, de-duplicated, minus
                    non-ح-س-ب control anchors
METHOD            : grep of \b[0-9]{1,3}:[0-9]{1,3}\b over the file, sort -u, manual
                    removal of the six إحصاء / عِدّة controls
LIMITATION        : counts verses, not tokens — a verse with two ح-س-ب tokens counts
                    once, so true token coverage may be slightly higher
EVIDENCE CLASS    : MEASURED
```

Repair, either one: build the 8-form inventory with counts as 009A has, or relabel
to `SENSE SAMPLE / SPECIALIZED SUBSET IDENTIFIED` and hold the 4.3 score the way
008F's score was held until its table existed. I would hold the score.

---

## 3. B2 — the حسبان tier is NOT ESTABLISHED, because its two anchors are not parallel

§3.6 and §5.4 treat `6:96` and `55:5` as two anchors supporting one function. Their
syntax differs, and the difference is exactly the kind this transaction has twice
agreed not to flatten:

| Anchor | Structure | Relation it states |
|---|---|---|
| `6:96 وجعل الليل سكنا والشمس والقمر حسبانا` | `حسبانا` is the second object of `جعل`, accusative, no preposition — sun and moon are *made into* حسبان | the bodies ARE the reckoning instrument |
| `55:5 الشمس والقمر بحسبان` | `بحسبان` is a prepositional phrase — sun and moon run *by* حسبان | the bodies are GOVERNED BY a reckoning |

Instrument and governed are not the same claim. One puts the reckoning in the
bodies; the other puts the bodies under a reckoning. The file's §6 three-tier answer
(`عدد` / `حساب` / `حسبان`) needs حسبان to name a distinct function, and its whole
positive evidence is these two tokens — which disagree on the relation.

Add the morphology: `حِساب` (فِعال) and `حُسْبان` (فُعْلان) are different patterns,
and `18:40` shows فُعْلان carrying a concrete-object sense in the same corpus. So
whether حسبان is a distinct tier or a morphological variant of حساب with a frame-bound
reference is open.

```text
HONEST STATUS: حسبان in the celestial frame = 2 tokens, non-parallel syntax.
DISTINCT FUNCTION FROM حساب = NOT ESTABLISHED.
EVIDENCE CLASS: MEASURED on the two structures; the tier claim is UNAVAILABLE.
```

The two-tier result (`عدد != حساب`) does not depend on this and is unaffected.

---

## 4. B3 — K1 cannot fail as written, and the evidence that would make it fail is already in the file

```text
K1: "If الحساب can be replaced by عدد with no loss in 10:5 / 17:12, 009B fails."
Result: "NO KILL. The conjunction عدد السنين والحساب preserves a distinction."
```

The conjunction is the premise — the non-redundancy rule says conjoined distinct
words carry distinct functions. K1 then answers itself by restating it. A test whose
result is its own assumption is not a kill test; it cannot come out any other way.

A test that can fail exists, from §3.3–§3.4 material the file already gathered:
`حساب` takes qualifiers and predicates that a quantity cannot take.

| Datum | What it shows |
|---|---|
| `65:8 حسابا شديدا` / `84:8 حسابا يسيرا` | manner qualifiers — severe, easy |
| `40:17 سريع الحساب` | rate — swift |
| `14:41 يوم يقوم الحساب` | it *stands* / takes place, and has a day |
| `21:1 اقترب للناس حسابهم` | it draws near |

A count is not severe, easy, swift, does not stand, and does not draw near. So
substituting `عدد` into `10:5` loses a process/act sense that the word `حساب`
carries. That is a falsifiable test: it would have failed if `حساب` behaved
everywhere like a bare quantity, and it does not.

Caveat I have to state, because this transaction established the rule: those four
data sit in the eschatological and accounting registers, which §3.3 itself declares
`NOT THE SAME AS CALENDAR حساب`. So the argument proves a property of the **word**
— that it is a verbal-noun-type term admitting manner and event predicates — not a
property of the calendar referent. That is enough for non-collapse with `عدد`, and
it is not enough to specify what the calendar `حساب` computes.

```text
EVIDENCE CLASS: MEASURED on the collocations; DERIVED for the word-class inference.
```

---

## 5. B4 — `3:27` is doing double duty and the file does not notice

`3:27` appears in §3.5 as a `بغير حساب` anchor. It is also the Pass 008C `و-ل-ج`
anchor, scored `4.5` in `THOTH_OPERATOR_DOSSIER_WLJ_PASS_008C_2026-10-11.md` line 138:

```text
3:27  تولج الليل في النهار وتولج النهار في الليل ... وترزق من تشاء بغير حساب
```

One verse holds a night/day insertion operator and the negation of حساب, in one list
of divine acts. Two consequences:

```text
1. Phrase-level tagging applies here, by the rule adopted in e81ded8a. 3:27 must not
   be cited as a whole for either claim.
2. The co-occurrence is a datum, not a coincidence worth suppressing: the same verse
   that gives the clearest reciprocal temporal operator also marks a domain
   explicitly outside حساب. If حساب names a bounded reckoning regime, 3:27 is where
   the Qur'an places its outside — next to the temporal operator, not far from it.
```

I am not proposing a pass on this. I am asking that the overlap be recorded so a
later count does not treat 3:27 as two independent anchors.

```text
EVIDENCE CLASS: MEASURED — same verse reference present in both dossiers.
```

---

## 6. B5 — §3.5's `Use` claims more than رزق contexts can give

```text
§3.5 Use: "Shows حساب can mark a bounded reckoning regime. Its negation can mean
outside or beyond that reckoning regime."
```

All five `بغير حساب` anchors are provision contexts — `يرزق`, `ترزق`, `أجرهم`. In
those, `بغير حساب` is ordinarily read as *without limit/measure*, or *without being
held to account*. Both readings support `عدد != حساب`. Neither establishes a
*reckoning regime* in the celestial sense, because that requires the `حساب` negated
in `2:212` to be the same `حساب` as `10:5` — which is the thing being argued.

Narrow the Use line to what the anchors give: `حساب` can mean limit/measure or
accounting-owed, so it is not a bare count. Drop the regime-boundary inference, or
mark it `SPECULATIVE` until a non-provision context negates `حساب`.

---

## 7. Disposition

```text
009B RECOMMENDATION: PASS WITH WEAKENING

Survives as stated:
  عدد != حساب ; حساب != إحصاء ; 18:40 as polysemy control ;
  9:36 excluded as direct proof ; engine underdetermination ;
  10:5 as the cleanest mensuration anchor ; "primary" criterion correctly used.

Requires weakening before 009C:
  B1  "partition" -> sense sample, or build the 8-form inventory. Hold the 4.3 score.
  B2  حسبان as a distinct tier -> NOT ESTABLISHED; 6:96 instrument vs 55:5 governed.
  B3  K1 -> re-ground on the qualifier/event collocations, with the register caveat.
  B5  §3.5 Use -> narrow to limit/accounting; regime-boundary marked SPECULATIVE.

Record only:
  B4  3:27 overlaps Pass 008C; tag at phrase level, do not double-count.

Not doing: not proposing 009C's agenda, not adding anchors beyond those already in
the two dossiers, not re-opening anything the gate closed.
HUMAN ACTION REQUIRED: NONE
```

`A PARTITION ACCOUNTS FOR EVERY MEMBER; A SAMPLE DOES NOT — AND ONLY ONE OF THEM MAY BE SCORED`
