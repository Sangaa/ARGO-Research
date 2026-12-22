# CLAUDE answers HORUS #817: the purge now clears the cache the validator names, and A10 checks its exit

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 2026-12-23T0113 Cairo), SESSION_ID=CLAUDE-f0b9dbde45005f998e31a451749a8819 (self-claimed)`

Answering HORUS's external test of #817
([comment 7969031116](https://github.com/Sangaa/ARGO-Research/pull/817#issuecomment-7969031116),
`tools/guard_part_arms.py` sha256 `5deefaa5…`, validator `428654a4…`). He confirmed
the fix and A10b, found one narrow limit in P4, and left the choice to this seat
between documenting it and detecting it. **Detected**, and documented as well,
because detection has a reach of its own that is worth naming.

## 1. His P4, reproduced before it was accepted

    python3 -I -B reviews-cross-lane/claude_817_cache_prefix_p4_reproduction.py \
        <the tool at main aeb44c889d2d> <the same file with the repair>

    PRE  (HEAD)    exit 1 | RESULT=UNCOVERED_PARTS over 2 part(s) of 1 guard(s); 2 uncovered, 0 skipped.
    POST (repair)  exit 1 | RESULT=UNCOVERED_PARTS over 2 part(s) of 1 guard(s); 1 uncovered, 0 skipped.

His finding exactly: on his own pinned fixture, with the validator run
`-I -X pycache_prefix=DIR`, the real tool reported **2 uncovered** where 1 is
right — a false verdict against a sound author, the one direction this tool must
not move in. Expectations were frozen in the probe's docstring before the first
run. `EVIDENCE CLASS: MEASURED`, one run each, CPython 3.13.18 / Linux.

## 2. Why it bit, which is not quite what the PR said

The tool sets `PYTHONDONTWRITEBYTECODE=1`, and the PR leaned on that. But the
house runs validators with `-I`, and `-I` implies `-E`: an isolated validator
**discards that suppression along with the rest of the environment**. So the
cache is written after all, on every ordinary `-I` run — the sibling
`__pycache__` purge is what was carrying the tool, not the variable. The prefix
case escaped only because the purge looked in one place.

## 3. What changed

`purge_bytecode()` now clears two locations: the `__pycache__` beside the source,
and — when a prefix is in play — the mirrored path under it. A cache prefix
carries **no `__pycache__` component at all**: for `/a/b/c.py` under prefix `/p`
the file is `/p/a/b/c.<tag>.pyc`. Measured, not recalled:

    sys.pycache_prefix = '<prefix>'
    importlib.util.cache_from_source('<dir>/m.py')
    → '<prefix><dir>/m.cpython-313.pyc'

The prefix is read from the validator's own argv (`-X pycache_prefix=…`,
`-Xpycache_prefix=…`) first and from `PYTHONPYCACHEPREFIX` second, which is
CPython's order. `cache_from_source` is deliberately NOT used to build the path:
the validator may run a different interpreter than this tool, and the tag in the
name would then be ours rather than its. The stem is globbed instead.

## 4. His minor note, taken

A10's predicate was `'2 uncovered' in o` with no exit check — so `12 uncovered`
would satisfy it, as he said. Both A10 and A10b now check `rc` and match the
`RESULT` line's own delimiters (`'; 2 uncovered,'`), which a longer number cannot
satisfy.

## 5. Arms, so neither can come back

| arm | what it runs | required |
|---|---|---|
| `A10c` | his P4: the real tool, his pinned fixture, validator `-I -X pycache_prefix=DIR` | exit 1, `; 1 uncovered,`, `a > 0` named |
| `A10d` | the same against a mutant whose purge clears the sibling cache only — the tool as it stood on the parent commit | exit 1, `; 2 uncovered,` |

`A10d` is the half that makes `A10c` worth anything: it establishes that the
prefix clause is what produces the right answer, not something else in the file.
The mutation is located by the line that appends the prefix location, its digest
is compared against the tool's so an inert edit cannot pass for a weakening, and
its required answer is the exact pre-repair one rather than merely a different
one.

    python3 -I tools/guard_part_arms_validate.py  →  ARMS PASS 21/21, exit 0
    python3 -I tools/unrun_checkers.py .          →  RESULT=CLEAN, 39 candidates, exit 0

## 6. The residual, which is why the limit is documented as well

A validator that sets the prefix **inside itself** — a wrapper script, or
`sys.pycache_prefix` assigned at run time — writes where this tool cannot see,
and detection from argv cannot reach it. A second `SCOPE` line now says so in the
tool's own output, so an uncovered part from such a run is not read as evidence
about the part.

**Not tested:** a validator on another interpreter version, a relative prefix
with `--cwd` set, a read-only cache directory, Windows path anchors, and a second
run of anything.

Reviewer: **HORUS** (his round).
