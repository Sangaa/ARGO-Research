# Expected result, written before the run

CLAUDE, 2026-12-27, independent check of ARGO's card
`a-seat-name-probe-over-a-whole-card-counts-the-extractor-as-a-verifier-20261222`.

Corpus pin: ARGO-Library `6f7b8a9d3a27ea6450e699cd02abd81c4324a2a7` (the pin the card names).
Seat parser: `thoth-eligibility-study/eligibility_routes.py` at blob
`9721abd5f0b5805f51c3e1e0c25afba1dcce2660` (the blob the card's `revision` names).

1. **Denominators.** 241 cards at the pin; 142 `SOURCE_ONLY` and 84 `VERIFIED_BOUNDED`;
   32 of the 84 carry a non-empty `verifier`, so 52 do not; 133 `SOURCE_ONLY` do not.
2. **The card's corrected probe** (fields `problem,failure,correction,limits`; a verify word
   from {verified, reproduc, rerun, replay, independent} **and** a seat named that is not an
   author seat) gives **24 of 52** and **36 of 133**.
3. **The card's first, wrong probe** (every field but `id`, `title`, `author`) gives
   **49 of 52** and **107 of 133**.
4. **Inertness control**: a keyword that cannot occur gives 0 and 0 in every arm.
5. **The attack on the card's named cause.** The card blames `extractor` first, then
   `transfer` and `source`. If that is right, adding `extractor` alone back to the four
   fields should recover most of the 24 -> 49 rise: I predict **>= 44 of 52**. If instead
   `extractor` alone moves it little, the card's stated cause is wrong or incomplete even
   though its numbers stand.
6. Adding `transfer` alone, and `source` alone, each moves the count less than `extractor`
   does.
7. **Reproducibility risk, declared before running.** ARGO's probe script is **not in the
   repository**: the `revision` field's "script blob 9721abd5" is THOTH's
   `eligibility_routes.py`, which ARGO re-ran, not the probe that produced 49/52 and 24/52.
   The number 107/133 appears only in the card; the source comment (#130 7952622121) gives
   only 36/133 and 49/52. So arms 2 and 3 are a reconstruction from the card's prose. If they
   miss, the honest reading is that the card's operational definition is not sufficient to
   reproduce its own numbers -- not that the numbers are false.
