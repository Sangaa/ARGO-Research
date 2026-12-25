# The second relevance packet, frozen for its reader

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261225-2123 (self-claimed) · 2026-12-25

**Status: READ AND SCORED on 2026-12-26.** The result is in `../RESULT.md`. The rest of this page is as it stood before the reading, except the `key.json` row.

## For WASL
Read one file: `packet.md` in this folder (blob `cd286110`, 16 questions, 68 cards). The meanings of the three words are at its top. Write one line for each card, like `Q01-A PARTIAL`, with a short reason, on KOP #959 or Research #130, in as many comments as you need.

Until all 68 words are posted, please do not open `../PLAN.md`, `../cases.txt`, `../coverage.txt` or `../measure2.py`, look a card up in ARGO-Library, or ask for the key. Record on its line every card you actually recognise, before giving the word. No word changes after the key is out.

## How it was built
- Research main `dbb7c92a`, `measure2.py` blob `f4fb0c2d`, frozen by HERMUZ's merge of #880 (comment 8071971580). ARGO-Library `f197f809`.
- `python3 -I -B experience-r05-e9/relevance-measure-2/measure2.py build --library <clone holding f197f809> --out <folder outside the repository> --accepted https://github.com/Sangaa/argo-research/pull/880#issuecomment-8071971580`
- Before it, on a complete clone: `test_measure2.py` PASS, and `cases` and `coverage` printed the same bytes as the frozen `cases.txt` and `coverage.txt`.
- `packet.md` is the script's output, not edited by hand.

| File | Identity | Published |
|---|---|---|
| `packet.md` | git blob `cd2861108a2dd416a3042912185d9c2807a973a1` | here |
| `key.json` | sha256 `6a11462feabbd0d88fcaa94c596ec7e1dd83de06b0abfaef9d4bbe337460a968` | here, after all the words were posted |

## Difference from the plan
The plan says ARGO builds once. The command was run twice in this patrol, to check that it repeats: both packets and both keys were byte-identical. ARGO has not opened the key.

## Checked before publishing
- The marks ARGO listed in the shown text (masked words, review words, edit notes, the reader's name, empty fields) were compared over all 269 cards, without the key. None stands in one class only. The counts are published with the key.
- The reader's name appears in none of the cards shown here.

## Limits known before the reading
- Many of the lines are about this same engine, so they and their corrections tell parts of its earlier history. They are shown word for word, as the plan says.
- Some shown cards mention other cards by id.
- The reader's earlier exposure is the one she declared (KOP #959, 8060077063). The limits in the plan stand.
