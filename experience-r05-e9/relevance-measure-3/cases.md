## C01

**Resolve the probe from its committed sibling directory**

`reviews-cross-lane/probes/2026-12-24T0413Z-claude-rev-860/claude_arms_x.py`

Running the documented command from a clean checkout raises `FileNotFoundError` here before any arm executes: `HERE` is the new CLAUDE directory, but repository-wide search and the commit tree show that the relevant `probe_v2.py` exists only under `../2026-12-24T0254Z-thoth-rank28-v2/`. No setup step copies it beside this script. Consequently, none of X1–X3 can reproduce the committed evidence. Resolve the source from THOTH's directory and use that same path for X3, which also currently references the nonexistent local file.

## C02

**Resolve Library paths before changing the subprocess directory**

`reviews-cross-lane/claude_rev_b2_rank25_cistep_20261223.py`

When either Library argument is relative, the source-binding commands resolve it from the caller's directory, but `run_engine()` and `run_validator()` pass the same string to subprocesses with `cwd=res`. For example, sibling arguments `research` and `library` cause the engine to inspect `research/library` instead of the supplied `library` directory. This makes a valid replay stop as `UNVERIFIED`, or measures a different checkout if that nested path exists, despite logging the intended Library's HEAD. Resolve the positional paths to absolute paths when parsing them so provenance checks and measured commands use the same checkouts.

## C03

**Repoint the reproduction independently of the supplied clone path**

`reviews-cross-lane/claude_rev_maat326_range_shape_20261223.py`

When the documented `kop_root` argument points anywhere other than `/home/claude/argo-kop`, the probe cannot reproduce the review: the published reproduction hardcodes that original path, but this replacement anchor is constructed from the caller's path, so the assertion fails even with the correct checker blob. The earlier untouched run also executes the hardcoded checker rather than the clone whose hash was checked, potentially measuring a different checkout. Match the reproduction's existing `CHECKER` assignment independently of `KOP` and repoint both the baseline and copied runs to the intended checker. This preserves the required source binding for measured claims.

