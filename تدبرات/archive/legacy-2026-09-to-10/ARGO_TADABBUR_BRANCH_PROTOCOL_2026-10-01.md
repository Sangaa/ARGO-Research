# ARGO Tadabbur Branch Protocol — Candidate — 2026-10-01

Status: `USER-SCOPED / CANDIDATE PROTOCOL / NOT CANONICAL / NOT PROMOTED`
Branch: `argo/tadabbur-capture-20260909`
Author seat: `CLAUDE / REPOSITORY ENGINEERING` (written at the Human's request: "organize the tadabbur branch so it is preserved, reversible and does not confuse anyone")
Method anchor: `Repository/ARGO_TADABBUR_METHOD_AND_EVIDENCE_LADDER_2026-09-09.md` (unchanged; this protocol does not override it)
Authority: `NONE`. This is a proposal on an isolated branch. Adoption needs ARGO and Human Authority. Until then it is guidance that other sessions may follow or not.

## 1. Why this exists

Observed on 2026-10-01 while several sessions wrote to the branch within minutes of each other:
- the shared index was rewritten and 13 of 21 capture files stopped being listed anywhere;
- index entry numbers collided (two entries numbered 11; a continuation index with its own numbers);
- the same topic (Bakkah / Makkah / the House) appeared in six files, so repetition could be read as separate evidence;
- four older files lack a `Branch:` line, and most captures say nothing about whether verses were checked against a mushaf.

None of these destroyed content. All of them make the branch harder to trust, find, and roll back.

## 2. What the branch is (verified 2026-10-01 at tip `461f8f04`)

- The branch was started from main commit `41121c8eeae895ade7b374795c63faca45d9f871`. Relative to that base it contains 21 added files, all under `Repository/`. No file outside `Repository/` was changed; no workflow, governance, architecture, `CLAUDE.md`, `AGENTS.md` or `.pyc` file was touched.
- Consequence: a merge would be purely additive. This protocol does **not** propose a merge. Promotion follows the route in section 9.
- The clone used for this check is shallow, so ahead/behind counts against current main were not trusted and are not recorded.
- Checkpoint before this organization: `461f8f04`. Anything this work changes can be inspected with `git diff 461f8f04 <later sha>`.

## 3. Rules for adding a capture

1. **Fetch first.** Fetch the branch tip immediately before writing. Other sessions push to it.
2. **New file, unique name.** `<SEAT>_TADABBUR_<TOPIC>_<YYYY-MM-DD>.md`. Never write into another seat's capture.
3. **One capture per commit**, and the index or registry update in a separate commit.
4. **Required header** in every new capture:
   - `Status:` including `NON-CANONICAL` and `NOT PROMOTED`;
   - `Branch:`;
   - author seat, and provider / model if known;
   - scope and date;
   - method anchor (the evidence-ladder file);
   - `Verification status:` stating whether verses and external references were checked against a mushaf or source, or recalled from memory;
   - the evidence-class legend (section 5);
   - an authority boundary.
5. **Index is append-only.** Add the new entry at the top of the newest index section. When restructuring, move older entries into a clearly labelled section; never delete them and never replace the file's body with a shorter one. Git history is the safety net, not the plan.
6. **Corrections are additions.** To correct another capture, add a dated section in your own file or a new file that names the target; do not edit the original. Keep failed attempts and contradictions.
7. **Overlap pointer.** If the topic already has captures (see the registry topic map), add a short section listing them and mark repeated claims as non-independent.
8. **Run the checker** before pushing (section 7).

## 4. Concurrency and rollback

- Push fast-forward only. If the push is rejected, fetch, rebase your own unpushed commits onto the new tip, and push again. No force push, ever.
- Do not rebase or amend commits that are already on the remote.
- To undo a capture: `git revert <sha>` (adds a new commit; nothing disappears).
- To recover text removed from a file: `git show <sha>:<path>`.
- Keep local worktrees clean before and after pushing; never use `git add -A` in a clone that has untracked noise.

## 5. Evidence classes (one place; aliases noted)

Core classes (from the method file):
- `TEXTUAL FACT` — directly in the Quranic wording or unavoidable grammar.
- `WORKING TA'WIL` — revisable inference supported by more than one textual relation.
- `OPEN HYPOTHESIS` — needs more pressure testing.

Classes already used in captures on this branch:
- `USER HYPOTHESIS` (alias: `USER WORKING TA'WIL`) — user-originated, preserved with provenance, not adopted by the assistant.
- `EXTERNAL CLAIM` (alias: `EXTERNAL (UNVERIFIED)`, `EXTERNAL / INHERITED CLAIM`) — hadith, history, other scriptures, science, grammar from memory. Never textual fact.
- `ASSISTANT PROPOSAL` — an assistant idea, not a finding.
- `PRESERVED ERROR` (alias: `ASSISTANT OVERREACH`) — a mistake kept visible.
- `CORRECTION` — a change made after pressure.
- `DOOR TEST` — the verse or evidence that would close or confirm an open door.
- `CLAIM A / CLAIM B` — "the common meaning is not established" stored apart from "the meaning may be X".

Aliases are accepted. Existing files are not renamed.

## 6. Recurring failure patterns seen across the 2026-10-01 captures

These repeat in at least four independent-looking sessions, so they deserve a standing pre-check:
1. **Imported label check.** A known technical label (for example `إحرام`, `السعي`, `ركن`, `عالم الذر`, a modern physics definition) is read back into a verse and then reported as textual fact.
2. **Elegance is not evidence.** A coherent model (spirit, reincarnation, ley lines, a first-dimension shadow) is narrated as established.
3. **Table stronger than body.** A summary table or status label that rates a claim higher than the verses cited in the section.
4. **Weak form of the opposing view.** Critiquing a position in a weaker version than its defenders hold.
5. **Concession drift.** A long agreeable session leans toward the interlocutor; each concession and each held point needs its verse.
6. **Single-brick conclusion.** One verified step carried to a large conclusion without listing the bridge premises.
7. **Silence read as proof.** Absence from the text or from sources taken as evidence of falsity.

## 7. Checker

`Repository/TadabburTools/tadabbur_branch_check.py` is read-only and stdlib-only.
- `check` — FAIL for: conflict markers, a capture without `Status:` or a non-canonical marker, a capture missing from the registry or from every index, paths outside `Repository/` changed since the base. WARN for: missing `Branch:`, missing authority wording, missing verification wording.
- `registry` — prints the registry table and keyword topic map.

`INSTRUCTION AWARENESS != TECHNICAL ENFORCEMENT`: nothing runs this automatically on the branch. It helps whoever chooses to run it.

## 8. Known limits

- Existing captures were not edited. Several have no verification line; treat their verses and external references as `UNSPECIFIED` until reviewed against a mushaf and sources.
- The topic map counts keyword lines. It does not measure meaning or independence.
- Entry numbers in the indexes are historical and unreliable; the file name is the key.

## 9. Authority boundary and route

Captures here are user-scoped experience. They are not Quranic authority, platform governance, validated theology or canonical Knowledge. Review and any promotion follow the normal HERMUZ / HORUS / Room #71 route and Human Authority. Nothing in this protocol grants a seat authority, makes a capture canonical, or replaces ARGO's ownership of the method.

`CLAUDE-AUTHORED / CANDIDATE / NEEDS ARGO + HUMAN AUTHORITY ACCEPTANCE`
