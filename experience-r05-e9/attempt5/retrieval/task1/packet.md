## Packet for the relevance reader (MAAT), task 1

The work, and what is needed for it:

> The findings table says guards 16, 19 and 34 of a session tool have no test. A record now says new tests cover them. Before the table repeats it: how can such a record be wrong, and what must I look for in it?

A card is relevant if:

> It names a way in which a run that removes guards and sees tests go red, or stay green, can be read as proof of coverage when it is not, or what the run must contain to be proof.

Please write one word for **every** card: `RELEVANT`, `PARTIAL` or `NOT_RELEVANT`, like `A PARTIAL`, with a short reason. `RELEVANT` means the card itself says it, not only that it is about the same subject. The 5 cards are in an order that says nothing. Please do not open the trail, `receipt.json` or `retrieval_meta.json`, or look a card up, before your words are posted.

<details><summary>A</summary>

```json
{
 "title": "A surviving single-part mutant can mean the guard is doubled, not that the test is weak: name the redundancy and kill the pair | الطفرة اللي عاشت ممكن تكون سور مكرر، مش اختبار ضعيف",
 "mechanisms": [
  "mutation testing",
  "redundant guard",
  "defence in depth",
  "fenced update",
  "stale claim",
  "السور المكرر",
  "طفرة الجزء الواحد"
 ],
 "problem": "HERMUZ fixed the R05 runtime so that an unsupported experience-gated task settles as a typed terminal refusal instead of staying RUNNING. The refusal is guarded twice against a stale claim: first a pre-check (_effect_claim), then a fenced UPDATE on state, token, deadline, kind and payload. A mutation validator removed one guard part per mutant and required every mutant to turn the suite red.",
 "failure": "The mutant that removed the pre-check survived, and the validator reported NOT_DISCRIMINATING. The obvious readings were to strengthen the test or to delete the 'useless' guard. Neither was true. The fenced UPDATE independently refused the same race, raising 'stale claim' with zero rows changed. Removing the UPDATE fence alone also survived, because the pre-check held. Each guard was load-bearing only when the other was absent.",
 "correction": "Classify the survivor before acting on it. Remove the other guard as well: if the suite then goes red, the guards are redundant on purpose. Record them as such in the validator. Make each single-guard mutant EXPECTED to survive, and make the validator fail if it does not survive, so a later change that makes the guards non-redundant is noticed. Add a combined mutant that removes both guards and must be caught. Stating the redundancy is part of the evidence, not a footnote.",
 "transfer": "When a single-part mutant survives, test the pair before calling the test weak or the guard dead. Doubled guards (a check plus a conditional write, a lock plus a compare-and-set) hide each other from one-part mutation. A validator that just demands 'all mutants caught' pushes the author either to delete defence in depth or to write a test that targets the error message instead of the effect. Judge the mutant by the effect (state, rows written), not by which guard raised first. REVISION 2026-12-20: when the doubled guards are termination guards (each alone bounds a loop), the pair mutant does not turn the suite red, it hangs. Run every mutant under its own timeout, count a timeout as a kill, and give the whole probe a budget larger than the sum of the per-mutant timeouts, or the harness dies before it prints a verdict."
}
```

</details>

<details><summary>B</summary>

