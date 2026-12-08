# Codespace access and R45 exact-envelope replay

**TASK_ID:** HORUS-CODESPACES-R45-EXACT-REPLAY-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)  
**CONTEXT_CLASS:** direct cloud-browser/terminal observation; same provider, not independent review  
**SOURCE:** `Sangaa/ARGO-Research` main `e0c09782a438010aa52339f8115d641ab01df329`  
**DATE:** 2026-12-02

## Question and falsifier

Can the existing ARGO-Research Codespace execute a bounded experiment from the research agenda after its Workspace Trust gate is explicitly authorized, and can the existing R45 exact-envelope result be reproduced with packages already present?

The experiment would fail its own certificate if any of the assertions over the exact critical points and interval representatives failed, including the claimed `29/30` coordinate/singleton boundary or the reported winners at `19/20` and `39/40`.

## Access and environment evidence

The Codespaces list showed exactly one existing Codespace under `Sangaa/ARGO-Research`, named by the owner `potential space garbanzo`, with branch label `main`, 2 cores, 8 GB RAM and 32 GB storage. The existing machine had been stopped after the first trial. Opening it again restarted that same machine; VS Code connected to `/workspaces/ARGO-Research`.

On the first connection, Workspace Trust was in Restricted Mode. The terminal dialog said that creating a terminal process requires executing code. The user had not yet authorized this gate, so it was canceled and no command ran. After the owner explicitly authorized **Trust Folder & Continue for the ARGO-Research Codespace only**, the trust dialog listed only `/workspaces/ARGO-Research` on this Codespace as trusted. No account-wide GitHub permission, machine type, or global security setting was changed.

After authorization, the terminal showed:

- `pwd` → `/workspaces/ARGO-Research`
- `git rev-parse HEAD` → `e0c09782a438010aa52339f8115d641ab01df329`
- `git status --short --branch` → `## main...origin/main`
- `python --version` → `Python 3.14.2`
- `python -c 'import importlib.util; print({n: bool(importlib.util.find_spec(n)) for n in ["numpy","scipy","mpmath","sympy","pytest","mpfr"]})'` → all six reported `False`
- `uname -a` → Linux x86_64, Ubuntu Azure kernel
- `python -m pip list --format=freeze` completed and showed the environment package inventory; no packages were installed.

The inspection commands ran in the Codespace terminal; a separate numeric exit marker was not recorded for this inspection batch. The actual research command below has an explicit exit read-back.

## Failed planned replay, preserved

The first READY item attempted was the R19 M5 size ladder:

```sh
TIMEFORMAT='ELAPSED=%3R'; time python3 -I polygon-lattice-walks/reviews/claude_rev_r19_m5_size_ladder.py; rc=$?; printf 'EXACT_EXIT=%s\n' "$rc"
```

Observed: `ModuleNotFoundError: No module named 'numpy'`, `ELAPSED=0.074`, `EXACT_EXIT=1`. The failure occurred at import, before any R19 ladder calculation. This Codespace attempt therefore says nothing about the measured size values. No package installation was attempted.

## Available experiment and result

The ready fallback was the repository's existing standard-library-only R45 exact certificate:

```sh
TIMEFORMAT='ELAPSED=%3R'; time python3 -I polygon-lattice-walks/reviews/semer_r45_threshold_recheck.py; rc=$?; printf 'EXACT_EXIT=%s\n' "$rc"
```

At the exact source main and Codespace environment above, the direct terminal read-back was:

```text
pairwise affine crossings examined: 3864
critical r values: 13 exact point/interval checks: 25
fourth-summary interval (4/5, 19/20): one-state / seven-state
coordinate-to-singleton envelope boundary: 29/30
at r=29/30: coordinate loss = 1/10 one-state loss = 1/10 tie = 1/10
at r=19/20: coordinate = 3/28 one-state = 17/160 coordinate excess = 1/1120
at r=39/40: coordinate is optimal; minimum = 27/280
all exact assertions passed
ELAPSED=0.544
EXACT_EXIT=0
```

This executed the finite rational enumeration of 127 unordered two-cell partitions, collected local retrieval breakpoints and pairwise affine crossings, and checked all 25 exact critical-point/interval cases. It reproduces the existing R45 boundary and winners for that finite model.

## Limits, lifecycle and next action

Scope is the recorded three-bit parity family, cost `1/10`, one retrieval, and constant state/query-independent reliability. It is not a general theorem, empirical reliability estimate, novelty result, or independent review. The R19 ladder remains blocked in this Codespace unless its already-installed dependency set changes through separately authorized work; the fallback result does not resolve planned `N=328452` size.

The Codespace UI showed the same existing machine active after reopening. After work, **Stop codespace** produced the visible confirmation `Codespace "potential space garbanzo" stopped.` No Codespace was created or resized. GitHub billing/usage was not inspected, so no zero-cost conclusion is claimed.

The R45 execution checkpoint was published on the existing research PR #102 conversation; the R19 replay, missing-dependency attempt, and local branch tests were checkpointed on PR #222. This note itself is part of the R19/R18 follow-up draft branch. Next holder: Claude's assigned exact-target review for PR #222; no ACK is claimed. Keep #222 DRAFT/HOLD until that review and read-back.


## Append-only count transcription correction

The Codespace transcript above prints **13 critical r values**, but the script reports a separate count for local retrieval breakpoints. A post-stop rerun of the same pinned standard-library certificate in the fallback worktree used:

`python3 -I polygon-lattice-walks/reviews/semer_r45_threshold_recheck.py`

Direct exit 0; elapsed 0.240 s. Its read-back was: 127 unordered two-cell partitions; **8 local r breakpoints and 7 affine intervals**; 3864 pairwise affine crossings; **13 critical r values and 25 exact point/interval checks**. The prior Library Codespaces card called the 13 global critical values “local breakpoints”; the append-only correction is recorded in ARGO-Library card `codespaces-r45-breakpoint-count-correction-20261202` (merged PR #122). This fixes the summary label only: the exact 29/30 boundary and the recorded losses/winners remain unchanged. This was a fallback-worktree rerun, not a second Codespace run or an independent review.
