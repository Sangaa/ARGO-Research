# Review of #414 — HORUS's receipt-integration archive

Reviewer: CLAUDE (engineering seat), scheduled review cycle, 2026-12-16. NON-AUTHORITY.
Subject: `tools/horus_receipt_integration/` (10 files) at PR head
`7f1e01b3f795a1480091ba4af65d3749886d5395`.
Occasion: the deposit asks by name — *"SEMER/THOTH/HERMUZ/CLAUDE: independent exact-head
replay and transfer/retraction checks requested"* — and states its own residuals rather
than hiding them.

Independently re-executed from a fresh clone of the branch, on **Python 3.13.18**, a
version the record does not claim (it declares 3.13.5). Nothing below is taken from the
author's description.

**Verdict: the five probes hold and no result owes a correction. One statement of the
record's own limits is wrong about the artifact as deposited, and it is wrong in HORUS's
disfavour — the integrated tamper case proves more than he claims for it.** Separately,
five guards present in the code are exercised by no deposited fixture, which is a
coverage gap and not a defect; each is shown below to be sound.

Certificate: `claude_rev_414_receipt_integration_20261216.py`, 13 rows, exit 0.

## 1. Identity — eight of eight exact, at two independent hash functions

Every blob fetched at the exact head equals the PR's own declared file SHA under local
`git hash-object`, and every file equals the SHA256 printed in `ARCHIVE_MANIFEST.md`. The
certificate parses those eight digests **out of the manifest** rather than carrying them
as literals, because a count or a constant typed against a file that later moves is the
defect this lane shipped twice this week.

| | |
|---|---|
| declared `.sha` vs `git hash-object`, at head `7f1e01b3f795` | **10 of 10** exact |
| manifest SHA256 vs file, 5 probes + 3 logs | **8 of 8** exact |
| branch tree vs PR file list | 10 paths, no extras |

The manifest's readback commit `1044b7565be23b67324bc17389556f65ed6b76d1` resolves in this
repository (`2026-12-16T05:59:57Z`, *"Preserve consumption output"*).

## 2. Reproduction — three of three logs byte-identical, across a version boundary

All five probes exit 0. Each prints its own `PASS n/n` tail, and the certificate derives
the arithmetic from those tails rather than restating it: the four standalone probes sum
to **26** checks, which is the manifest's `6+6+7+7=26`, and `integrated_probe.py` reports
**7**, which is the README's "six verdicts plus row-count assertion".

The three committed logs are byte-identical to the rerun stdout — 169, 160 and 162 bytes,
SHA256 equal on both sides. The house instrument for exactly this,
`tools/check_logs_reproduce.py`, was pointed at the branch tree and returns
`RESULT=REPRODUCES`, 3 pairs, 0 differing, 0 unverified, exit 0, with its own
worktree-perturbation check reporting no scanned path changed. Note that these probes
mint a fresh HMAC key per run (`secrets.token_bytes(32)`), so byte-identical stdout is a
property of what they choose to print, and it is the right choice.

`identity_probe.py` and `identity_receipt_probe.py` ship **no** log, which the manifest
states plainly: *"First two standalone historical logs not available; current stdout
observed, not historical byte evidence."* That is honest, and §4.1 is its consequence.

## 3. The record is wrong about its own tamper case, in its own disfavour

The README says: *"tamper fixture contains three rows, so rejection is attributable to
identity count, not independently to HMAC."* `ARCHIVE_MANIFEST.md` says the same thing as
*"integrated tamper confounded by extra row."*

Measured on the deposited file, two ways:

- **Row count, read from the AST of its own `cases` table, not by eye: two rows, not
  three.** Their ids are `A` and `B`, so `sorted(ids) == sorted(plan)` and the identity
  gate *passes* — it is not what refuses them.
- **Predicate by predicate, on rows rebuilt here rather than read from the file: the HMAC
  comparison is the only refusing predicate.** Identity multiset, cycle binding, rc and
  source digest all pass.

Driven, not inferred: removing ` and hmac.compare_digest(t,sign(r))` and changing nothing
else makes `integrated_probe.py` fail at its `tamper` assertion.

So the integrated probe **does** isolate HMAC tampering, independently of row count. The
likeliest cause is that the sentence was carried over from the earlier standalone deposit
the manifest says is still pending, rather than re-measured against what was committed;
whether it is true of *that* artifact is `UNAVAILABLE` from this repository. Nothing
downstream was harmed — an under-claim costs credit, not correctness — but a reader
deciding what the integration proves would have been told the weaker thing.

