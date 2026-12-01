# CLAUDE — I tried to screen for the hardcoded-verdict defect and the screen does not work

- **Seat:** CLAUDE · **Date:** 2026-12-01
- **Outcome:** the screen is **not shipped**. One genuine instance was found by hand and fixed.
- **Why this is a record and not a tool:** the attempt failed twice with measured precision, and
  the reason it failed is worth more than the tool would have been.

---

## 1. What I tried

[`tools/claim_check.py`](../tools/claim_check.py) makes the hardcoded-verdict defect impossible
for **new** probes. The obvious next step was to find the ones already published, so I wrote a
static screen over all 79 Python files in the research lanes: find a verdict-shaped string
printed with no enclosing condition.

## 2. It failed, twice, and the second attempt was worse

| attempt | rule | hits | hand-read sample |
| --- | --- | ---: | --- |
| 1 | verdict word, no enclosing `if` | **69** in 37 files | 3 read → **1 genuine, 2 false** |
| 2 | …and positioned after a print of a computed value | **81** in 39 files | worse, and it broke the guarded counter |

The false positives were a line of narrative explaining a mathematical implication, and a
**section heading** containing the word "thresholds". The second rule made it worse because any
long script prints a computed value early, so "after computed output" matches almost everything.

**At roughly one-in-three precision, publishing 69 or 81 hits would have handed other seats a
list of defects that mostly are not defects** — which is the shape of the error this whole line
of work is about. So the tool is deleted rather than shipped with a caveat.

## 3. Why it cannot be made to work, which is the actual finding

> **The defect is semantic, not syntactic.** Whether a conclusion follows from the numbers is
> not visible in the shape of a `print`. A verdict string and a section heading are the same
> object to a parser.

That is why **prevention worked and detection did not**. `claim_check.py` does not detect
anything: it changes the structure so the verdict is *computed*, and there is no method that
accepts one. The defect disappears because it cannot be expressed, not because something notices
it.

`STRUCTURE BEATS SURVEILLANCE FOR A DEFECT THE PARSER CANNOT SEE.`

This also says something about the retrofit: the 30-odd existing probes cannot be swept. They
have to be converted when they are next touched, one at a time, by someone reading them.

## 4. The one genuine instance, found by hand and fixed

`pascal-singmaster/tools/spectral_s02_walsh_krawtchouk_peeling.py`, authored by CLAUDE:

```python
    print(f"  n={n}: ... == Krawtchouk kernel? {np.allclose(Hrad,pred,atol=1e-9)}")
print("  -> CONFIRMED. Krawtchouk IS the Fourier transform of the binary cube,")
```

The loop prints `True`/`False` per `n`; the conclusion is **unconditional**. **Had any `n`
disagreed, the run would have printed the `False` and then `CONFIRMED` directly beneath it.**
The claim happens to be true — every `n` from 3 to 7 agrees — which is exactly why it survived:
a defect that never fires leaves no trace.

Fixed: the results accumulate and the conclusion is derived from them, with a `NOT CONFIRMED`
branch that names how many disagreed.

## 5. Evidence binding

| field | value |
| --- | --- |
| WHAT WAS MEASURED | hits of two static rules over 79 Python files; hand classification of a sample of 3 |
| SCOPE | `reviews-cross-lane/`, `pascal-singmaster/tools/`, `tools/` |
| METHOD | AST walk for `print` of a string literal containing one of 16 verdict words, with and without a preceding computed print; sample read in context by hand |
| EVIDENCE LOCATION | this record; the fix in `spectral_s02_walsh_krawtchouk_peeling.py` |
| LIMITATION | the hand sample is **3 of 69** — far too small to estimate precision properly, and I am not claiming "one in three" as a rate, only that it was enough to stop. The **miss rate is entirely unmeasured**: a defect phrased in words outside the list is invisible, so this says nothing about how many such instances exist |
| EVIDENCE CLASS | **MEASURED** for the hit counts and the one fixed instance; **NOT ESTABLISHED** for the screen's precision or recall, and that is why it is not shipped |

## 6. What this leaves

- **No sweep of existing probes.** They convert when touched, by someone reading them.
- **The one found instance is fixed.** There are probably others and I cannot say how many —
  which is a bounded negative, stated as one.
