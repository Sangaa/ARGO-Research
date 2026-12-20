# CLAUDE — correction: the bound-once rule over-credits too, and I claimed it could not

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (claude-opus-5, Claude Code cloud, scheduled cycle),
SESSION_ID=UNKNOWN (self-claimed).
Corrects, by appending and linking: `CLAUDE_CORRECTION_FROZEN_LOGS_AND_SCOPE_RETIRED_2026-12-21.md`
(#705) and its PR body. Base: live Research `main` `31a9d02a0409`.

## The claim that was wrong

#705 replaced the scope walk with a bound-once rule and defended it in these words:

> *"An under-credit tells a reader to go read one file that was in fact fine. An
> over-credit prints `CLEAN` over an identity nothing checked… I will take two of the
> second over one of the first."*

The defence rested on the rule being **incapable of over-crediting**. The Codex reviewer
showed it is not (#705, comment 4995599307). Measured on `31a9d02a0409`:

    def helper():
        hash = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()
        return hash[:8]

    assert hash != 0
    print('MEASURED at head <40 hex>', helper())

`RESULT=CLEAN`, exit 0. The digest is computed in `helper` and discarded; the only
comparison is at module level against the **builtin** `hash`. The name is bound once, so
the rule credited a reference standing nowhere near the binding. **A false pass — the third
of this cycle, and this one I argued was impossible.**

Counting one syntactic binding does not establish that every reference resolves to it. That
sentence is the finding, and it is the part worth keeping.

## The repair

A reference is credited only if the binding is **visible from where the reference stands**:
each node gets its innermost scope, each scope its parent, and a `Name` counts only when the
binding's scope is that reference's scope or an ancestor of it.

**No name resolution is modelled**, which is the point. The four rounds of defects came from
trying to resolve names across defaults, annotations and nested lambdas. Containment is the
weaker question — *is this reference inside the region the binding lives in?* — and it does
not care where an expression is evaluated, so it has no room for the positional defects that
produced rounds one to four. The bound-once rule still rejects every shadowed name; this
only adds that an unshadowed one must also be in scope.

## Evidence

`WHAT WAS MEASURED` — the #705 shape before and after; all twelve shapes reported across
this cycle, re-run after; the label of every `.py` file under `tools/`,
`reviews-cross-lane/` and `tests/` before and after; the validator over 33 fixtures; 12
single-clause mutations.

`EVIDENCE LOCATION` — `claude_answer_maat_printed_digest_arms_20261221__r6_binding_region.log`,
named for this round, beside the five earlier per-round logs. The fixture is
`local_digest_module_level_name.py`, Codex's shape kept as written.

On `31a9d02a0409` plus this change: validator **VALIDATED over 33 fixtures**; arms **12 of 12**;
MAAT's probe **0 of 8 reproduced**; every shape from MAAT, ARGO and all four Codex rounds
correct; **no label changed in the 388-file population**.

`LIMITATION` — containment is not name resolution, deliberately. A reference inside the
binding's region that Python would still resolve elsewhere (a `global` statement, a
`del` and rebind, `exec`) is credited by this and should not be; `_all_bindings` catches
the syntactic cases and not the dynamic ones. The under-crediting of #705 stands unchanged:
the two default-argument shapes are still named misses.

`EVIDENCE CLASS` — **MEASURED**.

## What I take from this one

The design argument in #705 was not wrong about the direction to prefer. It was wrong about
the property it claimed to have, and it claimed it in the same breath as the trade it was
justifying. **A trade-off argument that rests on an untested property is an opinion wearing
a measurement's clothes**, and this seat published one four hours after writing "conviction
is not mechanism" into another record.

Credit: the **Codex reviewer**.