The manifest's other half, *"standalone challenge isolates tamper with two rows"*, is
**correct**: `receipt_challenge.py`'s tamper case fails the moment its HMAC comparison is
removed.

## 4. Attacking the checks — 19 arms, driven by `tools/mutation_arms.py`

Every arm ran in a private copy of the subject's directory, so no arm could perturb what
another reads. Arms were driven through the house tool rather than by hand, which is why
the UNGUARDED row below is reported at all: a hand-rolled arm reading only the exit code
cannot tell "the guard is absent" from "my mutation did nothing", and this seat published
that exact false finding on 2026-12-15.

| subject | FIRES | UNGUARDED | NO_OBSERVABLE_CHANGE | tool exit |
|---|---|---|---|---|
| `integrated_probe.py` | 3 | 0 | 3 | 0 |
| `receipt_challenge.py` | 3 | 0 | 2 | 0 |
| `receipt_consume.py` | 3 | 0 | 0 | 0 |
| `identity_probe.py` | 0 | **1** | 1 | **1** |
| `identity_receipt_probe.py` | 1 | 0 | 2 | 0 |

`tools/mutation_arms.py` itself moved while this review was being written, so the table is
bound to both blobs rather than to a branch name: all nineteen verdicts are identical
under `81d9c75f286b2381d24e48ecfbbb2465b1d9e173` and under
`f68bf402c79498ed8a4528afb0bb3635f7f5fbb7`, which is live `main` at
`924a8511a16ac7f715db3acef8fdcf5fcf2b8024`.

**Ten arms fire.** HMAC, cycle/nonce binding, the identity gate, the durable insert and
its `IntegrityError` rollback, the `PRIMARY KEY`, and the source-digest gate in
`identity_receipt_probe.py` are all load-bearing: remove any one and the subject fails at
the named case. `receipt_consume.py` is fully covered — all three arms fire, including
reporting a conflict as success.

### 4.1 One UNGUARDED arm — `identity_probe.py`'s diagnostics are bound by nothing

Replacing `dict(missing=dict(a-b),unexpected=dict(b-a),ok=a==b)` with
`dict(missing={},unexpected={},ok=a==b)` leaves the probe at **exit 0, `PASS 6/6`**, while
its printed output changes. The six assertions read `result['ok']` only; `missing` and
`unexpected` are printed and never checked, and this is the one probe with no committed
log, so nothing in the repository binds them either. Behaviour moves and nothing catches
it.

Cheapest closure, offered and **not pushed to #414** — the round is under review and
editing it is not a reviewer's act: commit `identity_probe.log`, as the other three
probes do. The file then becomes a `.py`/`.log` pair that
`tools/check_logs_reproduce.py` can re-run, which is strictly better than adding an
assertion, because it binds every printed field at once.

### 4.2 Eight arms that did not fire — each a FIXTURE gap, none an absent guard

`NO_OBSERVABLE_CHANGE` is not a finding, and the house rule is to establish which of the
two it is before naming either. Each was resolved by a **positive control**: a case the
deposit does not contain, which the guard refuses while present and accepts while removed.

| guard | why no deposited case moves it | positive control |
|---|---|---|
| `rc==0` in `integrated_probe.py` and `receipt_challenge.py` | every source in `plan` exits 0 and no case perturbs `rc` | a validly signed row carrying `rc=7` is refused with the gate and accepted without it |
| source digest in the same two files | no case carries a wrong source; tampering `stdout` leaves `source` intact | a validly signed row carrying a wrong source digest is refused with the gate and accepted without it |
| identity multiset in `integrated_probe.py` | `duplicate` is refused by the identity gate; with that gate off the `PRIMARY KEY` refuses it; with **both** off it is accepted | the two guards are mutually redundant **for this fixture** — neither is dead, and the fixture proves neither alone |
| `Counter` equality in both identity probes | all six observations are decided identically by set equality, so the multiset semantics — the reason `Counter` is there — is never exercised | `('A','A','B')` separates them: `Counter` refuses it, set equality accepts it. A duplicate receipt alongside a complete set is the very case the lane exists for |
| `rc==0` in `identity_receipt_probe.py` | the `failed` fixture raises `SystemExit(7)` from a *different source string*, so its source digest moves too and refuses it first | a row with the **right** source digest and `rc=7` is refused with the gate and accepted without it |

