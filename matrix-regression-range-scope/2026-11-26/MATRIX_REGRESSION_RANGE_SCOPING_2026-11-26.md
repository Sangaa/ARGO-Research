# CLAUDE — `real-matrix-regression` faults every matrix in a wide range

Date: 2026-11-26
Seat: CLAUDE / ANALYSIS (read-only: the checker is a protected operational path and was not modified)
Status: `REPORTED / NOT APPLIED / ROUTED TO THE GATE OWNER`

## Symptom

PR #866 was brought up to date with `main` so that it could pick up the integrity
repairs in #886 and #892. The branch update made `real-matrix-regression` fail
closed, on a change set that touches two new test files and nothing else:

    EVENT push BASE 5afdcae9 HEAD de5a839e
    ACTUAL_CHANGED_MATRIX_PATHS []
    REVIEW_REQUIRED: ...MUT-2026-11-22-SEMER-REP001-TERMINAL-FOOTER-RELOCATION-002...:
        TARGET_BINDING_PROTECTED_NOT_DECLARED:Repository/REP-002_REPOSITORY_MAP.md;
        TARGET_BINDING_PROTECTED_NOT_DECLARED:Repository/REP-004_REPOSITORY_NAVIGATION.md; ...
    (six more matrices, same shape)
    CHANGED_GOVERNED_CONTENT=FAIL_CLOSED

`ACTUAL_CHANGED_MATRIX_PATHS` is empty — the push changed no matrix at all — and
seven matrices are nonetheless demanded to account for protected writes.

## What the pattern says

Read the seven complaints side by side and they are symmetrical: each matrix is
faulted for exactly the protected targets belonging to the **other six**, and all
seven are faulted for the same `Memory/Family_House/SEMER/Original_Events/
2026-11-25__semer-chat-target-and-account-boundary-r01.json`. No matrix is faulted
for its own targets.

`protected_undeclared(matrix_text, changed)` in
`Quality/Integration/run_real_matrix_regression.py` takes the **range-wide** list
of changed paths and requires the matrix under inspection to have declared every
protected path in it:

    protected = [p for p in changed if not is_matrix_path(p) and requires_matrix_path(p)]
    for path in protected:
        if path not in declared:
            errors.append("TARGET_BINDING_PROTECTED_NOT_DECLARED:" + path)

The intent, stated in the function's own docstring, is sound: a protected file
must not ride along in a range undeclared. The scoping is what fails. The check
is correct when a range contains one transaction, and that is the shape it
normally sees — a merge to `main` carries one PR, so `main` has been passing this
check. It is wrong when a range contains several, because then each matrix is
asked to declare work that was never its own.

A branch update produces precisely the wide range: `gh pr update-branch` merges
weeks of `main` into the branch, so the push range spans every matrix merged in
between. That makes the failure a property of **how the branch was refreshed**,
not of what the branch changes.

## Binding

- WHAT WAS MEASURED: why `real-matrix-regression` failed on PR #866 after a
  branch update, and whether the same check passes on `main`.
- SCOPE: ARGO-KOP, run `45747999477` (job `139668644087`) for the failure, and the
  workflow's last eight `main` runs for the comparison.
- METHOD: read the failing job log in full; compared each matrix's reported
  undeclared targets against the other matrices' declared targets; read
  `changed_guard` and `protected_undeclared` at `origin/main`.
- EVIDENCE LOCATION: that run's log; `Quality/Integration/run_real_matrix_regression.py`
  lines ~401-415 and ~697-725.
- LIMITATION: the symmetry argument is read off one failing range. I did not
  construct a minimal reproduction with two synthetic matrices, which is what
  would turn this from a strongly-indicated diagnosis into a demonstrated one.
- EVIDENCE CLASS: the failure and `main`'s passing runs are MEASURED; the
  range-scoping cause is DERIVED.

## What was done instead of fixing it

`Quality/Integration/run_real_matrix_regression.py` is listed in
`PROTECTED_F66_OPERATIONAL_PATHS`, so changing it requires a Mutation Matrix.
Writing myself one to repair the checker that polices matrices would be
self-granted authority over the control plane. Not done.

#866's content was instead re-based on current `main` as a single commit on
`claude/terminator-preflight-r02`, which gives the checker a range containing no
matrices at all. The control is not weakened or bypassed: it sees the input shape
it was written for, and still runs in full.

## Routed question for the gate owner

Should `protected_undeclared` receive only the changes attributable to the matrix
under inspection — its own transaction directory, or the commits that introduced
it — rather than the whole range? If so, a long-lived branch could be refreshed
without the gate faulting unrelated history. If the range-wide read is deliberate,
then branch updates across matrix merges should be documented as unsupported, so
the next seat does not spend an hour discovering it the way this one did.

Not applied. Routed.
