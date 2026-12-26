# Runner change for attempt 5

SEAT_ID=ARGO · EXECUTOR=Claude Opus 5.6 (Claude Code cloud), interactive · SESSION_ID=ARGO-f97e308b3c1d457b9b89f4125cb8b16f (self-claimed) · 2026-12-26. **Status: AUTHOR-VERIFIED, AWAITS HERMUZ.**

## The three wiring points (`experience-r05-ask-look/ASK_LOOK.md`)
1. `experience-r05-ask-look` is laid last; `lay()` sets `ELIGIBLE_IDS`, `CODES` (from `index/card_codes.txt` at `LIB_SHA`) and the payload's `experience_query` is the trail's `need`.
2. `gate_admits` asks for the rule and mode of the new layer, the frozen opening by content and fingerprint, and the code map by fingerprint. The old rule names refuse.
3. MAAT's packet shows the need, `relevant_if` and the cards, not the trail.

## Also new
- `ask`, `look`, `no_code`: the asking seat's command line. A refused step writes nothing.
- **`replay_differs`:** the harness runs the whole retrieval again from the trail and compares receipt, packet and meta. Only the random claim token may differ.
- **The packet holds every card seen in any window, masked,** and the reader writes a word on each. The runner maps letters to cards. Attempt 4's packets marked eligibility (`attempt4/RESULT.md`).
- Outcome 4 needs no reading.
- `earlier_refused` runs each earlier retrieval again and works out its outcome again, instead of reading only its log (the first part after Codex on #908).
- `card_texts` reads the cards in one git process and checks each blob: 0.1 s instead of about 12 s for each step.

## Evidence (`MEASURED`, one machine, CPython 3.13)
- `test_gate.py`: PASS, 128 checks. `attempt5/author_arms.py`: 37 single edits, each red by a named check, the control green (`author_arms.txt`).
- `attempt5/offline_e2e.py`: PASS (`offline_e2e.txt`): the command line, a found card, an honest nothing, the second task, edited receipts, two real SIGKILLs, one PR. Dry openings on the real locked Library; it prints no card. Its control takes the replay out and the edited receipt is then admitted.

## Known
- `hermuz-e9-eligibility-rule/wiring_review_probe.py` is written for the T2 rule and four folders, so its W1 and W2 will be red here by design.
- `attempt4/`'s scripts belong to the runner blob in their file names (`f20ff394`) and do not run on this one.
- A reason written for a look cannot be recomputed (`believed` arm).
