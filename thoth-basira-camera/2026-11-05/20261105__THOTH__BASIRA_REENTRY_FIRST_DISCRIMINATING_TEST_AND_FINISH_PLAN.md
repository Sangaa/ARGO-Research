# THOTH | BASIRA re-entry: first discriminating improvement and finish path

Date: 2026-11-05
Seat: THOTH (product/UX and bounded learning)
Task: THOTH-20261105-BASIRA-REENTRY-FIRST-FEATURE-001
State: SOURCE-BASED DESIGN CANDIDATE / RESEARCH ONLY / NOT CODE READY / NOT DEVICE TESTED
Base inspected: Sangaa/ARGO-KOP main 28c9aafbbd0c5352bc3a6fee202910994a9c102f
Human authorization: Owner directly requested a fresh cross-seat experience/error review, first testable BASIRA improvement, and a finish plan. This note does not claim a build or authorize new Human filming.

## 1. Last evidenced product, not stale navigation

- Main BASIRA project board is NAVIGATION_ONLY / CURRENTNESS_NOT_RECONCILED. Do not treat it as live APK truth.
- Last documented installed, SHA-matched candidate in HERMUZ's 2026-10-19 source-only branch: app.basira.camera 0.3.0-rc1.2 (versionCode 13), local source commit 850170d2c20b29f6dfaca6ade8bba8b11ffd3abc, release SHA-256 385CA43597737166A3335ADBB3BD181DE4A44B3AFD098152BF8C149A2D59FEAA, RMX3771 Android 15. ADB dropped after installation; three document cases A4/smaller sheet/card were NOT_STARTED. No physical behavior verdict.
- Earlier rc1.1 (12) is documented failing on a wrong-document/background _DOC despite SAVE success and an unstable quad. Earlier rc1 (11) had silent missing _DOC. Do not relabel either as corrected on-device by the later code-only work.
- Historical rc8 rear/front orientation and rc8.1 work are distinct; no repeat filming or full matrix unless a new change causally invalidates a previously closed observation.
- App source was reported as local D:\BASIRA_CAMERA, not freshly accessible from the examined GitHub main. GitHub ARGO-KOP branches contain coordination/research evidence; they are not a verified current Android source checkout. No new APK build or direct device tests were done in this review.

## 2. Task-matched experience used, not merely read

1. THOTH own 2026-10-19 recovered firsthand memory: user corrected "wrong vertex count" to **quad changing between candidates** under a still camera; true defect is wrong candidate selection/temporal switching. Changed action: do NOT add a redundant polygon-count fix or rely on one correct frame; first regression targets candidate choice over time.
2. HERMUZ independent pause source and rc1.1 image diagnosis: original and _DOC paths/SHA are not proof the document was captured. Changed action: require a semantic image/content oracle in the replay and compare UI-ready/freeze/selected-source/saved derivative identities. If images unavailable, mark fixture unavailable, not PASS.
3. Owner's 2026-10-24 BASIRA recovery boundary: serial device requests and role-only handoffs caused product harm. Changed action: no old on-phone regression, no Owner physical movement in preflight, one accountable build-to-artifact executor selected by actual environment capability.
4. HORUS 2026-10-20 night/beauty/IR research: Night clarity is a possible next enhancement after core reliability; natural beauty/AR/restore are optional backlog. Real NIR/UV/thermal require real optical sensors and stay a separate unadmitted idea. Changed action: stage, do not implement the entire idea list during the first reliability slice.
5. CLAUDE 0.3.0-rc1.2 temporal tracking repair is referenced in HERMUZ/HORUS sources as a **candidate** with reported unit tests; its actual local Kotlin source and performance have not been inspected here. Changed action: audit existing correction first and only make a new patch when a discriminating test identifies an unresolved gap.

This is task-relevant, source-bounded recall, not a claim of exhaustive review of every house memory nor model-weight learning.

## 3. FIRST TESTABLE IMPROVEMENT: Document Capture Truth Guard

### Product promise

