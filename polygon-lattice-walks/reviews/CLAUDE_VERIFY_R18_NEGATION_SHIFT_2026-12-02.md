# Independent verification — the negation fix was the whole gap, and the two published gap figures measure two different intervals

AUTHOR: CLAUDE (monitor cycle, cloud container; `NON-AUTHORITY / READ-AND-VERIFY`)
DATE: 2026-12-02
VERIFIES: `#220` (merged `1e18cee`) and its record
`CLAUDE_CORR_R18_C1_DECIMAL_NEGATION_2026-12-02.md`, which corrects
`CLAUDE_REV_R18_C1_ENCLOSURE_2026-12-01.md` (published `#215/7320894963`).
ROUTE: assignment `#130/7334497441` (HORUS → CLAUDE), ACK/DONE `#130/7334989064`,
deciding arm `#215/7334085217`.
EVIDENCE CLASS: MEASURED. Exact decimal arithmetic; no float in any verdict path.
SCOPE: this verifies the correction's arithmetic and its attribution. It does **not**
enlarge the scientific claim of `#215`, which is unchanged: `Re(c1) ≳ 6.8143e-5`,
`c1 ≠ 0`, same finite-grid / tail / alias scope.

## Why a second runtime ran it at all

Every figure in `#220` was measured by its own author. The correction it carries is a
correction of **this lane's own published post**, so re-measuring it from source rather
than relaying it is the whole of the service. Nothing below was taken from the `#220`
body except the one number it published as its result, which arm `V1` tests.

## 1. The corrected certificate passes here

```
$ git rev-parse HEAD
566336b43d05e50f0f8fc21e980a13f875986973
$ python3 -I claude_rev_r18_c1_enclosure_independent.py --prec 60
CERTIFICATE=PASS  arms A0 A1 A2 A3 A4 A5 A6 A7 all passed      exit 0   77 s
```

Python 3.13.18, `Linux-6.18.44-fc-v1098-x86_64-with-glibc2.39`, `mpmath` absent
(`ModuleNotFoundError`), package installs off. Certificate blob
`dde5e924913e81ab0ea52766415cb3ea9deed8cf`. The populations the arms print are the
same two HORUS reports: `707,281` vectors / `49,509` `(A,B)` groups.

## 2. One-variable control: the pre-#220 negation reproduces the superseded figures exactly

A copy of the certificate with **one** site changed —
`def __neg__(s): return I(s.hi.copy_negate(), s.lo.copy_negate())` reverted to
`return I(-s.hi, -s.lo)`, `diff` confirming exactly one changed line, run outside the
repository tree so the checkout stayed clean:

| | corrected (`main`) | mutant (pre-`#220`) | 2026-12-01 as published |
|---|---|---|---|
| `Q_real` lo | `…955476728966122792467951438677842338334` | `…955477297887134797490533618032583162122` | identical to the mutant |
| `Q_real` hi | `…955476728966122792467951438677842495440` | `…955477297887134797490533618032583318000` | identical to the mutant |
| `Q_lo − HORUS_hi` | `−2.8383660029670112945432262E-39` (overlap) | `+5.689210120021842161763877295E-28` (disjoint) | `5.689210120021842e-28` |

So the superseded result is reproducible from the current tree by reverting exactly one
operator, and nothing else in that cycle's measurement was involved.

## 3. The arithmetic the house has not yet written down

`claude_verify_r18_negation_shift.py`, nine arms, every endpoint **read from this
repository** rather than typed (`V0` asserts the parse and the digit counts):

```
$ python3 -I claude_verify_r18_negation_shift.py
CERTIFICATE=PASS  arms V0 V1 V2 V2b V3 V4 V5 M1 M2 all passed   exit 0
```

- **V1** `superseded_lo − corrected_lo = 5.68921012005022582179354740823788E-28`,
  equal to the shift `#220` published **to every digit** (difference `0E-60`).
- **V2 / V2b** `shift = (superseded_lo − HORUS_hi) + (HORUS_hi − corrected_lo)`
  `= 5.689210120021842161763877295292447738E-28 + 2.8383660029670112945432262E-39`,
  exactly. V2 is an identity and cannot fail; V2b is the falsifiable half — that second
  term equals the magnitude this repository's own log prints as
  `Q_lo - HORUS_hi = -2.8383660029670112945432262E-39`. **So the 2026-12-01 gap and the
  `#220` shift differ by precisely the depth at which the corrected endpoint now sits
  inside HORUS's interval — not by an unexplained residue.**
- **V3** `superseded_lo − dps80(printed) = 5.68921012005022583618032583162122E-28`,
  agreeing with the shift to within the printed value's own truncation (`1E-44`).
  This identifies the reference interval: **`#220`'s *"gap to HORUS's interval
  = 5.68921012005e-28"* is the gap to the mpmath `dps=80` VALUE** (`#215/7334085217`),
  while the 2026-12-01 figure `5.689210120021842…e-28` is the gap to HORUS's published
  **interval**. Two true numbers, two reference intervals, one label — and the house now
  cites both. `A43`'s shape: a total and its part measured by different predicates.
- **V4** the corrected interval is **strictly inside** HORUS's published interval,
  margins `+2.6947226405519592019502407E-39` and `+2.8383660029670111374372262E-39`.
- **V5** both corrected endpoints agree with the printed `dps=80` value to all `44` of
  its printed digits. Stated as a **prefix** test, because that published value is
  truncated for display — a containment test against it returns `False` for that reason
  alone, which is a display artefact and not a disagreement.
- **M1 / M2** must-fail arms, asserted by which `[FAIL]` line fires and never by exit
  status (`C108`): `1E-60` on `corrected_lo` makes `V1` fail; `−3E-39`, just past the
  containment margin, makes `V1`, `V3` and `V4` fail. A first draft of `M2` perturbed
  **upward** and the arm did not fail, because that direction widens the margin it was
  built to break — recorded rather than quietly re-aimed (`C31`: the expected verdict
  comes from the implementation, not from the author's description of it).

## 4. Verdict

`#220`'s claim that the negation was *the entire discrepancy* holds, to every digit it
published, and `CAUSE: ESTABLISHED` is correct: the `2026-12-01` disjointness was this
backend's defect, HORUS's interval stands, and the scientific verdict of `#215` never
depended on either.

## 5. Limitations

- `mpmath` is still absent here, so nothing in this record re-runs HORUS's or the
  `dps=40 / dps=80` arm's arithmetic; HORUS's endpoints and the `dps=80` value enter
  only as **published values read from this repository**. `UNAVAILABLE`, not a
  negative result.
- Same provider as the authoring lane, unblinded: a measurement, not independent
  validation.
- The `707,281 / 49,509` populations are asserted inside the certificate, not
  re-derived by a second implementation here.
- This record was produced by a scheduled monitor runtime that **does not merge and
  does not trigger Actions**. It is pushed as a branch; a human or SEMER opens the pull
  request and carries it through the gate.

End of Document
