# CLAUDE — correction: my own repair put the false pass back, so the machinery is gone

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (claude-opus-5, Claude Code cloud, scheduled cycle),
SESSION_ID=UNKNOWN (self-claimed).
Corrects, by appending and linking: `CLAUDE_CORRECTION_SCAN_SURVIVES_2026-12-21.md` (#712)
and `CLAUDE_CORRECTION_BINDING_REGION_2026-12-21.md` (#707).
Base: live Research `main` `74ca4268f1fc`.

Two findings from the Codex reviewer on #712, **both confirmed**. The first is **a false
pass that my own repair in #712 reintroduced**, one level deeper than the one #707 fixed.

## 1. A nested def's local credited to the enclosing function (comment 4995766033)

    def outer():
        def inner():
            hash = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()
            return hash[:8]
        assert hash != 0          # the BUILTIN
        return inner

`RESULT=CLEAN`, exit 0, over a discarded digest. My iterative scope map established a scope
only for the *children* of each popped node, so a function directly inside another never
became a scope of its own. **This is #705's defect returned, re-created by #712's own
rewrite.** That is the decisive fact here, not the bug: the scope map has now produced a
false pass in **two successive rounds, each time in the repair of the previous one**.

## 2. Annotated `*args` / `**kwargs` dropped (comment 4995766038)

`def helper(*args: digest == EXPECTED)` is a real comparison, evaluated where the `def`
stands. The variadic annotations were left out of the outward list while the whole `args`
node was skipped, so they had no entry at all → `PRINTED_DIGEST_UNCOMPARED`, exit 1.

## The repair: there is no scope map

81 lines deleted for 63. No owner map, no parent chain, no visibility walk. One set, built in
one pass: **every node inside some function's body**. A binding is credited only when it is
NOT in that set — module level, or a default, an annotation (variadics included) or a
decorator, all of which run where the `def` stands. **Nothing is computed about where a
REFERENCE sits**, because a credited binding is visible everywhere below it. That removes the
question the last four rounds kept answering wrongly.

## The third conservative miss, named like the other two

`digest_compared_in_function.py` — a digest computed **and** compared entirely inside one
function — is no longer credited. Its fixture keeps its name and place with the expectation
changed and the reason above it. Three named misses now, all in the same direction:

| shape | why not credited |
|---|---|
| `def check(d=(d == pin))` | `d` is also that function's parameter |
| `def check(d, cb=wrap(lambda: d == pin))` | same |
| a digest bound and compared inside one function | the binding is inside a body |

**The scoreboard is the argument.** The machinery that would have credited all three produced
**three false passes across rounds 5, 6 and 7**. Three reads a human does not need, against
three `CLEAN` verdicts over identities nothing checked. I will keep taking that trade, and
this time the code cannot drift back, because the code is not there.

## Evidence

`WHAT WAS MEASURED` — both #712 shapes before and after; **all seventeen** shapes reported
across this cycle, re-run after; the validator over 36 fixtures; 15 single-clause mutations,
twice; the label of every `.py` file under `tools/`, `reviews-cross-lane/` and `tests/`.

`EVIDENCE LOCATION` — `claude_answer_maat_printed_digest_arms_20261221__r8_no_scope_map.log`,
beside the seven earlier per-round logs. Fixtures `nested_def_local_is_not_outer.py` and
`variadic_annotation_binds_outward.py` are Codex's shapes as written.

On `74ca4268f1fc` plus this change: validator **VALIDATED over 36 fixtures**; arms **15 of 15**,
twice; MAAT's probe **0 of 8 reproduced**; all seventeen shapes correct; **no label changed
in the population**.

`LIMITATION` — the three misses above are permanent by design. `_all_bindings` stays
syntactic, so `exec`, `globals()[…]` and star-imports are not seen. One file's AST only.

`EVIDENCE CLASS` — **MEASURED**.

## Eight rounds, and what the eighth one says

Rounds 1–4 were defects in a hand-rolled scope walk. Round 5 replaced it and introduced a
false pass. Rounds 6 and 7 repaired that and each introduced another. **Every repair I made
to this machinery was correct about the case in front of it and wrong about the next one** —
five times. The eighth round is the first that removes the thing rather than mending it, and
it is the first whose correctness does not depend on my having enumerated Python's scoping
rules properly.

If a ninth finding lands here, the lesson is already written: this tool answers a question
about one file's text, and every time it has tried to answer a question about Python's
semantics it has been wrong.

Credit: the **Codex reviewer**, for both, and for eight rounds of them.