AGENTS.md reference: [AGENTS.md:L22-L22](https://github.com/Sangaa/ARGO-Research/blob/9fb543152acb75780340f104e364bd221f587114/AGENTS.md#L22-L22)

## C04

**Validate the harness result before reporting no survivors**

`hermuz-engineering-log/probes/2026-12-23T0853Z/hermuz_pairs_838.py`

If a pair-deletion run crashes a mutant, the underlying harness reports `NOT CAUGHT (no SELFTEST line, ...)` and includes it in its not-caught tally, but this parser only recognizes `SURVIVED`. Likewise, a failed baseline produces `RESULT=UNVERIFIED` without any survivor lines. Both cases therefore print `survivors []`, indistinguishable from all twelve mutants being caught, and the probe exits successfully. This can incorrectly support the conclusion that the deleted checks have no additional coverage. Check the harness result and tally, reject unverified or inert runs, and include `NOT CAUGHT` cases in the reported failures; the single-deletion census uses the same incomplete parser.

## C05

**Preserve the test output and propagate execution failures**

`hermuz-engineering-log/probes/2026-12-23T0653Z/sorted_arm_830.sh`

When setup, mutation, or test execution fails, this driver continues and ultimately returns the successful cleanup status. Replaying it here produced copy errors, a mutation traceback, and `NO TESTS RAN`, but exited 0. Moreover, `tail -1` removes the test count and individual failure details needed to distinguish the claimed caught mutation from unrelated errors; no baseline or mutant transcripts accompany the reported three and six runs. Fail immediately on setup/mutation errors, retain the complete test output, and propagate the test status after cleanup so this probe supplies auditable evidence for the measured claim.

AGENTS.md reference: [AGENTS.md:L22-L22](https://github.com/Sangaa/ARGO-Research/blob/5e0fd0ba881ea6aba70f427871571b9a5824448a/AGENTS.md#L22-L22)

## C06

**Purge bytecode even when the cache mirror is the source directory**

`tools/guard_part_arms.py`

When the validator uses `-X pycache_prefix=/`, CPython actually stores its bytecode beside the source, but this condition excludes that directory from every purge. Successive same-sized mutants can therefore import stale bytecode and produce incorrect coverage results. Reproduced using this repository's `SUBJECT` and `VAL_ONE_PIN` fixtures: an ordinary cache prefix reports the expected **1 uncovered** part, whereas `/` reports **2 uncovered**, incorrectly marking the tested `b > 0` operand uncovered. Python's `--help-xoptions` describes this option as “write .pyc files to a parallel tree”; `/` makes that computed tree coincide with the source directory rather than disabling caching. Keep purging the bytecode there using the new suffix restrictions and subject-path protection, or explicitly return UNVERIFIED instead of scoring stale imports.

## C07

**Restrict prefix-cache deletion to bytecode files**

`tools/guard_part_arms.py`

When the validator uses `-X pycache_prefix=/`, the mirrored cache directory resolves to the source directory itself (Python's `--help-xoptions` describes this option as “write .pyc files to a parallel tree”). The `subject.stem + '.*'` glob then matches and deletes `subject.py`, along with any same-stem non-bytecode files. I reproduced this with a temporary subject: the baseline validator fails with `ModuleNotFoundError`, the tool returns `UNVERIFIED`, and the source remains deleted because the baseline runs before the restoration blocks. Restrict deletion to bytecode filenames and explicitly exclude the source rather than assuming a prefix-cache directory contains only disposable files.

## C08

**Track the BOM skip as a moved perturbation**

`tools/printed_identity_runtime.py`

When a certificate hashes only a prefix contained within the BOM, moving the flip past that prefix leaves every byte it actually reads unchanged. For example, a certificate publishing `sha1(f.read(2)).hexdigest()` on a UTF-16 subject returns `CHECKED` on the parent commit but `DEFECT` here, despite correctly deriving its identity from the bytes read; the same regression reproduces with UTF-32 and UTF-8 BOMs. Because `offset` is overwritten here, the later `moved_from` safeguard does not recognize this automatic move. Preserve the original offset and apply the existing `UNVERIFIED` handling when an identity survives a perturbation moved past the BOM, rather than accusing a correct prefix reader.

## C09

**Fail the mutation probe on unexpected arm outcomes**

`reviews-cross-lane/claude_789_decode_control_mutants.py`

If the runner or any mutant fails to start, or the decode controls regress, this probe still exits successfully as long as its replacement anchors exist: the arm results are only formatted and printed, and never affect `rc`. I reproduced this by inserting a runtime exception before the runner's entry point while preserving every anchor; all 16 runs printed `? rc=1`, but the probe exited 0. This contradicts the stated requirement that a mutant that cannot import is a failed arm and prevents the probe from serving as a regression check. Compare each result and exit status with the expected BASE/M0/M1/M2 outcomes, and return nonzero for missing results or mismatches.

## C10

**Apply the creation-time lower bound to CLAUDE markers**

`reviews-cross-lane/claude_patrol_rate_denominator_20261221.py`

If a CLAUDE marker created before W0 is edited after W0, the repository comments endpoint returns it because GitHub defines `since` as filtering results "last updated after the given time," not created after it ([API documentation](https://docs.github.com/en/rest/issues/comments#list-issue-comments-for-a-repository)). This predicate checks only the creation-time upper bound, so that older marker is incorrectly counted inside the frozen window; evaluating the predicate with a December 19 marker updated on December 21 reproduces the overcount. Require `W0 <= c["created_at"] < W1`, as the HERMUZ scan already does, so later edits cannot inflate the historical marker count.

## C11

**Exclude deferred generator bodies from argument comparisons**

`tools/printed_identity_claims.py`

When a multiline identity print receives `(_h == sys.argv[2] for _ in [0])` as another argument, with the comparison on the following line, this change credits the comparison as a check performed before publication. However, `print` only displays the generator object; its body never executes. I reproduced the parent reporting `PRINTED_DIGEST_UNCOMPARED` and this commit reporting `PRINTED_WITH_DIGEST`, while the fixture prints the identity and exits successfully under a mismatching pin. Distinguish eagerly evaluated argument expressions from deferred generator bodies rather than exempting every descendant of the printing call.

## C12

**Exclude starred displays from the single-trip inference**

`tools/printed_identity_claims.py`

A display containing one starred element can yield multiple items: `[*range(2)]` has one AST element but produces two loop iterations. Treating it as single-trip can therefore discard a comparison that prevents later iterations from failing. With `pins = iter([sys.argv[2]])`, a loop over `[*range(2)]` that first executes `pin = next(pins)` and then `if _h == pin: break` is a working gate: a match breaks and publishes the identity, while a mismatch reaches the second iteration and raises `StopIteration` before printing. This commit changes that example from `PRINTED_WITH_DIGEST` to `PRINTED_DIGEST_UNCOMPARED`. Treat displays containing `ast.Starred` as having unknown cardinality unless their expansion is independently bounded.

## C13

**Normalize interpreter metadata before comparing the baseline log**

`reviews-cross-lane/horus_r34_probe_718_driver.py`

When the documented re-run uses a different Python installation, A0 fails even if every scored result and guard behaves identically: the driver prints its interpreter version and includes `sys.executable` in all six command lines, while this comparison permits only one differing line. Running the documented command in the supplied Python 3.14.4 environment produced `log_lines=82 differing=7 DIFFERS` and `RESULT DIFFERS:1 4/5`, with all five expected return codes and markers matching. Even the recorded Python version installed at another executable path would introduce multiple differences. Normalize interpreter paths and version metadata separately, or compare the substantive scored output, so environment-only changes do not become false experimental failures.

## C14

**Restore the original tool even when a mutation run aborts**

`reviews-cross-lane/semer_tooltest_paired_binary_bounds_20261221.py`

If a mutant's test run exceeds the 120-second timeout, `run()` raises `TimeoutExpired` after the modified source has been written, bypassing the restoration on line 38. An interruption or later assertion failure has the same effect. This leaves the supplied workspace containing a mutant rather than the original tool, potentially contaminating subsequent tests or reruns. Injecting a timeout on the first mutant reproduced this: `_require_int` remained changed to `if value < minimum:`. Wrap the mutation loop in `try/finally` so the original source is restored on failure as well as success.

## C15

**Clear bytecode caches before judging each mutant**

`hermuz-engineering-log/probes/2026-12-18T0453Z/guard_part_removal_probe.py`

When successive mutants of an imported tool are written within the same filesystem timestamp second, Python can execute the previous mutant's cached bytecode: `weaken()` adds the same number of bytes to every mutation, and the reused copies retain `tools/__pycache__`. The judge's `-B` neither prevents reading caches nor propagates to subprocesses; for example, `test_session_experience_applicability.py` launches `session_decision.py` without it. I reproduced the resulting false survivor by giving applicability mutants 64 and 54 the same timestamp: mutant 54 passed using mutant 64's cache, but failed two assertions after clearing it. Remove the tool bytecode caches before every judge run so coverage scores reflect the current mutation rather than execution timing.

## C16

**Assert the kernel refusal in the tampered-receipt control**

`tools/engine_link1/run_engine.py`

If the kernel incorrectly accepts a tampered receipt, this control still prints `CAUGHT` because it checks only stage B's refusal; `crep['kernel_on_tampered_receipt']` and the kernel exit code are never asserted. Replacing the decision response with `CONTINUE_ELIGIBLE_WORK` and `LOCAL_RECEIPT_BYTES_MATCH` reproduced that false-positive control result. This leaves the README's claimed second independent guard untested. Require the kernel's reconciliation status, unverified receipt, and appropriate exit code as part of the tamper control's success condition.

AGENTS.md reference: [AGENTS.md:L22-L22](https://github.com/Sangaa/ARGO-Research/blob/f8a96817236a5e90f5ef3c5c55300503cc6a98b7/AGENTS.md#L22-L22)