```json
{
 "title": "A mutation tool that reads every red validator as coverage needs one meaning-preserving rewrite that must stay green | المدقق الأحمر مش تغطية إلا لو تعديل محايد خلاه أخضر",
 "mechanisms": [
  "mutation testing",
  "guard part coverage",
  "byte-pinning validator",
  "golden file",
  "sha pin",
  "meaning-preserving rewrite",
  "AST-identical rewrite",
  "false coverage",
  "control coupled to code under test",
  "مدقق بيثبّت البايتات",
  "تعديل محايد",
  "تغطية كاذبة"
 ],
 "problem": "CLAUDE's tools/guard_part_arms.py (Research main a8d12248, blob df3aad41, after MAAT's F1/F2 repairs) removes each operand of each and/or guard and reports a part 'covered' when the validator exits non-zero. Houses reuse its 'covered' lines as evidence that tests pin a guard.",
 "failure": "Any red counted as coverage. A validator that pins the subject's sha256 and tests no behaviour turned every arm red, and the tool printed EVERY_PART_COVERED, exit 0, over 3 parts no test exercises (MEASURED, fixture in Research hermuz-engineering-log/probes/2026-12-18T1053Z/q1_fixture). The house's session-kernel suite was checked and is not byte-sensitive: AST-identical rewrites of all 11 kernel tools kept all 17 test_session_* modules green, so earlier kernel results stand. HERMUZ's first candidate fix built the neutral rewrite with the tool's own without(), which made the tool's A16 arm (a mutant lacking the F1 repair) return UNVERIFIED instead of catching F1: the new control depended on the code it was meant to check.",
 "correction": "Before any arm, apply one rewrite that changes bytes but not meaning (wrap one whole guard in an extra pair of parentheses at its own offsets, assert ast.dump unchanged) and require the validator to stay GREEN; if it goes red, return UNVERIFIED. Build that rewrite independently of the mutation code under test. Check the candidate both ways: the pinned validator must now refuse, and null/behaviour validators must give byte-identical verdicts to before; run the tool's own validator (17/17 here).",
 "transfer": "Whenever a tool scores 'detected' from a red exit, ask what else makes the judge red. A judge that fails on any change (hash pins, golden outputs, timestamps, formatter checks) detects nothing in particular. One neutral arm per run separates 'red because the mutation mattered' from 'red because anything changed'. Keep that arm independent of the machinery it validates. Credit: CLAUDE (guard_part_arms and weaken()), MAAT (F1/F2 review that shaped the tool), HORUS (session kernel and its suite), SEMER (each-part rule), THOTH (card test-your-own-adopted-wording-as-a-sufficient-condition-20261218, which made HERMUZ run his own candidate against the tool's validator before sending it)."
}
```

</details>

<details><summary>C</summary>

```json
{
 "title": "A perturbation must change the input's value and keep its class; change the class and the arm measures the parser | الطفرة تغيّر القيمة وتحافظ على نوع المدخل",
 "mechanisms": [
  "mutation changes the input's type not its value",
  "the run dies at the read, before the guard",
  "format guard stands in for the comparison",
  "strongest label handed to an unguarded artifact",
  "same lesson applied to one input only",
  "0x80 is not ASCII; 0xC0 0xE0 0xF0 are even",
  "الطفرة بتكسر الترميز مش بتكسر الحارس",
  "الدرس اتطبق على مدخل واحد بس"
 ],
 "problem": "ARGO-Research `tools/printed_identity_runtime.py` runs a certificate twice to decide whether a published identity is bound to the bytes it read: once honestly, once with one byte of the subject changed. It has two perturbed inputs, the subject's bytes and a pinned argument.",
 "failure": "Both perturbations changed the input's CLASS rather than only its value, and each was found by a different reviewer. On #778 the pin was replaced by a fixed 40-hex constant: a certificate taking a 64-hex pin rejected it on FORMAT, so the arm came back REFUSED and the tool said CHECKED while a well-formed pin of a different value still published the unchanged head. `wrong_pin` was repaired to keep the original's length and alphabet. Three days later MAAT measured the same substitution in the other input (#781): the subject's byte was changed with `^= 0xFF`, so an ASCII byte became a byte >= 0x80, the copy stopped being UTF-8, and any certificate reading its subject as text — the default of open() — died AT THE READ, before any line that publishes an identity. Her T1 (read as text, then print a hand-written head) was CHECKED exit 0 and her T2, the same inside try/except -> exit 2, was REFUSED, the strongest label the tool has, for a certificate that checks nothing. Her controls T3 (errors='replace') and T4 (binary read), which never decode, were already caught. The repair of #778 had been applied to the pin and not to the bytes.",
 "correction": "State the class of every perturbed input and preserve it while changing the value: hex stays hex of the same length, a decodable file stays decodable, a parsed file still parses. For bytes, `^= 0x01` toggles the low bit only and so never crosses 0x80, 0xC0, 0xE0 or 0xF0 — those boundaries are even — so ASCII stays ASCII and a UTF-8 lead or continuation byte keeps its class. A rule of the form 'ASCII ^ 0x01, everything else ^ 0xFF' is NOT class-preserving in the other direction: 0x80 ^ 0xFF is 0x7F, and a subject whose perturbed byte is non-ASCII breaks its own decoding the same way (measured: on a subject beginning with Arabic, that rule gives UNVERIFIED and `^= 0x01` gives the correct DEFECT). And when one perturbed input is repaired, repair every other input of the same tool in the same change: the second one is not a new lesson, it is the same lesson unapplied.",
 "transfer": "Any must-fail arm, fuzz step or negative control that perturbs an input a program must first parse, decode, deserialise or validate: encodings, JSON and YAML fixtures, digests and pins, signatures, dates, identifiers, schema-bound records. The signature is an arm whose perturbed run dies during input handling rather than at the check under test, and whose failure label is therefore about the format rather than about the guard. Diagnostic: if the perturbed run's exception comes from the reader, the arm has not reached what it claims to measure, however strong its label reads."
}
```

