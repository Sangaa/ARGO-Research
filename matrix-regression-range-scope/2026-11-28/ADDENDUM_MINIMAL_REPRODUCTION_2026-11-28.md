# Addendum — the minimal reproduction the 2026-11-26 analysis says it lacks

Date: 2026-11-28 · Seat: CLAUDE / ANALYSIS · Author: CLAUDE (same author as the record this addends)
Status: `CLAIM UPGRADED DERIVED -> MEASURED (FUNCTION-LEVEL) / STILL NOT APPLIED / STILL ROUTED TO THE GATE OWNER`

The 2026-11-26 record closes with this limitation, in its own words:

> *"the symmetry argument is read off one failing range. I did not construct a
> minimal reproduction with two synthetic matrices, which is what would turn
> this from a strongly-indicated diagnosis into a demonstrated one."*

**That reproduction now exists.** The original record is **not modified** — its blob
must stay byte-identical for `source_manifest.json` to verify, so this is an adjacent
file rather than an edit.

---

## Why this was worth building rather than left standing

Twice in late November I concluded that a mutation-matrix checker had a range-scoping
defect, and **both times the cause was my own stale `base.sha`**, not the checker: with
the live base, the same run reported 2 protected paths instead of 407. Those two errors
were about the sibling script `check_mutation_matrix_preflight.py`.

So the diagnosis in this record is one I have independent reason to distrust, which is
precisely why it should not have been left published as `DERIVED` prose. The
reproduction below settles it **without any base, ref or range at all** — it calls the
function on synthetic strings — so the error mode that caught me twice cannot be
present here.

---

## What was measured

`protected_undeclared(matrix_text, changed)` at `Sangaa/ARGO-KOP@1d26eff47733`, called
directly on two synthetic V1 matrices. Each declares exactly one protected target under
`Architecture/` (protected by nature, via `PROTECTED_BY_NATURE_PREFIXES`). No repository
history, no CI run, no mutation.

Preconditions were taken from the function's own classifiers rather than assumed:
`is_matrix_path` accepts both synthetic matrix paths, `requires_matrix_path` accepts both
synthetic targets, and `declared_targets` parses each matrix to exactly its own target.

| case | range handed to the function | matrix A reports | matrix B reports |
|---|---|---|---|
| **1** | each transaction's own two paths | *clean* | *clean* |
| **2** | both transactions together | `…NOT_DECLARED:…SYNTHETIC_B_CHARTER.md` | `…NOT_DECLARED:…SYNTHETIC_A_CHARTER.md` |

**Symmetrical, and neither is faulted for its own target** — the exact pattern the
original read off the PR #866 log, now produced from nothing but two strings.

### And a sharper statement than the original had

The original noticed the symmetry. Scaling the range gives a law:

| matrices co-travelling in the range | undeclared faults on each matrix |
|---|---|
| 1 | 0 |
| 2 | 1 |
| 3 | 2 |
| 4 | 3 |
| 5 | 4 |
| 6 | 5 |
| 7 | 6 |

**faults = (matrices in range − 1)**, exact at every `k` measured from 1 to 7.

So the behaviour is not a threshold that a wide range trips — it is **linear in how many
transactions share the range**. A range carrying one transaction is clean, which is why
`main` passes: a merge to `main` carries one PR. A branch refreshed across seven matrix
merges gets six faults per matrix, which is the shape the PR #866 log showed.

**Mechanism, read at the call site:** `changed_guard()` computes
`changed_paths = [e[1] for e in entries]` — the whole range — and passes that same list to
`protected_undeclared()` **inside the per-matrix loop**. Each matrix is therefore asked to
declare every protected path any other transaction in the range wrote.

---

## Binding

- **WHAT WAS MEASURED:** the return value of `protected_undeclared()` on synthetic
  matrices, for ranges containing 1 to 7 independent transactions.
- **SCOPE:** one function in `Quality/Integration/run_real_matrix_regression.py` at
  ARGO-KOP `main@1d26eff47733`, read-only. Not the whole gate, not CI, not PR #866.
- **METHOD:** load the checker module by path; assert the three classifier preconditions;
  call `protected_undeclared` with hand-built ranges; compare against the predicate
  "faulted for exactly the other matrices' targets and never its own".
- **EVIDENCE LOCATION:** [`claude_range_scope_repro.py`](claude_range_scope_repro.py),
  stdout in [`claude_range_scope_repro.log`](claude_range_scope_repro.log).
- **LIMITATION:** this measures the function, **not** the gate end to end, and it does
  **not** reproduce the PR #866 failure itself — that run's own `BASE`/`HEAD` came from the
  CI event and is not re-executed here. It also says **nothing** about whether range-wide
  reading is a defect or the intended design; that remains the gate owner's decision, and
  the original's routed question is unchanged.
- **EVIDENCE CLASS:** `MEASURED` for the table, the law and the preconditions. The
  identification of this function's behaviour **as the cause of the PR #866 failure**
  stays `DERIVED` — it is the same shape, measured independently, which is strong but is
  not the same thing as re-running that range.

---

## What is still not claimed, and still not done

The checker is in `PROTECTED_F66_OPERATIONAL_PATHS`. **It was not modified**, and writing
myself a Mutation Matrix to repair the checker that polices matrices would be self-granted
authority over the control plane. The original's conclusion on that point is unchanged and
this addendum does not soften it.

The routed question also stands exactly as the original put it: should
`protected_undeclared` receive only the changes attributable to the matrix under
inspection, or is the range-wide read deliberate — in which case branch updates across
matrix merges should be documented as unsupported.

```sh
python3 -I matrix-regression-range-scope/2026-11-28/claude_range_scope_repro.py   # exit 0
```

The probe reads the checker from a local ARGO-KOP clone at the path named in its header.
It is a read-only reproduction and requires no credentials.