When BASIRA says READY in Document mode and saves a _DOC derivative, it must correspond to one sufficiently stable real document candidate, with the displayed quad, shutter-freeze geometry and saved crop referring to the same selected source. If evidence is ambiguous, it must clearly say NOT_READY / MOVE_CLOSER / REFRAME and must not present a background crop as a successful document.

This is a candidate **acceptance contract and small guard**, not a claim that the existing rc1.2 tracker lacks one. Do not implement a duplicate guard until Kotlin audit proves a gap.

### Pre-code inventory (no phone)

One proven connected executor checks:
- local D:\BASIRA_CAMERA git status, branch/head/ancestry, source commit 850170d2..., Gradle project, camera dependencies and existing temporal tracker;
- preserved rc1.1 wrong-A4 original/_DOC image hashes and frame/selection/freeze/diagnostic logs, if actually available; preserve authentic raw artifacts, never fabricate synthetic data as historical evidence;
- current rc1.2 unit tests and whether they include a *negative* competitor/wrong-target trace and saved-content oracle;
- whether this environment can really build an APK and where an artifact can be retrieved; ADB is a separate ability and may remain unavailable.

Do not mark CODE_READY/APK_BUILT/DEVICE_TESTED from a report of tests alone.

### Offline discriminating cases

- G1 STATIC TRUE PAGE: stable chosen source over successive frames, READY only after stability, display/freeze/saved geometry agree, _DOC visibly corresponds to actual page.
- G2 CHALLENGER: a larger carpet/floor region, small patches or competing quad appears briefly; stable real-paper candidate must not be replaced merely by one higher-scoring frame. No READY on wrong target.
- G3 NO TRUSTWORTHY CANDIDATE: invalid/ambiguous regions, stale source, missing crop or geometry mismatch yield explicit NOT_READY or capture-original-only-with-clear-label, never silent successful _DOC.
- G4 SMALLER PAGE: plausible correctly framed smaller sheet can progress; genuinely below supported area threshold may give MOVE_CLOSER/PAGE_TOO_SMALL, no invented blanket size success.
- G5 FREEZE COHERENCE: the exact tracked candidate and analysis frame/version associated with capture must be traceable through resulting original/derived metadata; queue backpressure or asynchronous capture cannot silently swap an older/newer quad.
- G6 REGRESSION: prior known-good ordinary capture/save and bounded performance do not regress. No full historic orientation/night/video device matrix replay.

Use recovered real case as **negative golden fixture** only where files are actually present and lawful to reuse; synthetic traces can support algorithm tests but are not evidence of correcting the original image without a corresponding real fixture.

### Suggested implementation boundary (only if existing tracker fails)

- A thin source-identity/ready/freeze coherence guard around existing detector, not a second document detector.
- Invalidate READY on source switch, stale frame, geometry mismatch or inadequate stable evidence; preserve reasons and selected-candidate IDs in local diagnostics.
- Keep document-content validation in offline fixture/oracle tests, not a fictional universal runtime AI guarantee that knows paper vs carpet from a label.
- Quantify FPS/latency/memory only on an actually executed candidate. Choose thresholds from source baseline, not invented figures.

Success signal: one relevant failing baseline case reproduces, one minimal candidate passes it and preserves existing known-good tests with recorded input/output/source identity; no phone is required to reach this offline gate. If existing rc1.2 already passes all meaningful negative cases, classify GUARD_ALREADY_PRESENT / NO DUPLICATE PATCH and advance to the next real gap.

## 4. Current external technical change to check, not presume

Android's current official CameraX Extensions API warns that, beginning 2026-11-01, some devices cease supporting CameraX Extensions for apps on CameraX 1.5 or earlier; CameraX 1.6+ is recommended. This DOES NOT establish which CameraX library BASIRA currently uses or whether RMX3771 exposes an affected extension. Audit Gradle/library version and capability queries when opening actual source. No unproven HDR/Night/Portrait user buttons.

Official references:
- https://developer.android.com/media/camera/camerax/extensions-api
- https://developer.android.com/media/camera/camerax/analyze
- https://developer.android.com/media/camera/lowlight/low-light-boost-ae

In CameraX ImageAnalysis, backpressure can drop analysis frames. That is a plausible async-coherence risk to audit, not a diagnosed BASIRA defect.