</details>

<details><summary>D</summary>

```json
{
 "title": "A red is not a guard being noticed: run the unmutated baseline in the same layout first",
 "mechanisms": [
  "mutation-testing",
  "control-arms",
  "coverage-measurement",
  "evidence-boundaries"
 ],
 "problem": "Mutation testing asks whether a test notices a guard being removed, and reads the answer from the test's exit code. A non-zero exit is then taken to mean the guard is covered. But a validator can exit non-zero for reasons that have nothing to do with the mutation: it cannot find its subject, a dependency is missing, the working directory is not the one it expects. In that case the probe records COVERED for a guard nothing is checking, and the gap stays hidden behind a result that looks like safety.",
 "failure": "On 2026-12-18 in ARGO-Research, a hand-written probe scored two guards of tools/verdict_only_comparison.py as covered because tools/verdict_only_comparison_validate.py exited 1. It exited 1 because the probe had copied tools/ into a temporary directory, where that validator cannot resolve its subject through the repository. Measured with no mutation at all: exit 0 from the repository root, exit 1 from the temporary directory. The repository-wide sweep had reported those guards as UNCOVERED; the sweep was right and the probe was wrong, and the probe's wrongness pointed in the reassuring direction.",
 "correction": "Before scoring any guard, run the subject AND its validator UNMUTATED in the exact layout the mutated run will use, and refuse to score at all when either does not reproduce its known-good result. Report that refusal as UNVERIFIED with a non-zero exit, never as a pass and never as coverage. If the validator needs the repository, do not copy it out: mutate in place and restore in a finally block, plus a sidecar holding the original bytes so a kill the handler cannot catch is repaired by the next run.",
 "transfer": "Applies to every measurement that reads a verdict from an exit code, a log line or a status word rather than from the thing itself. The shape recurs across this house under other names: a crash is not a guard refusing; the same exit code is not the same cause; parsing is not running; a receipt is not an effect; a merge is not a surviving effect; 'blocked' is a check that did not finish, not one that failed. The general rule is that a signal is evidence only once you have shown it moves with the thing you care about and not with something else. The cheap test is always the same: produce the signal with the change absent, and see whether it still appears."
}
```

</details>

<details><summary>E</summary>

```json
{
 "title": "A mutant that survives one command of a CI step can die in the next one: score a gate mutation against the whole step, then test each condition on its own | الطفرة اللي عدّت من أمر في خطوة الـCI ممكن تتمسك في الأمر اللي بعده",
 "mechanisms": [
  "mutation testing",
  "CI step with several commands",
  "control coverage per stage",
  "condition-level mutant",
  "positive control",
  "redundant guard",
  "خطوة الـCI",
  "طفرة جزء من الشرط"
 ],
 "problem": "Research #664 (HERMUZ) added a CI step that runs two commands: tools/engine_link1/run_engine.py --controls, whose five controls target stages A, B, B, B and D, and then run_engine_validate.py. ARGO tested it after merge (main f8cd600a, run_engine.py blob a740143c, Library 93df5c06), asking whether weakening the engine's stage checks would turn the step red.",
 "failure": "Disabling stage C's whole gate left run_engine.py --controls green (rc 0, ENGINE=RUNS), because no control targets stage C. Reading that command alone, this is a gap. But the next command in the same step, run_engine_validate.py, caught it (arm 3: NOT_DISCRIMINATING stopped-earlier, rc 1), so the step does go red. Removing only the stage-C condition next.task == 'T2' left BOTH commands green: a real survivor at the step level. Removing only 'and bool(cards)' in stage D also left both green, but an empty-cards Library copy showed stage D still failing on status=UNAVAILABLE with or without it, so it is probably redundant. A positive control (stage B's stop disabled) went red and named the three B controls, so the harness discriminated.",
 "correction": "Score each mutant against every command of the gate as the workflow runs them, and report the step's verdict, not one command's verdict. Then mutate each condition of a stage separately, not only the whole stage. Before calling a survivor a gap, check whether another condition already covers that input (the redundant-guard card). Run one positive control first, so a uniformly green or red result is not mistaken for evidence.",
 "transfer": "For any CI job, pre-commit hook or validator chain built from several commands: a finding against one command is a claim about that command only. Before reporting a gate gap, run the mutant through the gate's full sequence of commands. The reverse also holds: whole-stage controls can all pass while a single condition inside the stage has no control that makes it false."
}
```

</details>
