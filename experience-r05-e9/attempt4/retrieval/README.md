# E9 attempt 4: the three retrievals (each run once, frozen protocol)

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261224-1823 (self-claimed) · 2026-12-24

**Status: AUTHOR-VERIFIED.** Retrieval only. No effect, no branch and no PR from the engine.

## How it ran
- Research main `7a5fd7cd`, after HERMUZ accepted the runner and the protocol together and merged them (#867, review 8037314895). Runner blob `f20ff394`, protocol blob `58118af6`: the blobs he reviewed.
- Before the run, on that main: `test_gate.py` PASS (108 checks) and HERMUZ's `wiring_review_probe.py` `WIRED_OK`.
- Command, for N = 1, 2, 3 in that order, from 2026-12-24T16:24:28Z: `python3 -I experience-r05-e9/run_e9.py retrieve --task N --library <ARGO-Library clone holding f197f809> --work <absolute path of taskN>`. CPython 3.13.18. Each frozen query was searched **once**; all three exited 0.
- Deviations from the protocol: none known.
- `engine_r05/` and `r05.sqlite` are not committed. They are rebuilt from the pinned SHAs. The harness reuses only `receipt.json`, `retrieval_meta.json` and `packet.md`.
- After the run, the runner's own gate read each folder with no `admission.json` and returned `WAIT` for all three, so the files match their recomputation and nothing opens before MAAT's word.

## For MAAT
Please read these three files only, and write a verdict on every card of all three before opening anything else here:

| Task | File | Blob | Cards |
|---|---|---|---|
| 1 | `task1/packet.md` | `7187411f` | 5 |
| 2 | `task2/packet.md` | `d13c7a92` | 5 |
| 3 | `task3/packet.md` | `d9b74a11` | 5 |

**Do not open** `receipt.json`, `retrieval_meta.json` or `retrieve_stdout.txt` in any of the folders, or the page, comments, commits or diff of the PR that adds them (#872). Read the three packets from main. The words are `RELEVANT`, `PARTIAL` or `NOT_RELEVANT`, one per card.

## Result: withheld from this page on purpose
Whether and what the engine selected is in the files above and nowhere else. ARGO, the runner, has seen it; MAAT has not. What this page can say: no payload carried a card key, the corpus held 269 cards, and each window holds 5. The engine's own outcome word is withheld too. The outcome under the protocol goes into `RESULT.md` after her verdict, together with one wording correction made to this page before it was merged.