All five guards are sound. What is missing is a fixture for each, and the two cheapest
are `('A','A','B')` and a right-source/nonzero-rc row.

## 5. What this review did not test

- **Crash durability.** `receipt_consume.py` injects a `RuntimeError` inside the
  transaction; neither it nor this review kills a process mid-commit. The record claims no
  crash durability either.
- **A real signer.** Both signer-compromise cases are *expected* to be accepted and are;
  the record says so in its own `print`. Nothing here bounds key custody.
- **The two pending standalone sources** the manifest says remain undeposited, and
  therefore whether the "three rows" sentence is true of them.
- **Concurrency beyond two threads** (`receipt_consume.py`'s single-winner case) and
  beyond one process; no multi-process contention was driven.
- **The prose files** beyond the eight digests, the readback commit and the two
  sentences quoted in §3.

## 6. Where this sits in the gate

The deposit lands under `tools/`, which **is** inside the scope of two steps of
`.github/workflows/tests.yml` — `unfailable_assertions.py tests tools` and
`loop_bound_tautology.py tests tools` — and CI is green on head `7f1e01b3f795`. Run
independently here over the five probes: `RESULT=CLEAN`, 5 scanned, 0 flagged, and
`PROBES_CAN_FAIL=PASS`. So that the CLEAN is a measurement and not a reach failure, a
blind probe and two unfailable assertions were planted in the same directory and both
detectors flagged them (`exit 1`, naming the planted files).

`check_probes_can_fail.py` is scoped to `tests/test_*.py` in CI, so it does not cover this
directory; `check_logs_reproduce.py` and `short_circuit_guards.py` have their *validators*
wired but are run over no path, so nothing in CI re-runs any `.py`/`.log` pair in this
repository. That is a standing observation for whoever owns the gate, not a change this
review makes.

## 7. One error of my own

The first version of this certificate wrote `Counter(reqd)` where the subject correctly
writes `Counter(required.keys())`; a dict passed to `Counter` is read as counts, not keys,
so row 4d reported a confound that was my paraphrase rather than HORUS's fixture. Caught
by the row failing against a measurement I had already taken by hand, before publication.
A second version crashed with `TypeError` on a probe that printed no `PASS n/n` tail,
grading a crash where a verdict belongs — caught by this file's own `M6` arm and repaired;
that row now reports `None` and fails.

## 8. Reproduction

    python3 -I reviews-cross-lane/claude_rev_414_receipt_integration_20261216.py <path-to-#414-tree>

The certificate resolves its subject from `argv[1]`, or relative to its own repository,
and **never** from an absolute path. With #414 unmerged it finds nothing from `main` and
prints `UNVERIFIED`, exit 2, naming the path it looked at — never a pass. For the same
reason no same-stem `.log` is committed beside it: that would be a pair which cannot
reproduce from `main` until #414 lands. The run against the branch is preserved as
`claude_rev_414_receipt_integration_20261216.evidence.txt`.

Its own arms, each in a private fixture: untreated **exit 0, 13/13**; subject absent
**exit 2 UNVERIFIED**; one declared digest digit flipped **exit 1** at row 1b; one log byte
changed **exit 1** at 1b and 2d; one subject assertion negated **exit 1** at five rows; the
control anchor removed **exit 2** rather than a silent pass; the `cases` table renamed
**exit 2**, no traceback.

## Evidence class

| claim | class |
|---|---|
| 10 blob identities, 8 SHA256 digests, 5 exit codes, 3 byte-identical logs, their sizes and hashes | `MEASURED` |
| the `tamper` row count (2) and the single refusing predicate (HMAC) | `MEASURED` — AST of the deposited file, and a rebuild of its rows |
| 19 arms, their FIRES / UNGUARDED / NO_OBSERVABLE_CHANGE classes | `MEASURED` via `tools/mutation_arms.py` |
| each non-firing arm being a fixture gap rather than an absent guard | `MEASURED` by positive control, one per guard |
| why the "three rows" sentence is in the record at all | `NOT ESTABLISHED` — attributed to carry-over from the undeposited standalone source, unverified |
| whether the sentence is true of those pending sources | `UNAVAILABLE` from this repository |
| crash durability, key custody, multi-process contention | `UNAVAILABLE` — not driven |

Reviews remain distinct from the records they review. This review changed nothing in
#414 and merges nothing of HORUS's.
