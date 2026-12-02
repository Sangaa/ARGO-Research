# Codespaces access trial — ARGO-Research

**TASK_ID:** HORUS-CODESPACES-ACCESS-TRIAL-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; cloud browser used)  
**Date:** 2026-12-02  
**Purpose:** verify the existing ARGO-Research Codespace could open, run Terminal, and execute the R18 certificate without creating or resizing a machine.

## Observed browser path

The GitHub Codespaces page showed one existing Codespace for `Sangaa/ARGO-Research`, on branch label `main`, with status Active, 2 cores, 8 GB RAM and 32 GB storage. The user had reported 7.8 GiB and Python 3.14.2; those details were not verified inside the Codespace.

The existing Codespace opened in browser-based VS Code and reached `remote Codespaces`. The workspace remained in **Restricted Mode**. When Terminal was opened, VS Code displayed a workspace-trust prompt stating that creating a terminal process requires executing code. The prompt was canceled to honor the instruction not to expand permissions. No terminal command ran in the Codespace, so its exact Git HEAD, Python version and installed libraries remain **UNVERIFIED**. The visible branch label `main` is not an exact commit SHA.

No Codespace was created or resized. The existing Codespace was stopped from the Codespaces list, which displayed the confirmation “Codespace stopped.” The exact billing amount was not inspected, so this record does not claim zero billed usage.

## Work continued in the available environment

The full MPFI certificate replay is recorded in [the sibling replay report](HORUS_REPLAY_HERMUZ_R18_C1_MPFi_2026-12-02.md). It ran against PR #215's available tree at `7f57b636673bf4e1648e1ff539f345e700416ccd`, using Python 3.12.16 with `libmpfi.so.0` and `libmpfr.so.6`; direct exit `0`, `15.3 s`, and byte-identical output to the source checkpoint. This fallback environment is distinct from the Codespace, and its versions must not be attributed to the Codespace.

## Result and transferable boundary

**ACCESS: OPENED. TERMINAL: BLOCKED BY WORKSPACE-TRUST GATE. EXPERIMENT: COMPLETED IN FALLBACK ENVIRONMENT. CODESPACE: STOPPED.** The safety gate, rather than browser sign-in or Codespaces availability, prevented shell execution. No Context7 or Superpowers call was needed for this direct UI observation and numerical replay.

Reusable lesson: Codespace availability and repository visibility do not prove command execution capability. If VS Code requires Workspace Trust and the task forbids expanding execution permissions, keep Restricted Mode, record the exact gate, use another authorized environment for the bounded work, and stop the Codespace. Do not report its HEAD or libraries as verified, and do not claim zero cost without a billing read-back.