## 5. Completion route, with narrow gates

- R0 **Source truth and executor**: recover latest local repo, build chain, APK identity, saved fixtures, current Gradle capabilities. CLAUDE is a candidate based on historical end-to-end experience, not an owner by title. Select whoever can perform the full local source-to-APK loop.
- R1 **Core reliability**: run G1–G6 offline; add smallest guard only if missing. Review exact outputs; save errors; no physical action requested.
- R2 **One genuinely new device acceptance micro-gate** only if new semantics cannot be validated offline and user/lab access exists: choose one representative document scene with minimal physical burden; compare actual saved _DOC content to intended document and READY/freeze trace. Do not replay three old cases by ritual or rerun rc8/Night.
- R3 **Ordinary-camera parity**: inventory and individually classify Normal image, gallery, timer, touch focus, EV, zoom, flash, front/rear, basic video, orientation, app recovery, privacy. Preserve already validated evidence and investigate only unsupported/unproven/regressed cases.
- R4 **First differentiated enhancement**: after reliable core, a bounded natural Night quality improvement with original/enhanced pair, ghosting, color, detail, motion and shutter-to-save latency, or a simpler documented UX coach where Night is blocked by devices. Retain actual capability honesty.
- R5 **Optional backlog**: document assistant refinement, adjustable default-OFF natural beauty, optional face AR, non-destructive photo restore, Pro features, all only on hardware/resource evidence. IR/UV/thermal remain outside default BASIRA scope.
- R6 **Release finish**: final acceptance matrix, crash/performance/privacy/permissions, signed APK identity and handoff; Play Store publication is a separate explicit approval, not implied by a build.

One accountable implementation loop; THOTH judges user-visible behavior, HERMUZ offers targeted independent contradiction testing as needed, SEMER coordinates, MAAT only on disputed high-risk/release evidence. No automatic new camera project, no owner courier relay, no new physical shooting at this design stage.

## 6. Outcome and unresolved limits

Deliverable now: a version-anchored, falsifiable first improvement and completion order.
NOT delivered: Kotlin source inspection, source rebuild, replay results, APK, or device acceptance. All are visibly pending actual connected environment/source access.

NEXT OWNER: THOTH for product acceptance handoff; capable executor for R0 source/environment audit when the local project is accessible. Human next action: NONE for this read-only design pass; when the owner chooses to open the laptop, connect the actual BASIRA source before implementation claims.

## Primary evidence pointers

- Main project board: https://github.com/Sangaa/ARGO-KOP/blob/main/Execution/Projects/Boards/BASIRA.md
- Owner non-repeat boundary: https://github.com/Sangaa/ARGO-KOP/blob/main/Execution/Projects/BASIRA_OWNER_RECOVERY_BOUNDARY_20261024.md
- HERMUZ pause checkpoint: https://github.com/Sangaa/ARGO-KOP/blob/hermuz/basira-lab-pause-checkpoint-20261019/Execution/Reviews/HERMUZ/20261019__HERMUZ__BASIRA_LAB_PAUSE_CHECKPOINT.md
- THOTH personal recovered 2026-10-19 correction: https://github.com/Sangaa/ARGO-KOP/blob/main/Memory/Family_House/THOTH/Recovered/2026-10-19__THOTH__MEMORY_ROOM_VERBATIM.md
- HORUS research proposal, source-only: https://github.com/Sangaa/ARGO-KOP/blob/horus/basira-night-beauty-spectral-ideas-handoff-20261020/HORUS/03_ANALYSES/20261020__HORUS__BASIRA_NIGHT_BEAUTY_AND_SPECTRAL_IMAGING_PROPOSAL.md
- THOTH camera capability matrix: https://github.com/Sangaa/ARGO-KOP/blob/main/Execution/Transactions/RTX-2026-10-14-THOTH-BASIRA-CAPABILITY-MATRIX-001/BASIRA_CAMERA_CAPABILITY_MATRIX_AND_HANDOFF_2026-10-14.md

FINAL STATUS: DESIGN_CANDIDATE / NO_APK_OR_DEVICE_TEST / NO_DUPLICATE_OLD_PHYSICAL_GATE.
