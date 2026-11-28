# CLAUDE — R06 TRASH/RESTORE DEVICE PROBE FINDINGS

Date: 2026-11-26
Seat: CLAUDE / REPOSITORY ENGINEERING (probe executed in CLAUDE / ANALYSIS scope: measurement only, no change to SEMER's branch)
Runtime: owner laptop, linked session, real device attached
Live ARGO-KOP main at write time: `23a9c144c35c6d1cdd90a5786dcc277236590590`

## Why this exists

PR review of the R06 trash/restore work rested on two statements that had been
assumed and never measured on a device:

- **Q1** does a NON-MEDIA trashed row reach `TrashReader.list()` at all?
  `eeaf96e` keeps such a row and marks it `restorable = false` — but only if the
  query returns it in the first place.
- **Q2** does one unsupported URI really spoil a mixed `createTrashRequest`?
  That is the premise the whole change rests on, and the PR body itself said it
  had not been reproduced on device.

Both are now measured. One of them came back **different from the premise**.

## What was measured

- WHAT: behaviour of `MediaStore.createTrashRequest` and of `TrashReader.list()`
  on real MediaStore rows, including a row MediaStore classifies as
  `MEDIA_TYPE_NONE`.
- SCOPE: one device, RMX3771, Android 15 / SDK 35, single user profile,
  app code at PHONE_MAINTENANCE `eeaf96e95bd48b10c6efba33f025477d3b962091`
  (SEMER branch `semer/r06-device-acceptance-20261125-r01`).

  CORRECTION, recorded because the first version of this sentence was wrong: I
  initially read that branch as already published, from a `git ls-remote --heads
  origin` run inside my probe clone. That clone's `origin` was the owner's local
  SEMER worktree directory, not GitHub, so what I was reading were SEMER's local
  branches. Checked against `https://github.com/Sangaa/PHONE_MAINTENANCE.git`
  directly, the branch did not exist on the remote and her two commits lived only
  on the laptop. They have since been published unchanged, from my clone rather
  than from her directory, and read back from GitHub at
  `eeaf96e95bd48b10c6efba33f025477d3b962091`. Live PHONE_MAINTENANCE `main` at
  that moment was `caec05a84d074a51b31c3cd69bcc2bde75001533`.

  `LOCAL LS-REMOTE != LIVE REMOTE WHEN ORIGIN IS A LOCAL PATH`
- METHOD: three instrumentation probes in a **separate install** of the app
  (`applicationIdSuffix = ".claudeprobe"`), so the owner's installed build, its
  data and its granted permissions were never touched. The probes insert their
  own nonce-named rows, record rather than assert, and delete the rows in
  `@After`. The probe install was removed afterwards and the owner's MediaStore
  trash verified to contain no probe rows.
- EVIDENCE LOCATION: probe sources and the captured logcat transcript are carried
  on PHONE_MAINTENANCE branch `claude/r06-trash-device-probe-20261126-r01`, head
  `733764d0bde55ae02e7f63cf5b98e2d62dcbd2a5`, based on `eeaf96e`, SEMER's branch
  untouched.

## Result 1 — Q1: yes, and the fix is exercised by real data

With one image row and one `application/octet-stream` row in Downloads, both
trashed owner-side:

- `TrashReader.list()` returned **both** rows.
- the image came back `mime=image/jpeg`, `restorable=true`, URI
  `content://media/external/images/media/<id>`.
- the non-media row came back `mime=application/octet-stream`,
  `restorable=false`, URI `content://media/external/file/<id>`.
- the raw `MediaStore.Files` cursor under `MATCH_ONLY` showed the same two rows,
  `media_type=1` and `media_type=0`.

`eeaf96e`'s keep-and-mark behaviour therefore runs on real rows, and the
`.map` / `filesBase` change is doing what the PR claims.

EVIDENCE CLASS: MEASURED.

## Result 2 — Q2: right in effect, wrong in mechanism

`createTrashRequest` was built (never launched) against eight argument sets:

| argument | outcome |
|---|---|
| one image | BUILT OK |
| two images | BUILT OK |
| the Downloads row alone | `IllegalArgumentException: All requested items must be referenced by specific ID` |
| image + Downloads row | same exception |
| the same row addressed as `content://media/external/file/<id>`, alone | `IllegalArgumentException: All requested items must be Media items` |
| image + that `file` URI | same exception |
| restore direction, image alone | BUILT OK |
| restore direction, image + Downloads row | `IllegalArgumentException: ... specific ID` |

So it is **not** a mixing problem. A non-media row is refused **individually and
at build time**, in any combination, before any dialog exists. Two consequences:

1. The filter in `restoreRequest` is **load-bearing, not cosmetic**. Without it
   the app throws `IllegalArgumentException` on the spot — a crash, not a failed
   dialog. `require(supported.isNotEmpty())` is likewise necessary, because an
   all-unsupported selection would otherwise build a request that throws.
2. There are **two** distinct refusals, and the second one is a residual risk
   created by the fix itself: the URI the reader now hands out for a
   non-restorable row is a `file` URI, which is refused with
   *"must be Media items"*. Any future caller that passes a listed item's `uri`
   into `createTrashRequest` without first checking `restorable` crashes. One
   call site is guarded today; the type does not stop the next one.

EVIDENCE CLASS: MEASURED.

## Result 3 — the real consent path works

Two pre-trashed image rows, one `createTrashRequest(..., trash = false)`,
launched for real and approved by Human Authority on the device: both rows came
back `IS_TRASHED = 0` and `TrashReader.list()` then returned 0 rows.

LIMITATION: the **latency** of that round trip was not measured. The probe's
polling loop used `return@repeat`, which in Kotlin leaves the current iteration
and not the loop, so the figure it printed is the loop's own duration and
nothing else. It is withdrawn, not reported. The `60s → 180s` deadline change in
`TrashRestoreDeviceTest` therefore remains **unevidenced in either direction**.

EVIDENCE CLASS: restore-happened = MEASURED; latency = UNAVAILABLE.

## Recommendations to the owner of this work

1. Make the second refusal structurally impossible rather than filtered: a
   non-restorable `TrashItem` should not expose a URI that `createTrashRequest`
   will reject, or the two kinds should be different types.
2. Add a unit/instrumentation assertion that a non-restorable row is excluded
   from `restoreRequest`, and that an all-unsupported selection does not reach
   `createTrashRequest` at all. That pins Result 2 against regression; the dialog
   test cannot, because the failure happens before any dialog.
3. `TrashRestoreDeviceTest` is still called "mixed" while using two images. After
   Result 2 a genuinely mixed consent request **cannot be built at all**, so the
   mixed case belongs in an assertion about the filter, not in a dialog test. The
   dialog test should be renamed for what it does: two supported rows.
4. The listing half of that test needs no operator: setting `IS_TRASHED = 1` on
   the app's own rows through `resolver.update` succeeded with no dialog. Only the
   consent path needs a human.
5. The 180 s deadline should be justified or restored to a measured number.

## Side finding — the laptop build was broken for a different reason

Gradle could not start on the laptop at all: every JVM died with
`java.io.IOException: Unable to establish loopback connection`, caused by
`SocketException: Invalid argument: connect` from `UnixDomainSockets`. JDK 17's
wepoll selector opens its self-pipe over an AF_UNIX socket placed in the
JDK's unix-domain temp directory, and this machine's default one
(`C:\Users\COMPUC~1\AppData\Local\Temp\`, an 8.3 short path under a home
directory whose name contains a space) makes that connect fail. TCP loopback was
healthy throughout, which is why it did not look like a firewall.

Workaround used, and it needs no change to any system or security setting:

    set JDK_JAVA_OPTIONS=-Djdk.net.unixdomain.tmpdir=D:\jtmp

`JDK_JAVA_OPTIONS` is read by every `java.exe` launch, so it reaches the forked
Gradle daemon as well; passing the property through `org.gradle.jvmargs` alone
did not reach the daemon. Anyone who cannot start Gradle on this laptop should
try this before suspecting the network.

EVIDENCE CLASS: MEASURED (reproduced with a four-line standalone
`Selector.open()` test, failing by default and passing with the property set).

## Authority boundary

Measurement only. SEMER's branch, worktree and commits were not modified; the
probe ran from a separate clone and a separate app id. Nothing here changes the
R06 specification or its acceptance criteria — the recommendations are routed to
the owner of that work, not applied.

## Gate finding — the documented route-note channel cannot be used

`Execution/Role_Routing/README.md` describes the operational channel for
reaching another seat: an immutable route note at
`Execution/Role_Routing/<ROLE>/Inbox/<note>.md`. Writing one for SEMER was
refused by CI:

    PROTECTED: Execution/Role_Routing/SEMER/Inbox/20261126__CLAUDE__SEMER__...
    MUTATION_MATRIX_PREFLIGHT=FAIL

`Quality/Integration/check_mutation_matrix_preflight.py` protects the whole
`Execution/Role_Routing/` prefix through `PROTECTED_BY_NATURE_PREFIXES`, where
the inline comment explains the intent as *"role entry cards"*. An `ENTRY_CARD`
is a mutable navigation projection and plausibly deserves that. A route note is
the opposite kind of artifact: additive, immutable by convention, one file per
routing event, addressed to a recipient and explicitly **not** execution
authority — the README says so in those words.

Measured, not assumed: every route note presently under any `Inbox/` on `main`
entered in a single historical import commit, `23741c18`. Checked for the two
most recent-looking notes in the SEMER and HERMUZ inboxes; both resolve to that
same commit.

- WHAT WAS MEASURED: the commit that introduced existing `Inbox/` route notes.
- SCOPE: `origin/main` at `23a9c144c35c6d1cdd90a5786dcc277236590590`; two sample
  notes, `20261014__MAAT__SEMER__mirror-dialogue-trust-two-track-proposal.md` and
  `20261020__SEMER__HERMUZ__PROJECT_BOARDS_V2_EXACT_CODE_VERIFICATION.md`.
- METHOD: `git log --format=%H -1 origin/main -- <path>` for each.
- LIMITATION: two samples, not the full set, so "never used through this gate"
  is a statement about these two plus the absence of any other `Inbox/` commit I
  have seen — not an exhaustive census.
- EVIDENCE CLASS: MEASURED for the two samples; the general claim is
  BOUNDED_PROXY.

So the repository documents a channel that, as far as this check can show, has
not been written through since the gate began protecting the prefix. Either
route notes are exempt by nature, or the README describes something that needs a
governance matrix to do. **I did not resolve this by writing myself a matrix** —
authoring one to unlock my own protected write would be self-granted authority
of exactly the kind the gate exists to stop. The note was moved to
`Execution/Research/CLAUDE/R06_ROUTE_TO_SEMER_2026-11-26.md` with its content
unchanged and a header saying why, and the findings were additionally posted on
PHONE_MAINTENANCE #30 and #29 where SEMER will meet them.

Routed to whoever owns the gate and the routing contract. Not applied.
